"""
Telegram Bot Handler for KHEIRIAITrades
Handles webhook updates and sends signal alerts
"""

import os
import json
import requests
from typing import Dict, Optional

class TelegramHandler:
    def __init__(self):
        self.bot_token = os.getenv("TELEGRAM_BOT_TOKEN")
        self.api_url = f"https://api.telegram.org/bot{self.bot_token}"
    
    def send_signal_alert(self, chat_id: str, signal_data: Dict) -> bool:
        """Send a signal alert to Telegram"""
        try:
            message = self._format_signal_message(signal_data)
            response = requests.post(
                f"{self.api_url}/sendMessage",
                json={
                    "chat_id": chat_id,
                    "text": message,
                    "parse_mode": "HTML"
                }
            )
            return response.status_code == 200
        except Exception as e:
            print(f"Error sending Telegram alert: {e}")
            return False
    
    def _format_signal_message(self, signal_data: Dict) -> str:
        """Format signal data into a Telegram message"""
        symbol = signal_data.get("symbol", "UNKNOWN")
        direction = signal_data.get("direction", "UNKNOWN")
        confidence = signal_data.get("confidence", 0)
        entry = signal_data.get("entry", "N/A")
        stop = signal_data.get("stop", "N/A")
        target = signal_data.get("target", "N/A")
        
        pathfinder = signal_data.get("pathfinder_score", 0)
        pulseengine = signal_data.get("pulseengine_score", 0)
        regimeiq = signal_data.get("regimeiq_score", 0)
        
        triple_lock = "🔒 TRIPLE LOCK ACTIVATED" if confidence >= 90 else ""
        
        message = f"""
<b>🎯 NEW SIGNAL ALERT</b>

<b>Symbol:</b> {symbol}
<b>Direction:</b> {direction}
<b>Confidence:</b> {confidence:.1f}%

<b>Entry:</b> ${entry}
<b>Stop:</b> ${stop}
<b>Target:</b> ${target}

<b>Engine Scores:</b>
PathFinder: {pathfinder:.1f}% {direction}
PulseEngine: {pulseengine:.1f}% {direction}
RegimeIQ: {regimeiq:.1f}% {direction}

{triple_lock}

<i>KHEIRIAITrades - Trading Intelligence Terminal</i>
"""
        return message.strip()
    
    def set_webhook(self, webhook_url: str) -> bool:
        """Set webhook for receiving updates"""
        try:
            response = requests.post(
                f"{self.api_url}/setWebhook",
                json={"url": webhook_url}
            )
            return response.status_code == 200
        except Exception as e:
            print(f"Error setting webhook: {e}")
            return False
    
    def handle_webhook_update(self, update: Dict) -> Optional[Dict]:
        """Handle incoming webhook update from Telegram"""
        try:
            if "message" in update:
                message = update["message"]
                chat_id = message.get("chat", {}).get("id")
                text = message.get("text", "")
                
                if text == "/start":
                    self.send_start_message(chat_id)
                    return {"status": "ok"}
            
            return {"status": "ok"}
        except Exception as e:
            print(f"Error handling webhook update: {e}")
            return {"status": "error"}
    
    def send_start_message(self, chat_id: str) -> bool:
        """Send welcome message when user starts bot"""
        try:
            message = """
<b>🚀 Welcome to KHEIRIAITrades Alerts!</b>

You will receive real-time trading signal alerts from our AI-powered trading intelligence platform.

<b>What you'll get:</b>
✅ Real-time BUY/SELL signals
✅ Entry, Stop, and Target prices
✅ Confidence scores from 3 AI engines
✅ TRIPLE LOCK alerts (highest conviction)

<b>Signal Thresholds:</b>
🟢 BUY: 78%+ confidence
🔴 SELL: 80%+ confidence
⚠️ CRASH WATCH: 75%+ confidence

<i>All signals are informational only. Not financial advice.</i>
"""
            response = requests.post(
                f"{self.api_url}/sendMessage",
                json={
                    "chat_id": chat_id,
                    "text": message,
                    "parse_mode": "HTML"
                }
            )
            return response.status_code == 200
        except Exception as e:
            print(f"Error sending start message: {e}")
            return False

# Initialize handler
telegram_handler = TelegramHandler()
