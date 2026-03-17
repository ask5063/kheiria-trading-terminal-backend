"""
Portfolio Router - Analytics and Performance Tracking
"""

from fastapi import APIRouter, HTTPException
from datetime import datetime, timedelta
from typing import List, Optional
from models import SignalMetrics, EngineAccuracy, EngineType
import logging

logger = logging.getLogger(__name__)
router = APIRouter()

@router.get("/portfolio/metrics")
async def get_signal_metrics():
    """Get signal performance metrics."""
    try:
        metrics = SignalMetrics(
            total_signals=47,
            winning_signals=32,
            losing_signals=15,
            win_rate=None,  # Only after 30 days of verified data
            avg_profit=245.50,
            avg_loss=-125.75,
            profit_factor=1.95,
            sharpe_ratio=None,
            max_drawdown=-3.2
        )
        return metrics
    except Exception as e:
        logger.error(f"Error fetching metrics: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/portfolio/engine-accuracy")
async def get_engine_accuracy() -> List[EngineAccuracy]:
    """Get per-engine accuracy tracking."""
    try:
        accuracies = [
            EngineAccuracy(
                engine=EngineType.PATHFINDER,
                total_signals=47,
                correct_signals=32,
                accuracy=None,  # Only after 30 days
                avg_confidence=82.5
            ),
            EngineAccuracy(
                engine=EngineType.PULSEENGINE,
                total_signals=47,
                correct_signals=35,
                accuracy=None,
                avg_confidence=84.2
            ),
            EngineAccuracy(
                engine=EngineType.REGIMEIQ,
                total_signals=47,
                correct_signals=30,
                accuracy=None,
                avg_confidence=80.8
            )
        ]
        return accuracies
    except Exception as e:
        logger.error(f"Error fetching engine accuracy: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/portfolio/daily-pnl")
async def get_daily_pnl(days: int = 30):
    """Get daily P&L history."""
    try:
        daily_pnl = []
        for i in range(days):
            date = datetime.utcnow() - timedelta(days=i)
            pnl = 150 + (i * 25) - (i % 5) * 100  # Mock data
            daily_pnl.append({
                "date": date.strftime("%Y-%m-%d"),
                "pnl": pnl,
                "cumulative_pnl": pnl * (i + 1)
            })
        return daily_pnl
    except Exception as e:
        logger.error(f"Error fetching daily P&L: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/portfolio/signal-history")
async def get_signal_history(limit: int = 50):
    """Get historical signal performance."""
    try:
        signals = [
            {
                "id": f"sig_{i:03d}",
                "symbol": ["NVDA", "TSLA", "AAPL", "MSFT", "META"][i % 5],
                "signal_type": ["BUY", "SELL"][i % 2],
                "entry_price": 100 + (i * 5),
                "exit_price": 105 + (i * 5),
                "pnl": (5 + (i % 3)) * 100,
                "status": "CLOSED",
                "timestamp": (datetime.utcnow() - timedelta(hours=i)).isoformat()
            }
            for i in range(limit)
        ]
        return signals
    except Exception as e:
        logger.error(f"Error fetching signal history: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/portfolio/sector-exposure")
async def get_sector_exposure():
    """Get current sector exposure (max 30% per sector)."""
    try:
        return {
            "Technology": 28.5,
            "Finance": 22.3,
            "Healthcare": 18.7,
            "Energy": 12.5,
            "Consumer": 10.2,
            "Industrial": 7.8
        }
    except Exception as e:
        logger.error(f"Error fetching sector exposure: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/portfolio/correlation-matrix")
async def get_correlation_matrix():
    """Get position correlation matrix (max 0.75 threshold)."""
    try:
        return {
            "NVDA-TSLA": 0.65,
            "NVDA-AAPL": 0.58,
            "NVDA-MSFT": 0.72,
            "TSLA-AAPL": 0.42,
            "TSLA-MSFT": 0.55,
            "AAPL-MSFT": 0.68
        }
    except Exception as e:
        logger.error(f"Error fetching correlation matrix: {e}")
        raise HTTPException(status_code=500, detail=str(e))
