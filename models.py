"""
Database Models for KHEIRIAITrades
"""

from datetime import datetime
from enum import Enum
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any

# ==================== ENUMS ====================

class SignalType(str, Enum):
    BUY = "BUY"
    SELL = "SELL"
    CRASH_WATCH = "CRASH_WATCH"

class EngineType(str, Enum):
    PATHFINDER = "PathFinder"
    PULSEENGINE = "PulseEngine"
    REGIMEIQ = "RegimeIQ"

class TradingMode(str, Enum):
    PAPER = "PAPER"
    LIVE = "LIVE"

class SubscriptionTier(str, Enum):
    FREE = "FREE"
    PRO = "PRO"
    INSTITUTIONAL = "INSTITUTIONAL"

# ==================== SIGNAL MODELS ====================

class EngineSignal(BaseModel):
    """Individual engine signal verdict."""
    engine: EngineType
    signal: SignalType
    confidence: float = Field(ge=50, le=95)
    reasoning: str
    timestamp: datetime

class SignalRequest(BaseModel):
    """Request to generate signals."""
    symbol: str
    timeframe: str = "1h"
    include_technical: bool = True
    include_sentiment: bool = True

class Signal(BaseModel):
    """Complete trading signal with all three engines."""
    id: str
    symbol: str
    signal_type: SignalType
    timestamp: datetime
    
    # Engine verdicts
    pathfinder: EngineSignal
    pulseengine: EngineSignal
    regimeiq: EngineSignal
    
    # Convergence scoring
    convergence_score: float = Field(ge=0, le=100)
    triple_lock: bool  # True if all 3 engines agree at 90%+
    
    # Risk parameters
    entry_price: float
    stop_loss: float
    take_profit_1: float
    take_profit_2: Optional[float] = None
    atr: float
    
    # Technical data
    rsi: float
    macd: Dict[str, float]
    bollinger_bands: Dict[str, float]
    volume_surge: float
    
    # Sentiment
    news_sentiment: float = Field(ge=-1, le=1)
    social_sentiment: Optional[float] = None
    
    # Metadata
    source: str = "KHEIRIA"
    disclaimer: str = "Informational only. Not financial advice."

class SignalResponse(BaseModel):
    """API response for signals."""
    signals: List[Signal]
    total: int
    timestamp: datetime

# ==================== TRADING MODELS ====================

class Position(BaseModel):
    """Open trading position."""
    id: str
    symbol: str
    side: str  # "BUY" or "SELL"
    entry_price: float
    quantity: int
    current_price: float
    pnl: float
    pnl_percent: float
    opened_at: datetime
    signal_id: str

class PortfolioStats(BaseModel):
    """Portfolio statistics."""
    total_value: float
    cash: float
    buying_power: float
    open_positions: int
    total_pnl: float
    total_pnl_percent: float
    win_rate: Optional[float] = None  # Only after 30 days
    max_drawdown: float
    sharpe_ratio: Optional[float] = None

class Portfolio(BaseModel):
    """User portfolio."""
    id: str
    user_id: str
    mode: TradingMode
    base_capital: float = 300000  # $300k paper trading default
    current_value: float
    positions: List[Position]
    stats: PortfolioStats
    created_at: datetime
    updated_at: datetime

# ==================== ALERT MODELS ====================

class TelegramAlert(BaseModel):
    """Telegram alert message."""
    chat_id: str
    symbol: str
    signal_type: SignalType
    confidence: float
    entry: float
    stop: float
    target_1: float
    target_2: Optional[float]
    atr: float
    risk_reward: float
    message: str
    timestamp: datetime

class AlertPreferences(BaseModel):
    """User alert preferences."""
    telegram_enabled: bool = False
    telegram_chat_id: Optional[str] = None
    email_enabled: bool = False
    email_address: Optional[str] = None
    min_confidence: float = 75.0
    signal_types: List[SignalType] = [SignalType.BUY, SignalType.SELL]

# ==================== USER MODELS ====================

class User(BaseModel):
    """User account."""
    id: str
    email: str
    username: str
    subscription_tier: SubscriptionTier = SubscriptionTier.FREE
    api_key: str
    alert_preferences: AlertPreferences
    created_at: datetime
    updated_at: datetime
    verified_signal_days: int = 0  # Days of verified real signal data

class UserCreate(BaseModel):
    """User creation request."""
    email: str
    username: str
    password: str

class UserLogin(BaseModel):
    """User login request."""
    email: str
    password: str

# ==================== ANALYTICS MODELS ====================

class SignalMetrics(BaseModel):
    """Signal performance metrics."""
    total_signals: int
    winning_signals: int
    losing_signals: int
    win_rate: Optional[float] = None  # Only after 30 days
    avg_profit: float
    avg_loss: float
    profit_factor: float
    sharpe_ratio: Optional[float] = None
    max_drawdown: float

class EngineAccuracy(BaseModel):
    """Per-engine accuracy tracking."""
    engine: EngineType
    total_signals: int
    correct_signals: int
    accuracy: Optional[float] = None  # Only after 30 days
    avg_confidence: float

# ==================== CONFIGURATION MODELS ====================

class APIConfig(BaseModel):
    """API configuration."""
    alpaca_api_key: str
    alpaca_secret_key: str
    alpaca_base_url: str = "https://paper-api.alpaca.markets"
    finnhub_api_key: str
    telegram_bot_token: Optional[str] = None
    ccxt_exchange: str = "binance"

class EngineConfig(BaseModel):
    """Engine configuration."""
    pathfinder_lookback_days: int = 7300  # 20 years
    pathfinder_dtw_window: int = 90
    pulseengine_sources: int = 7
    regimeiq_macro_factors: int = 8
    convergence_threshold: float = 0.90  # 90% for TRIPLE LOCK

# ==================== HEALTH CHECK ====================

class HealthStatus(BaseModel):
    """System health status."""
    status: str
    timestamp: datetime
    version: str
    engines: Dict[str, str]  # Engine status
    data_sources: Dict[str, str]  # Data source status
