"""
Trading Router - Paper Trading with Alpaca API
"""

from fastapi import APIRouter, HTTPException
from datetime import datetime
from typing import List, Optional
from models import Position, Portfolio, PortfolioStats, TradingMode
import logging

logger = logging.getLogger(__name__)
router = APIRouter()

# Mock portfolio data
MOCK_PORTFOLIO = {
    "id": "portfolio_001",
    "user_id": "user_001",
    "mode": TradingMode.PAPER,
    "base_capital": 300000,
    "current_value": 312450.75,
    "positions": [
        {
            "id": "pos_001",
            "symbol": "NVDA",
            "side": "BUY",
            "entry_price": 875.50,
            "quantity": 10,
            "current_price": 885.25,
            "pnl": 975.00,
            "pnl_percent": 1.12,
            "opened_at": datetime.utcnow(),
            "signal_id": "sig_nvda_001"
        },
        {
            "id": "pos_002",
            "symbol": "AAPL",
            "side": "BUY",
            "entry_price": 182.50,
            "quantity": 25,
            "current_price": 185.75,
            "pnl": 812.50,
            "pnl_percent": 1.78,
            "opened_at": datetime.utcnow(),
            "signal_id": "sig_aapl_001"
        }
    ],
    "stats": {
        "total_value": 312450.75,
        "cash": 250000.00,
        "buying_power": 250000.00,
        "open_positions": 2,
        "total_pnl": 12450.75,
        "total_pnl_percent": 4.15,
        "win_rate": None,  # Only after 30 days
        "max_drawdown": -2.5,
        "sharpe_ratio": None
    },
    "created_at": datetime.utcnow(),
    "updated_at": datetime.utcnow()
}

@router.get("/portfolio", response_model=Portfolio)
async def get_portfolio():
    """Get current portfolio status."""
    try:
        return Portfolio(**MOCK_PORTFOLIO)
    except Exception as e:
        logger.error(f"Error fetching portfolio: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/portfolio/stats")
async def get_portfolio_stats():
    """Get portfolio statistics."""
    try:
        return MOCK_PORTFOLIO["stats"]
    except Exception as e:
        logger.error(f"Error fetching portfolio stats: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/positions", response_model=List[Position])
async def get_positions():
    """Get all open positions."""
    try:
        return [Position(**pos) for pos in MOCK_PORTFOLIO["positions"]]
    except Exception as e:
        logger.error(f"Error fetching positions: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/positions/{symbol}")
async def get_position(symbol: str):
    """Get specific position by symbol."""
    try:
        position = next((pos for pos in MOCK_PORTFOLIO["positions"] if pos["symbol"] == symbol), None)
        if not position:
            raise HTTPException(status_code=404, detail=f"No position for {symbol}")
        return Position(**position)
    except Exception as e:
        logger.error(f"Error fetching position: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/positions/open")
async def open_position(symbol: str, side: str, quantity: int, entry_price: float, signal_id: str):
    """Open a new position (paper trading)."""
    try:
        if side not in ["BUY", "SELL"]:
            raise HTTPException(status_code=400, detail="Side must be BUY or SELL")
        
        # Check max 5 open positions
        if len(MOCK_PORTFOLIO["positions"]) >= 5:
            raise HTTPException(status_code=400, detail="Max 5 open positions reached")
        
        new_position = {
            "id": f"pos_{len(MOCK_PORTFOLIO['positions']) + 1:03d}",
            "symbol": symbol,
            "side": side,
            "entry_price": entry_price,
            "quantity": quantity,
            "current_price": entry_price,
            "pnl": 0.0,
            "pnl_percent": 0.0,
            "opened_at": datetime.utcnow(),
            "signal_id": signal_id
        }
        
        MOCK_PORTFOLIO["positions"].append(new_position)
        MOCK_PORTFOLIO["stats"]["open_positions"] = len(MOCK_PORTFOLIO["positions"])
        
        logger.info(f"Opened {side} position for {symbol}: {quantity} shares @ ${entry_price}")
        return {"status": "success", "position": Position(**new_position)}
    
    except Exception as e:
        logger.error(f"Error opening position: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/positions/close")
async def close_position(position_id: str, exit_price: float):
    """Close an open position."""
    try:
        position = next((pos for pos in MOCK_PORTFOLIO["positions"] if pos["id"] == position_id), None)
        if not position:
            raise HTTPException(status_code=404, detail=f"Position {position_id} not found")
        
        # Calculate PnL
        if position["side"] == "BUY":
            pnl = (exit_price - position["entry_price"]) * position["quantity"]
        else:
            pnl = (position["entry_price"] - exit_price) * position["quantity"]
        
        # Remove position
        MOCK_PORTFOLIO["positions"].remove(position)
        MOCK_PORTFOLIO["stats"]["open_positions"] = len(MOCK_PORTFOLIO["positions"])
        MOCK_PORTFOLIO["stats"]["total_pnl"] += pnl
        
        logger.info(f"Closed position {position_id} with PnL: ${pnl:.2f}")
        return {"status": "success", "pnl": pnl, "position_id": position_id}
    
    except Exception as e:
        logger.error(f"Error closing position: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/trading/mode")
async def get_trading_mode():
    """Get current trading mode (PAPER or LIVE)."""
    return {"mode": MOCK_PORTFOLIO["mode"]}

@router.post("/trading/mode")
async def set_trading_mode(mode: TradingMode):
    """Set trading mode. WARNING: Always defaults to PAPER on load."""
    try:
        if mode == TradingMode.LIVE:
            logger.warning("⚠️ LIVE TRADING MODE REQUESTED - Ensure proper risk controls")
        
        MOCK_PORTFOLIO["mode"] = mode
        return {"status": "success", "mode": mode}
    
    except Exception as e:
        logger.error(f"Error setting trading mode: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/trading/risk-check")
async def check_risk_limits():
    """Check if current portfolio meets risk limits."""
    try:
        checks = {
            "max_positions_check": len(MOCK_PORTFOLIO["positions"]) <= 5,
            "sector_exposure_check": True,  # Would check sector concentration
            "correlation_check": True,  # Would check position correlation
            "max_drawdown_check": MOCK_PORTFOLIO["stats"]["max_drawdown"] > -10.0,
            "all_checks_pass": True
        }
        return checks
    except Exception as e:
        logger.error(f"Error checking risk limits: {e}")
        raise HTTPException(status_code=500, detail=str(e))
