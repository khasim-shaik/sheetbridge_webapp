from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
import redshift_connector
import os
from app.routers.auth import get_current_user, User

router = APIRouter()

class RedshiftConnection(BaseModel):
    host: str
    database: str
    port: int = 5439
    username: str
    password: str
    schema: Optional[str] = "public"

class RedshiftTestResult(BaseModel):
    success: bool
    message: str
    version: Optional[str] = None

class TableInfo(BaseModel):
    table_name: str
    schema: str
    row_count: int
    size_mb: float

class ColumnDefinition(BaseModel):
    column_name: str
    data_type: str
    is_nullable: bool = True
    max_length: Optional[int] = None

def get_redshift_connection(conn_info: RedshiftConnection):
    """Create a Redshift connection"""
    return redshift_connector.connect(
        host=conn_info.host,
        database=conn_info.database,
        port=conn_info.port,
        user=conn_info.username,
        password=conn_info.password
    )

@router.post("/test-connection", response_model=RedshiftTestResult)
async def test_connection(
    connection: RedshiftConnection,
    current_user: User = Depends(get_current_user)
):
    """
    Test Redshift connection
    """
    try:
        conn = get_redshift_connection(connection)
        cursor = conn.cursor()

        # Test query
        cursor.execute("SELECT version()")
        version = cursor.fetchone()[0]

        cursor.close()
        conn.close()

        return RedshiftTestResult(
            success=True,
            message="Connection successful",
            version=version
        )

    except Exception as e:
        return RedshiftTestResult(
            success=False,
            message=f"Connection failed: {str(e)}"
        )

@router.post("/list-tables")
async def list_tables(
    connection: RedshiftConnection,
    current_user: User = Depends(get_current_user)
) -> List[TableInfo]:
    """
    List all tables in the specified schema
    """
    try:
        conn = get_redshift_connection(connection)
        cursor = conn.cursor()

        query = """
        SELECT
            schemaname,
            tablename,
            COALESCE(tbl_rows, 0) as row_count,
            ROUND(COALESCE(size, 0) / 1024.0, 2) as size_mb
        FROM SVV_TABLE_INFO
        WHERE schemaname = %s
        ORDER BY tablename
        """

        cursor.execute(query, (connection.schema,))
        tables = cursor.fetchall()

        cursor.close()
        conn.close()

        return [
            TableInfo(
                schema=row[0],
                table_name=row[1],
                row_count=row[2],
                size_mb=row[3]
            )
            for row in tables
        ]

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error listing tables: {str(e)}")

@router.post("/create-table")
async def create_table(
    connection: RedshiftConnection,
    table_name: str,
    columns: List[ColumnDefinition],
    current_user: User = Depends(get_current_user)
):
    """
    Create a new table in Redshift
    """
    try:
        conn = get_redshift_connection(connection)
        cursor = conn.cursor()

        # Build column definitions
        column_defs = []
        for col in columns:
            col_def = f"{col.column_name} {col.data_type}"
            if col.max_length:
                col_def += f"({col.max_length})"
            if not col.is_nullable:
                col_def += " NOT NULL"
            column_defs.append(col_def)

        # Create table SQL
        create_sql = f"""
        CREATE TABLE IF NOT EXISTS {connection.schema}.{table_name} (
            {', '.join(column_defs)}
        )
        """

        cursor.execute(create_sql)
        conn.commit()

        cursor.close()
        conn.close()

        return {
            "success": True,
            "message": f"Table {connection.schema}.{table_name} created successfully"
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error creating table: {str(e)}")

@router.post("/execute-query")
async def execute_query(
    connection: RedshiftConnection,
    query: str,
    current_user: User = Depends(get_current_user)
) -> Dict[str, Any]:
    """
    Execute a custom query on Redshift
    """
    try:
        conn = get_redshift_connection(connection)
        cursor = conn.cursor()

        cursor.execute(query)

        # Check if it's a SELECT query
        if query.strip().upper().startswith("SELECT"):
            columns = [desc[0] for desc in cursor.description]
            rows = cursor.fetchall()
            result = {
                "type": "SELECT",
                "columns": columns,
                "rows": rows,
                "row_count": len(rows)
            }
        else:
            conn.commit()
            result = {
                "type": "COMMAND",
                "rows_affected": cursor.rowcount,
                "message": "Query executed successfully"
            }

        cursor.close()
        conn.close()

        return result

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error executing query: {str(e)}")

@router.post("/get-table-schema")
async def get_table_schema(
    connection: RedshiftConnection,
    table_name: str,
    current_user: User = Depends(get_current_user)
) -> List[Dict[str, Any]]:
    """
    Get the schema of a specific table
    """
    try:
        conn = get_redshift_connection(connection)
        cursor = conn.cursor()

        query = """
        SELECT
            column_name,
            data_type,
            character_maximum_length,
            numeric_precision,
            numeric_scale,
            is_nullable,
            column_default
        FROM information_schema.columns
        WHERE table_schema = %s AND table_name = %s
        ORDER BY ordinal_position
        """

        cursor.execute(query, (connection.schema, table_name))
        columns = cursor.fetchall()

        cursor.close()
        conn.close()

        return [
            {
                "column_name": col[0],
                "data_type": col[1],
                "max_length": col[2],
                "numeric_precision": col[3],
                "numeric_scale": col[4],
                "is_nullable": col[5] == 'YES',
                "default_value": col[6]
            }
            for col in columns
        ]

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error getting table schema: {str(e)}")