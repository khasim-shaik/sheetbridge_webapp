from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel, HttpUrl
from typing import List, Dict, Any, Optional
import httpx
import pandas as pd
from io import StringIO
import re
from app.routers.auth import get_current_user, User

router = APIRouter()

class SheetRequest(BaseModel):
    sheet_url: HttpUrl
    sheet_name: Optional[str] = None
    range: Optional[str] = None

class SheetResponse(BaseModel):
    headers: List[str]
    data: List[Dict[str, Any]]
    row_count: int
    column_count: int

class ColumnTypeDetection(BaseModel):
    column: str
    detected_type: str
    sample_values: List[Any]
    null_count: int

def extract_sheet_id(url: str) -> str:
    """Extract Google Sheet ID from URL"""
    pattern = r'/spreadsheets/d/([a-zA-Z0-9-_]+)'
    match = re.search(pattern, url)
    if match:
        return match.group(1)
    raise ValueError("Invalid Google Sheet URL")

def detect_column_type(series: pd.Series) -> str:
    """Detect the most likely data type for a column"""
    # Remove nulls for analysis
    non_null = series.dropna()

    if len(non_null) == 0:
        return "STRING"

    # Try numeric first
    try:
        pd.to_numeric(non_null, errors='raise')
        # Check if it's likely an integer or float
        if all(float(x).is_integer() for x in non_null):
            return "INTEGER"
        return "NUMERIC"
    except:
        pass

    # Try datetime
    try:
        pd.to_datetime(non_null, errors='raise')
        # Check if it has time component
        sample = pd.to_datetime(non_null.iloc[0])
        if sample.time() != pd.Timestamp('00:00:00').time():
            return "DATETIME"
        return "DATE"
    except:
        pass

    # Default to string
    return "STRING"

@router.post("/fetch", response_model=SheetResponse)
async def fetch_sheet_data(
    request: SheetRequest,
    current_user: User = Depends(get_current_user)
):
    """
    Fetch data from a public Google Sheet
    """
    try:
        # Extract sheet ID
        sheet_id = extract_sheet_id(str(request.sheet_url))

        # Build CSV export URL
        export_url = f"https://docs.google.com/spreadsheets/d/{sheet_id}/export?format=csv"
        if request.sheet_name:
            export_url += f"&gid={request.sheet_name}"

        # Fetch the CSV data
        async with httpx.AsyncClient() as client:
            response = await client.get(export_url, follow_redirects=True)

        if response.status_code != 200:
            raise HTTPException(
                status_code=400,
                detail="Failed to fetch sheet data. Make sure the sheet is publicly accessible."
            )

        # Parse CSV data
        df = pd.read_csv(StringIO(response.text))

        # Convert to response format
        headers = df.columns.tolist()
        data = df.to_dict('records')

        return SheetResponse(
            headers=headers,
            data=data,
            row_count=len(df),
            column_count=len(headers)
        )

    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching sheet: {str(e)}")

@router.post("/analyze-columns")
async def analyze_columns(
    request: SheetRequest,
    current_user: User = Depends(get_current_user)
) -> List[ColumnTypeDetection]:
    """
    Analyze columns and detect their data types
    """
    try:
        # First fetch the sheet data
        sheet_data = await fetch_sheet_data(request, current_user)

        # Convert to DataFrame for analysis
        df = pd.DataFrame(sheet_data.data)

        # Analyze each column
        column_analysis = []
        for column in df.columns:
            detected_type = detect_column_type(df[column])

            # Get sample values (first 5 non-null values)
            sample_values = df[column].dropna().head(5).tolist()

            column_analysis.append(ColumnTypeDetection(
                column=column,
                detected_type=detected_type,
                sample_values=sample_values,
                null_count=df[column].isna().sum()
            ))

        return column_analysis

    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error analyzing columns: {str(e)}")

@router.get("/validate-url")
async def validate_sheet_url(
    url: str,
    current_user: User = Depends(get_current_user)
):
    """
    Validate if a Google Sheet URL is accessible
    """
    try:
        sheet_id = extract_sheet_id(url)
        export_url = f"https://docs.google.com/spreadsheets/d/{sheet_id}/export?format=csv"

        async with httpx.AsyncClient() as client:
            response = await client.head(export_url, follow_redirects=True)

        is_valid = response.status_code == 200

        return {
            "valid": is_valid,
            "sheet_id": sheet_id if is_valid else None,
            "message": "Sheet is accessible" if is_valid else "Sheet is not publicly accessible"
        }

    except ValueError as e:
        return {
            "valid": False,
            "sheet_id": None,
            "message": str(e)
        }
    except Exception as e:
        return {
            "valid": False,
            "sheet_id": None,
            "message": f"Error validating URL: {str(e)}"
        }