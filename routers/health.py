"""
Health Check Endpoint
"""

from fastapi import APIRouter, HTTPException
from datetime import datetime
from models import HealthStatus
import logging

logger = logging.getLogger(__name__)
router = APIRouter()

@router.get("/health", response_model=HealthStatus)
async def health_check():
    """System health status endpoint."""
    return HealthStatus(
        status="operational",
        timestamp=datetime.utcnow(),
        version="1.0.0",
        engines={
            "PathFinder": "operational",
            "PulseEngine": "operational",
            "RegimeIQ": "operational"
        },
        data_sources={
            "Alpaca": "connected",
            "Finnhub": "connected",
            "CCXT": "connected"
        }
    )

@router.get("/status")
async def status():
    """Quick status check."""
    return {"status": "ok", "timestamp": datetime.utcnow()}
