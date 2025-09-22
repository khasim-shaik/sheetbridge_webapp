from fastapi import APIRouter, HTTPException, Depends, BackgroundTasks
from pydantic import BaseModel, HttpUrl
from typing import List, Dict, Any, Optional
from datetime import datetime
import uuid
import json
from app.routers.auth import get_current_user, User
from app.routers.sheets import fetch_sheet_data, SheetRequest
from app.routers.redshift import RedshiftConnection, get_redshift_connection
import pandas as pd
import boto3
from io import StringIO
import os

router = APIRouter()

# In-memory job storage (replace with database in production)
jobs_db = {}

class ColumnMapping(BaseModel):
    source_column: str
    target_column: str
    target_type: str

class TransferRequest(BaseModel):
    sheet_url: HttpUrl
    sheet_name: Optional[str] = None
    redshift_connection: RedshiftConnection
    target_table: str
    column_mappings: List[ColumnMapping]
    truncate_before_load: bool = True

class TransferJob(BaseModel):
    job_id: str
    status: str  # pending, running, completed, failed
    created_at: datetime
    updated_at: datetime
    progress_percentage: int = 0
    error_message: Optional[str] = None
    rows_processed: int = 0
    total_rows: int = 0

def map_type_to_redshift(type_name: str) -> str:
    """Map application types to Redshift SQL types"""
    type_mapping = {
        "STRING": "VARCHAR(1000)",
        "INTEGER": "INTEGER",
        "NUMERIC": "DECIMAL(18,2)",
        "DATE": "DATE",
        "DATETIME": "TIMESTAMP",
        "BOOLEAN": "BOOLEAN"
    }
    return type_mapping.get(type_name, "VARCHAR(1000)")

async def process_transfer(job_id: str, request: TransferRequest, user_email: str):
    """Background task to process the data transfer"""
    try:
        # Update job status
        jobs_db[job_id]["status"] = "running"
        jobs_db[job_id]["updated_at"] = datetime.utcnow()

        # Step 1: Fetch sheet data
        sheet_request = SheetRequest(
            sheet_url=request.sheet_url,
            sheet_name=request.sheet_name
        )

        # Mock user for background task
        mock_user = User(email=user_email, full_name="System")
        sheet_data = await fetch_sheet_data(sheet_request, mock_user)

        jobs_db[job_id]["total_rows"] = sheet_data.row_count
        jobs_db[job_id]["progress_percentage"] = 25

        # Step 2: Convert to DataFrame and apply mappings
        df = pd.DataFrame(sheet_data.data)

        # Apply column mappings
        mapped_df = pd.DataFrame()
        for mapping in request.column_mappings:
            if mapping.source_column in df.columns:
                mapped_df[mapping.target_column] = df[mapping.source_column]

        jobs_db[job_id]["progress_percentage"] = 50

        # Step 3: Upload to S3 as JSON Lines
        s3_client = boto3.client('s3',
            region_name=os.getenv('AWS_REGION', 'us-east-2')
        )
        bucket = os.getenv('S3_BUCKET', 'sheetbridge-data')
        s3_key = f"transfers/{job_id}/data.jsonl"

        # Convert to JSON Lines format
        json_lines = mapped_df.to_json(orient='records', lines=True)

        s3_client.put_object(
            Bucket=bucket,
            Key=s3_key,
            Body=json_lines
        )

        jobs_db[job_id]["progress_percentage"] = 75

        # Step 4: Load into Redshift
        conn = get_redshift_connection(request.redshift_connection)
        cursor = conn.cursor()

        # Create table if needed
        column_defs = []
        for mapping in request.column_mappings:
            redshift_type = map_type_to_redshift(mapping.target_type)
            column_defs.append(f"{mapping.target_column} {redshift_type}")

        create_table_sql = f"""
        CREATE TABLE IF NOT EXISTS {request.redshift_connection.schema}.{request.target_table} (
            {', '.join(column_defs)}
        )
        """
        cursor.execute(create_table_sql)

        # Truncate if requested
        if request.truncate_before_load:
            cursor.execute(f"TRUNCATE {request.redshift_connection.schema}.{request.target_table}")

        # COPY command
        iam_role = os.getenv('REDSHIFT_IAM_ROLE', '')
        copy_sql = f"""
        COPY {request.redshift_connection.schema}.{request.target_table}
        FROM 's3://{bucket}/{s3_key}'
        IAM_ROLE '{iam_role}'
        FORMAT AS JSON 'auto'
        """
        cursor.execute(copy_sql)
        conn.commit()

        cursor.close()
        conn.close()

        # Update job as completed
        jobs_db[job_id]["status"] = "completed"
        jobs_db[job_id]["progress_percentage"] = 100
        jobs_db[job_id]["rows_processed"] = len(mapped_df)
        jobs_db[job_id]["updated_at"] = datetime.utcnow()

    except Exception as e:
        # Update job as failed
        jobs_db[job_id]["status"] = "failed"
        jobs_db[job_id]["error_message"] = str(e)
        jobs_db[job_id]["updated_at"] = datetime.utcnow()

@router.post("/start", response_model=TransferJob)
async def start_transfer(
    request: TransferRequest,
    background_tasks: BackgroundTasks,
    current_user: User = Depends(get_current_user)
):
    """
    Start a new data transfer job
    """
    # Create job record
    job_id = str(uuid.uuid4())
    job = {
        "job_id": job_id,
        "status": "pending",
        "created_at": datetime.utcnow(),
        "updated_at": datetime.utcnow(),
        "progress_percentage": 0,
        "error_message": None,
        "rows_processed": 0,
        "total_rows": 0,
        "user_email": current_user.email
    }

    jobs_db[job_id] = job

    # Start background processing
    background_tasks.add_task(
        process_transfer,
        job_id,
        request,
        current_user.email
    )

    return TransferJob(**job)

@router.get("/status/{job_id}", response_model=TransferJob)
async def get_job_status(
    job_id: str,
    current_user: User = Depends(get_current_user)
):
    """
    Get the status of a transfer job
    """
    if job_id not in jobs_db:
        raise HTTPException(status_code=404, detail="Job not found")

    job = jobs_db[job_id]

    # Verify user owns this job
    if job["user_email"] != current_user.email:
        raise HTTPException(status_code=403, detail="Access denied")

    return TransferJob(**job)

@router.get("/list", response_model=List[TransferJob])
async def list_jobs(
    current_user: User = Depends(get_current_user)
):
    """
    List all transfer jobs for the current user
    """
    user_jobs = [
        TransferJob(**job)
        for job in jobs_db.values()
        if job["user_email"] == current_user.email
    ]

    # Sort by created_at descending
    user_jobs.sort(key=lambda x: x.created_at, reverse=True)

    return user_jobs

@router.delete("/{job_id}")
async def cancel_job(
    job_id: str,
    current_user: User = Depends(get_current_user)
):
    """
    Cancel a running job
    """
    if job_id not in jobs_db:
        raise HTTPException(status_code=404, detail="Job not found")

    job = jobs_db[job_id]

    # Verify user owns this job
    if job["user_email"] != current_user.email:
        raise HTTPException(status_code=403, detail="Access denied")

    if job["status"] in ["completed", "failed"]:
        raise HTTPException(status_code=400, detail="Cannot cancel a completed or failed job")

    job["status"] = "cancelled"
    job["updated_at"] = datetime.utcnow()

    return {"message": "Job cancelled successfully"}