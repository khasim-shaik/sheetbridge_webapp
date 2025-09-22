from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import os
from dotenv import load_dotenv

from app.routers import sheets, redshift, transfer, auth

# Load environment variables
load_dotenv()

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    print("Starting SheetBridge API...")
    yield
    # Shutdown
    print("Shutting down SheetBridge API...")

app = FastAPI(
    title="SheetBridge API",
    description="Connect Google Sheets to AWS Redshift seamlessly",
    version="1.0.0",
    lifespan=lifespan
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "https://sheetbridge.com"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth.router, prefix="/api/auth", tags=["Authentication"])
app.include_router(sheets.router, prefix="/api/sheets", tags=["Google Sheets"])
app.include_router(redshift.router, prefix="/api/redshift", tags=["Redshift"])
app.include_router(transfer.router, prefix="/api/transfer", tags=["Transfer"])

@app.get("/")
async def root():
    return {
        "message": "SheetBridge API",
        "version": "1.0.0",
        "docs": "/docs"
    }

@app.get("/health")
async def health_check():
    return {"status": "healthy"}