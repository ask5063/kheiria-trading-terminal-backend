"""
Signals Router - Three AI Engines (PathFinder, PulseEngine, RegimeIQ)
"""

from fastapi import APIRouter, HTTPException, Query
from datetime import datetime
from typing import List, Optional
from models import Signal, SignalRequest, SignalResponse, SignalType, EngineType, EngineSignal
from scoring_engine import edge_score_engine
from typing import Tuple
import logging
import random

logger = logging.getLogger(__name__)
router = APIRouter()

# Mock data for demonstration
MOCK_SIGNALS = [
    {
        "symbol": "NVDA",
        "signal_type": "BUY",
        "pathfinder_confidence": 92,
        "pulseengine_confidence": 88,
        "regimeiq_confidence": 85,
        "entry": 875.50,
        "stop": 850.00,
        "target_1": 920.00,
        "target_2": 950.00,
        "atr": 12.5,
        "rsi": 35,
        "news_sentiment": 0.65
    },
    {
        "symbol": "TSLA",
        "signal_type": "SELL",
        "pathfinder_confidence": 80,
        "pulseengine_confidence": 82,
        "regimeiq_confidence": 78,
        "entry": 245.30,
        "stop": 255.00,
        "target_1": 230.00,
        "target_2": 215.00,
        "atr": 8.2,
        "rsi": 72,
        "news_sentiment": -0.45
    },
    {
        "symbol": "AAPL",
        "signal_type": "BUY",
        "pathfinder_confidence": 85,
        "pulseengine_confidence": 87,
        "regimeiq_confidence": 83,
        "entry": 182.50,
        "stop": 175.00,
        "target_1": 195.00,
        "target_2": 205.00,
        "atr": 5.3,
        "rsi": 42,
        "news_sentiment": 0.55
    }
]

def create_engine_signal(engine: EngineType, confidence: float, signal_type: SignalType) -> EngineSignal:
    """Create an individual engine signal."""
    reasoning_map = {
        EngineType.PATHFINDER: f"Historical pattern match with {confidence:.0f}% similarity to bullish setups",
        EngineType.PULSEENGINE: f"7-source confluence at {confidence:.0f}% with technical + sentiment alignment",
        EngineType.REGIMEIQ: f"Macro regime supports {signal_type} at {confidence:.0f}% conviction"
    }
    
    return EngineSignal(
        engine=engine,
        signal=signal_type,
        confidence=min(95, max(50, confidence)),
        reasoning=reasoning_map[engine],
        timestamp=datetime.utcnow()
    )

def calculate_convergence_score(pf: float, pe: float, rq: float) -> Tuple[float, bool]:
    """Calculate convergence score and check for TRIPLE LOCK."""
    avg_confidence = (pf + pe + rq) / 3
    
    # Check for TRIPLE LOCK (all 3 at 90%+)
    triple_lock = pf >= 90 and pe >= 90 and rq >= 90
    
    # Convergence score based on how close all three are
    std_dev = ((pf - avg_confidence)**2 + (pe - avg_confidence)**2 + (rq - avg_confidence)**2) / 3
    convergence = 100 - (std_dev ** 0.5)  # Lower std dev = higher convergence
    
    return convergence, triple_lock

@router.post("/signals/generate", response_model=SignalResponse)
async def generate_signals(request: SignalRequest):
    """
    Generate trading signals using three AI engines.
    
    POST /api/signals/generate
    {
        "symbol": "NVDA",
        "timeframe": "1h",
        "include_technical": true,
        "include_sentiment": true
    }
    """
    try:
        logger.info(f"Generating signals for {request.symbol}")
        
        # Find mock signal
        mock_signal = next((s for s in MOCK_SIGNALS if s["symbol"] == request.symbol), None)
        
        if not mock_signal:
            raise HTTPException(status_code=404, detail=f"No signal data for {request.symbol}")
        
        # Create engine signals
        signal_type = SignalType[mock_signal["signal_type"]]
        
        pathfinder = create_engine_signal(
            EngineType.PATHFINDER,
            mock_signal["pathfinder_confidence"],
            signal_type
        )
        pulseengine = create_engine_signal(
            EngineType.PULSEENGINE,
            mock_signal["pulseengine_confidence"],
            signal_type
        )
        regimeiq = create_engine_signal(
            EngineType.REGIMEIQ,
            mock_signal["regimeiq_confidence"],
            signal_type
        )
        
        # Calculate convergence
        convergence, triple_lock = calculate_convergence_score(
            pathfinder.confidence,
            pulseengine.confidence,
            regimeiq.confidence
        )
        
        # Create complete signal
        signal = Signal(
            id=f"{request.symbol}_{datetime.utcnow().timestamp()}",
            symbol=request.symbol,
            signal_type=signal_type,
            timestamp=datetime.utcnow(),
            pathfinder=pathfinder,
            pulseengine=pulseengine,
            regimeiq=regimeiq,
            convergence_score=convergence,
            triple_lock=triple_lock,
            entry_price=mock_signal["entry"],
            stop_loss=mock_signal["stop"],
            take_profit_1=mock_signal["target_1"],
            take_profit_2=mock_signal["target_2"],
            atr=mock_signal["atr"],
            rsi=mock_signal["rsi"],
            macd={"histogram": 0.5, "signal": 0.3, "macd": 0.8},
            bollinger_bands={"upper": 890, "middle": 875, "lower": 860},
            volume_surge=1.45,
            news_sentiment=mock_signal["news_sentiment"],
            social_sentiment=0.35
        )
        
        return SignalResponse(
            signals=[signal],
            total=1,
            timestamp=datetime.utcnow()
        )
    
    except Exception as e:
        logger.error(f"Error generating signals: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/signals/latest", response_model=SignalResponse)
async def get_latest_signals(limit: int = Query(10, ge=1, le=100)):
    """Get latest signals from all three engines."""
    try:
        signals = []
        
        for mock_signal in MOCK_SIGNALS[:limit]:
            signal_type = SignalType[mock_signal["signal_type"]]
            
            pathfinder = create_engine_signal(EngineType.PATHFINDER, mock_signal["pathfinder_confidence"], signal_type)
            pulseengine = create_engine_signal(EngineType.PULSEENGINE, mock_signal["pulseengine_confidence"], signal_type)
            regimeiq = create_engine_signal(EngineType.REGIMEIQ, mock_signal["regimeiq_confidence"], signal_type)
            
            convergence, triple_lock = calculate_convergence_score(
                pathfinder.confidence,
                pulseengine.confidence,
                regimeiq.confidence
            )
            
            signal = Signal(
                id=f"{mock_signal['symbol']}_{datetime.utcnow().timestamp()}",
                symbol=mock_signal["symbol"],
                signal_type=signal_type,
                timestamp=datetime.utcnow(),
                pathfinder=pathfinder,
                pulseengine=pulseengine,
                regimeiq=regimeiq,
                convergence_score=convergence,
                triple_lock=triple_lock,
                entry_price=mock_signal["entry"],
                stop_loss=mock_signal["stop"],
                take_profit_1=mock_signal["target_1"],
                take_profit_2=mock_signal["target_2"],
                atr=mock_signal["atr"],
                rsi=mock_signal["rsi"],
                macd={"histogram": 0.5, "signal": 0.3, "macd": 0.8},
                bollinger_bands={"upper": 890, "middle": 875, "lower": 860},
                volume_surge=1.45,
                news_sentiment=mock_signal["news_sentiment"],
                social_sentiment=0.35
            )
            signals.append(signal)
        
        return SignalResponse(
            signals=signals,
            total=len(signals),
            timestamp=datetime.utcnow()
        )
    
    except Exception as e:
        logger.error(f"Error fetching latest signals: {e}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/signals/triple-lock")
async def get_triple_lock_signals():
    """Get only TRIPLE LOCK signals (all 3 engines at 90%+)."""
    try:
        triple_lock_signals = []
        
        for mock_signal in MOCK_SIGNALS:
            if (mock_signal["pathfinder_confidence"] >= 90 and
                mock_signal["pulseengine_confidence"] >= 90 and
                mock_signal["regimeiq_confidence"] >= 90):
                
                signal_type = SignalType[mock_signal["signal_type"]]
                
                pathfinder = create_engine_signal(EngineType.PATHFINDER, mock_signal["pathfinder_confidence"], signal_type)
                pulseengine = create_engine_signal(EngineType.PULSEENGINE, mock_signal["pulseengine_confidence"], signal_type)
                regimeiq = create_engine_signal(EngineType.REGIMEIQ, mock_signal["regimeiq_confidence"], signal_type)
                
                signal = Signal(
                    id=f"{mock_signal['symbol']}_triple_lock",
                    symbol=mock_signal["symbol"],
                    signal_type=signal_type,
                    timestamp=datetime.utcnow(),
                    pathfinder=pathfinder,
                    pulseengine=pulseengine,
                    regimeiq=regimeiq,
                    convergence_score=95.0,
                    triple_lock=True,
                    entry_price=mock_signal["entry"],
                    stop_loss=mock_signal["stop"],
                    take_profit_1=mock_signal["target_1"],
                    take_profit_2=mock_signal["target_2"],
                    atr=mock_signal["atr"],
                    rsi=mock_signal["rsi"],
                    macd={"histogram": 0.5, "signal": 0.3, "macd": 0.8},
                    bollinger_bands={"upper": 890, "middle": 875, "lower": 860},
                    volume_surge=1.45,
                    news_sentiment=mock_signal["news_sentiment"],
                    social_sentiment=0.35
                )
                triple_lock_signals.append(signal)
        
        return SignalResponse(
            signals=triple_lock_signals,
            total=len(triple_lock_signals),
            timestamp=datetime.utcnow()
        )
    
    except Exception as e:
        logger.error(f"Error fetching TRIPLE LOCK signals: {e}")
        raise HTTPException(status_code=500, detail=str(e))
