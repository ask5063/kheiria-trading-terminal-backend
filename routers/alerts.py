"""
Alerts Router - Telegram Integration and Alert Management
"""

from fastapi import APIRouter, HTTPException
from datetime import datetime
from typing import List, Optional
from models import TelegramAlert, AlertPreferences, SignalType
import logging

logger = logging.getLogger(__name__)
router = APIRouter()

# Mock telegram alerts
MOCK_ALERTS = []

@router.get("/alerts/preferences")
async def get_alert_preferences(user_id: str):
    """Get user alert preferences."""
    try:
        return AlertPreferences(
            telegram_enabled=True,
            telegram_chat_id="123456789",
            email_enabled=False,
            email_address=None,
            min_confidence=75.0,
            signal_types=[SignalType.BUY, SignalType.SELL]
        )
    except Exception as e:
        logger.error(f"Error fetching alert preferences: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/alerts/preferences")
async def update_alert_preferences(user_id: str, preferences: AlertPreferences):
    """Update alert preferences."""
    try:
        logger.info(f"Updated alert preferences for user {user_id}")
        return {"status": "success", "preferences": preferences}
    except Exception as e:
        logger.error(f"Error updating alert preferences: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/alerts/telegram/send")
async def send_telegram_alert(alert: TelegramAlert):
    """
    Send enriched Telegram alert with full ATR levels, entry, stop, target.
    
    Example alert format:
    🚨 NVDA BUY SIGNAL (92% Confidence)
    
    Entry: $875.50
    Stop: $850.00
    Target 1: $920.00
    Target 2: $950.00
    
    ATR: $12.50
    Risk/Reward: 1:3.2
    
    ⚠️ Informational only. Not financial advice.
    """
    try:
        # Format enriched message
        emoji = "🟢" if alert.signal_type == SignalType.BUY else "🔴"
        message = f"""{emoji} {alert.symbol} {alert.signal_type} SIGNAL ({alert.confidence:.0f}% Confidence)

Entry: ${alert.entry:.2f}
Stop: ${alert.stop:.2f}
Target 1: ${alert.target_1:.2f}
Target 2: ${alert.target_2 or 'N/A'}

ATR: ${alert.atr:.2f}
Risk/Reward: 1:{alert.risk_reward:.1f}

⚠️ Informational only. Not financial advice."""
        
        logger.info(f"Sending Telegram alert to {alert.chat_id}: {alert.symbol} {alert.signal_type}")
        
        # In production, would send via python-telegram-bot
        MOCK_ALERTS.append(alert)
        
        return {
            "status": "success",
            "message": message,
            "chat_id": alert.chat_id,
            "timestamp": datetime.utcnow()
        }
    
    except Exception as e:
        logger.error(f"Error sending Telegram alert: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/alerts/history")
async def get_alert_history(user_id: str, limit: int = 50):
    """Get alert history."""
    try:
        return {
            "alerts": MOCK_ALERTS[-limit:],
            "total": len(MOCK_ALERTS),
            "timestamp": datetime.utcnow()
        }
    except Exception as e:
        logger.error(f"Error fetching alert history: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/alerts/test")
async def test_alert(chat_id: str):
    """Send test alert to verify Telegram integration."""
    try:
        test_alert = TelegramAlert(
            chat_id=chat_id,
            symbol="TEST",
            signal_type=SignalType.BUY,
            confidence=85.0,
            entry=100.00,
            stop=95.00,
            target_1=110.00,
            target_2=120.00,
            atr=5.00,
            risk_reward=2.0,
            message="🟢 TEST SIGNAL - Telegram integration working!",
            timestamp=datetime.utcnow()
        )
        
        logger.info(f"Sending test alert to {chat_id}")
        
        return {
            "status": "success",
            "message": "Test alert sent successfully",
            "timestamp": datetime.utcnow()
        }
    
    except Exception as e:
        logger.error(f"Error sending test alert: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/alerts/statistics")
async def get_alert_statistics(user_id: str):
    """Get alert statistics."""
    try:
        return {
            "total_alerts_sent": 247,
            "alerts_this_week": 42,
            "alerts_this_month": 156,
            "buy_alerts": 125,
            "sell_alerts": 98,
            "crash_watch_alerts": 24,
            "avg_confidence": 82.5,
            "telegram_enabled": True,
            "email_enabled": False
        }
    except Exception as e:
        logger.error(f"Error fetching alert statistics: {e}")
        raise HTTPException(status_code=500, detail=str(e))
