"""
KHEIRIA Edge Score - 8-Layer Fusion Scoring Engine
Combines technical, sentiment, institutional, and macro factors
"""

import numpy as np
from typing import Dict, Tuple
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

class KHEIRIAEdgeScore:
    """
    8-Layer Fusion Scoring System:
    1. Momentum & RSI (25%)
    2. Volume Surge (20%)
    3. Relative Strength (20%)
    4. Volatility Squeeze (18%)
    5. News Sentiment (17%)
    6. Institutional Flow (bonus)
    7. VIX Adjustment (macro)
    8. Sector Correlation (penalty)
    """
    
    # Weighting factors
    MOMENTUM_RSI_WEIGHT = 0.25
    VOLUME_SURGE_WEIGHT = 0.20
    RELATIVE_STRENGTH_WEIGHT = 0.20
    VOLATILITY_SQUEEZE_WEIGHT = 0.18
    NEWS_SENTIMENT_WEIGHT = 0.17
    
    # Confidence bounds
    MIN_CONFIDENCE = 50.0
    MAX_CONFIDENCE = 95.0
    TARGET_CONFIDENCE = 75.0
    
    # Adjustment factors
    VOLUME_CONFIRMATION_BONUS = 5.0
    INSTITUTIONAL_FLOW_BONUS = 3.0
    VIX_ADJUSTMENT_RANGE = (-5.0, 10.0)
    SECTOR_EXPOSURE_CAP = 0.30
    CORRELATION_THRESHOLD = 0.75
    CORRELATION_PENALTY = -5.0
    
    def __init__(self):
        self.logger = logger
    
    def calculate_momentum_rsi_score(self, rsi: float, macd_signal: float, momentum: float) -> float:
        """
        Layer 1: Momentum & RSI (25% weight)
        RSI: 30-70 range is neutral, <30 is oversold (bullish), >70 is overbought (bearish)
        MACD: Positive histogram is bullish, negative is bearish
        Momentum: Rate of change indicator
        """
        rsi_score = 0.0
        
        # RSI scoring
        if rsi < 30:
            rsi_score = 75.0  # Oversold - strong buy signal
        elif rsi < 40:
            rsi_score = 60.0
        elif rsi < 50:
            rsi_score = 50.0
        elif rsi < 60:
            rsi_score = 50.0
        elif rsi < 70:
            rsi_score = 40.0
        else:
            rsi_score = 25.0  # Overbought - weak buy
        
        # MACD adjustment
        if macd_signal > 0:
            rsi_score += 10.0
        elif macd_signal < -0.5:
            rsi_score -= 10.0
        
        # Momentum adjustment
        if momentum > 0.02:
            rsi_score += 5.0
        elif momentum < -0.02:
            rsi_score -= 5.0
        
        return np.clip(rsi_score, 0, 100)
    
    def calculate_volume_surge_score(self, current_volume: float, avg_volume: float, volume_change: float) -> float:
        """
        Layer 2: Volume Surge (20% weight)
        Volume confirmation is critical for signal validity
        """
        if avg_volume == 0:
            return 50.0
        
        volume_ratio = current_volume / avg_volume
        
        if volume_ratio > 2.0:
            return 85.0  # Extreme volume surge
        elif volume_ratio > 1.5:
            return 75.0  # Strong volume
        elif volume_ratio > 1.2:
            return 65.0  # Moderate volume
        elif volume_ratio > 1.0:
            return 55.0  # Slight increase
        else:
            return 35.0  # Low volume - weak signal
    
    def calculate_relative_strength_score(self, symbol_return: float, market_return: float, sector_return: float) -> float:
        """
        Layer 3: Relative Strength (20% weight)
        How well the symbol is performing vs market and sector
        """
        relative_strength = symbol_return - market_return
        sector_relative = symbol_return - sector_return
        
        score = 50.0
        
        # Outperformance bonus
        if relative_strength > 0.05:
            score += 25.0
        elif relative_strength > 0.02:
            score += 15.0
        elif relative_strength > 0:
            score += 5.0
        else:
            score -= 10.0
        
        # Sector outperformance
        if sector_relative > 0.03:
            score += 10.0
        
        return np.clip(score, 0, 100)
    
    def calculate_volatility_squeeze_score(self, atr: float, bollinger_width: float, historical_volatility: float) -> float:
        """
        Layer 4: Volatility Squeeze (18% weight)
        Bollinger Band squeeze precedes big moves
        """
        # Normalize bollinger width relative to ATR
        squeeze_ratio = bollinger_width / atr if atr > 0 else 1.0
        
        if squeeze_ratio < 1.5:
            return 80.0  # Extreme squeeze - breakout imminent
        elif squeeze_ratio < 2.0:
            return 70.0  # Moderate squeeze
        elif squeeze_ratio < 2.5:
            return 60.0  # Normal volatility
        else:
            return 40.0  # High volatility - less predictable
    
    def calculate_news_sentiment_score(self, sentiment: float, sentiment_strength: float) -> float:
        """
        Layer 5: News Sentiment (17% weight)
        Sentiment from Finnhub: -1 to +1
        """
        base_score = 50.0 + (sentiment * 25.0)  # Convert -1..1 to 25..75
        
        # Strength adjustment
        if abs(sentiment_strength) > 0.7:
            base_score += 10.0
        elif abs(sentiment_strength) > 0.5:
            base_score += 5.0
        
        return np.clip(base_score, 0, 100)
    
    def apply_volume_confirmation_bonus(self, base_score: float, volume_surge: float) -> float:
        """
        Bonus Layer: Volume Confirmation
        Strong volume confirms technical signals
        """
        if volume_surge > 1.5:
            return base_score + self.VOLUME_CONFIRMATION_BONUS
        return base_score
    
    def apply_institutional_flow_bonus(self, base_score: float, institutional_flow: float) -> float:
        """
        Bonus Layer: Institutional Flow Alignment
        When institutions are buying/selling in same direction
        """
        if abs(institutional_flow) > 0.6:
            return base_score + self.INSTITUTIONAL_FLOW_BONUS
        return base_score
    
    def apply_vix_adjustment(self, base_score: float, vix: float) -> float:
        """
        Macro Layer: VIX Adjustment
        Higher VIX = more volatility = less reliable signals
        """
        if vix < 15:
            adjustment = 5.0  # Low volatility environment - boost confidence
        elif vix < 20:
            adjustment = 0.0
        elif vix < 30:
            adjustment = -3.0
        else:
            adjustment = -8.0  # High volatility - reduce confidence
        
        return base_score + adjustment
    
    def apply_sector_correlation_penalty(self, base_score: float, sector_correlation: float) -> float:
        """
        Penalty Layer: Sector Correlation
        If too many signals in same sector, reduce confidence
        """
        if sector_correlation > self.CORRELATION_THRESHOLD:
            return base_score + self.CORRELATION_PENALTY
        return base_score
    
    def calculate_edge_score(self, 
                            rsi: float,
                            macd_signal: float,
                            momentum: float,
                            current_volume: float,
                            avg_volume: float,
                            volume_change: float,
                            symbol_return: float,
                            market_return: float,
                            sector_return: float,
                            atr: float,
                            bollinger_width: float,
                            historical_volatility: float,
                            news_sentiment: float,
                            sentiment_strength: float,
                            vix: float,
                            institutional_flow: float = 0.0,
                            sector_correlation: float = 0.0) -> Tuple[float, Dict]:
        """
        Calculate complete KHEIRIA Edge Score with all 8 layers
        Returns: (confidence_score, details_dict)
        """
        
        # Calculate base layers
        momentum_score = self.calculate_momentum_rsi_score(rsi, macd_signal, momentum)
        volume_score = self.calculate_volume_surge_score(current_volume, avg_volume, volume_change)
        strength_score = self.calculate_relative_strength_score(symbol_return, market_return, sector_return)
        volatility_score = self.calculate_volatility_squeeze_score(atr, bollinger_width, historical_volatility)
        sentiment_score = self.calculate_news_sentiment_score(news_sentiment, sentiment_strength)
        
        # Weighted combination of 5 main factors
        base_score = (
            momentum_score * self.MOMENTUM_RSI_WEIGHT +
            volume_score * self.VOLUME_SURGE_WEIGHT +
            strength_score * self.RELATIVE_STRENGTH_WEIGHT +
            volatility_score * self.VOLATILITY_SQUEEZE_WEIGHT +
            sentiment_score * self.NEWS_SENTIMENT_WEIGHT
        )
        
        # Apply bonus layers
        adjusted_score = base_score
        adjusted_score = self.apply_volume_confirmation_bonus(adjusted_score, current_volume / avg_volume if avg_volume > 0 else 1.0)
        adjusted_score = self.apply_institutional_flow_bonus(adjusted_score, institutional_flow)
        
        # Apply macro adjustments
        adjusted_score = self.apply_vix_adjustment(adjusted_score, vix)
        adjusted_score = self.apply_sector_correlation_penalty(adjusted_score, sector_correlation)
        
        # Clamp to confidence bounds
        final_confidence = np.clip(adjusted_score, self.MIN_CONFIDENCE, self.MAX_CONFIDENCE)
        
        # Build details dictionary
        details = {
            "layer_1_momentum_rsi": momentum_score,
            "layer_2_volume_surge": volume_score,
            "layer_3_relative_strength": strength_score,
            "layer_4_volatility_squeeze": volatility_score,
            "layer_5_news_sentiment": sentiment_score,
            "base_score": base_score,
            "volume_confirmation_bonus": self.VOLUME_CONFIRMATION_BONUS if current_volume / avg_volume > 1.5 else 0,
            "institutional_flow_bonus": self.INSTITUTIONAL_FLOW_BONUS if abs(institutional_flow) > 0.6 else 0,
            "vix_adjustment": self.apply_vix_adjustment(0, vix),
            "sector_correlation_penalty": self.CORRELATION_PENALTY if sector_correlation > self.CORRELATION_THRESHOLD else 0,
            "final_confidence": final_confidence,
            "clamped": final_confidence != adjusted_score
        }
        
        return final_confidence, details


# Singleton instance
edge_score_engine = KHEIRIAEdgeScore()
