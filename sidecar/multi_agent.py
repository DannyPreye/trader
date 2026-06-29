"""
Multi-Agent Trading System
A complete autonomous trading company with specialized AI agents.
"""

import asyncio
import json
import logging
import uuid
import time
import copy
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, Callable
from dataclasses import dataclass, field
from enum import Enum
from collections import defaultdict, deque
import random
import math

import pandas as pd
import numpy as np

logger = logging.getLogger(__name__)

# ============================================================================
# Agent Framework
# ============================================================================

class AgentCapability(Enum):
    ANALYZE_CHART = "analyze_chart"
    CALCULATE_INDICATOR = "calculate_indicator"
    DRAW_ON_CHART = "draw_on_chart"
    DETECT_PATTERN = "detect_pattern"
    GENERATE_SIGNAL = "generate_signal"
    MANAGE_RISK = "manage_risk"
    ANALYZE_NEWS = "analyze_news"
    OPTIMIZE_STRATEGY = "optimize_strategy"
    EXECUTE_TRADE = "execute_trade"
    MONITOR_PORTFOLIO = "monitor_portfolio"
    RESEARCH = "research"
    REPORT = "report"

@dataclass
class Tool:
    """A tool that an agent can use."""
    name: str
    description: str
    parameters: Dict[str, str]
    handler: Callable

@dataclass
class Message:
    """Message between agents."""
    id: str
    sender: str
    receiver: str  # 'all' for broadcast
    content: Dict
    timestamp: float
    priority: str = "normal"  # low, normal, high, urgent

@dataclass
class Agent:
    """Base agent class."""
    id: str
    name: str
    role: str
    capabilities: List[AgentCapability]
    tools: List[Tool]
    memory: deque = field(default_factory=lambda: deque(maxlen=1000))
    goals: List[str] = field(default_factory=list)
    trust_score: float = 0.5  # How much other agents trust this agent
    accuracy_score: float = 0.5  # How accurate this agent's predictions are

@dataclass
class TradeDecision:
    """A trade decision made by the system."""
    id: str
    timestamp: float
    symbol: str
    direction: str  # long, short
    entry_price: float
    position_size: float
    stop_loss: float
    take_profit: float
    confidence: float
    reasoning: str
    agents_involved: List[str]
    expected_return: float
    risk_score: float

# ============================================================================
# Tool Registry
# ============================================================================

class ToolRegistry:
    """Central registry of all available tools."""
    
    def __init__(self, market_data_provider=None, pattern_detector=None, indicator_calculator=None):
        self.tools: Dict[str, Tool] = {}
        self.market_data = market_data_provider
        self.pattern_detector = pattern_detector
        self.indicator_calculator = indicator_calculator
        
    def register(self, tool: Tool):
        self.tools[tool.name] = tool
        
    def get_tool(self, name: str) -> Optional[Tool]:
        return self.tools.get(name)
    
    def list_tools(self) -> List[Dict]:
        return [
            {"name": t.name, "description": t.description, "parameters": t.parameters}
            for t in self.tools.values()
        ]

# ============================================================================
# Agent Implementations
# ============================================================================

class MarketAnalystAgent(Agent):
    """Analyzes market conditions, trends, and volatility."""
    
    def __init__(self, tool_registry: ToolRegistry):
        super().__init__(
            id="market_analyst",
            name="Marcus",
            role="Chief Market Analyst",
            capabilities=[
                AgentCapability.ANALYZE_CHART,
                AgentCapability.CALCULATE_INDICATOR,
                AgentCapability.DETECT_PATTERN,
                AgentCapability.RESEARCH
            ],
            tools=[]
        )
        self.tool_registry = tool_registry
        self.current_analysis = {}
        
    async def analyze(self, symbol: str, bars: pd.DataFrame) -> Dict:
        """Perform comprehensive market analysis."""
        analysis = {
            "timestamp": time.time(),
            "symbol": symbol,
            "regime": self._detect_regime(bars),
            "trend": self._analyze_trend(bars),
            "volatility": self._measure_volatility(bars),
            "momentum": self._measure_momentum(bars),
            "support_resistance": self._find_support_resistance(bars),
            "volume_profile": self._analyze_volume(bars),
            "recommendation": None
        }
        
        # Generate recommendation based on analysis
        analysis["recommendation"] = self._generate_recommendation(analysis)
        
        self.memory.append({
            "type": "analysis",
            "symbol": symbol,
            "analysis": analysis
        })
        
        self.current_analysis[symbol] = analysis
        return analysis
    
    def _detect_regime(self, bars: pd.DataFrame) -> str:
        """Detect current market regime."""
        if len(bars) < 50:
            return "unknown"
        
        close = bars['close'].values
        returns = np.diff(close) / close[:-1]
        volatility = np.std(returns[-20:]) * np.sqrt(252)
        
        # Calculate trend
        sma_20 = bars['close'].rolling(20).mean().iloc[-1]
        sma_50 = bars['close'].rolling(50).mean().iloc[-1] if len(bars) >= 50 else sma_20
        current = bars['close'].iloc[-1]
        
        trend_strength = (sma_20 - sma_50) / sma_50 if sma_50 != 0 else 0
        
        if volatility > 0.3:
            return "volatile"
        elif volatility < 0.1 and abs(trend_strength) < 0.02:
            return "calm"
        elif trend_strength > 0.03:
            return "uptrend"
        elif trend_strength < -0.03:
            return "downtrend"
        else:
            return "ranging"
    
    def _analyze_trend(self, bars: pd.DataFrame) -> Dict:
        """Analyze trend direction and strength."""
        if len(bars) < 20:
            return {"direction": "unknown", "strength": 0}
        
        # Multiple timeframe analysis
        trends = {}
        for period in [10, 20, 50]:
            if len(bars) >= period:
                sma = bars['close'].rolling(period).mean()
                current = bars['close'].iloc[-1]
                trend_ma = sma.iloc[-1]
                
                if current > trend_ma * 1.02:
                    trends[f"TF_{period}"] = "bullish"
                elif current < trend_ma * 0.98:
                    trends[f"TF_{period}"] = "bearish"
                else:
                    trends[f"TF_{period}"] = "neutral"
        
        # Overall trend
        bullish_count = sum(1 for v in trends.values() if v == "bullish")
        bearish_count = sum(1 for v in trends.values() if v == "bearish")
        
        if bullish_count >= 2:
            direction = "bullish"
            strength = bullish_count / max(len(trends), 1)
        elif bearish_count >= 2:
            direction = "bearish"
            strength = bearish_count / max(len(trends), 1)
        else:
            direction = "neutral"
            strength = 0.5
            
        return {"direction": direction, "strength": strength, "details": trends}
    
    def _measure_volatility(self, bars: pd.DataFrame) -> Dict:
        """Measure market volatility."""
        if len(bars) < 20:
            return {"level": "unknown", "atr_percent": 0}
        
        high = bars['high'].values
        low = bars['low'].values
        close = bars['close'].values
        
        # ATR
        tr = np.maximum(
            high[1:] - low[1:],
            np.maximum(
                abs(high[1:] - close[:-1]),
                abs(low[1:] - close[:-1])
            )
        )
        atr = np.mean(tr[-14:])
        atr_percent = atr / close[-1] * 100 if close[-1] != 0 else 0
        
        # Historical volatility
        returns = np.diff(close) / close[:-1]
        hist_vol = np.std(returns[-20:]) * np.sqrt(252) * 100
        
        if atr_percent > 3:
            level = "high"
        elif atr_percent > 1.5:
            level = "medium"
        else:
            level = "low"
            
        return {
            "level": level,
            "atr_percent": atr_percent,
            "hist_volatility": hist_vol,
            "atr_value": atr
        }
    
    def _measure_momentum(self, bars: pd.DataFrame) -> Dict:
        """Measure price momentum."""
        if len(bars) < 20:
            return {"value": 0, "signal": "neutral"}
        
        close = bars['close'].values
        
        # RSI
        delta = np.diff(close)
        gain = np.where(delta > 0, delta, 0)
        loss = np.where(delta < 0, -delta, 0)
        
        avg_gain = np.mean(gain[-14:])
        avg_loss = np.mean(loss[-14:])
        
        if avg_loss == 0:
            rsi = 100
        else:
            rs = avg_gain / avg_loss
            rsi = 100 - (100 / (1 + rs))
        
        # MACD
        ema12 = pd.Series(close).ewm(span=12).mean().iloc[-1]
        ema26 = pd.Series(close).ewm(span=26).mean().iloc[-1]
        macd = ema12 - ema26
        
        signal = "neutral"
        if rsi > 70:
            signal = "overbought"
        elif rsi < 30:
            signal = "oversold"
            
        return {
            "rsi": rsi,
            "macd": macd,
            "signal": signal,
            "momemtum_score": (rsi - 50) / 50  # -1 to 1
        }
    
    def _find_support_resistance(self, bars: pd.DataFrame) -> Dict:
        """Find key support and resistance levels."""
        if len(bars) < 50:
            return {"support": [], "resistance": []}
        
        highs = bars['high'].rolling(10).max()
        lows = bars['low'].rolling(10).min()
        
        # Find swing highs/lows
        swing_highs = []
        swing_lows = []
        
        for i in range(5, len(bars) - 5):
            if bars['high'].iloc[i] == highs.iloc[i] and bars['high'].iloc[i] > highs.iloc[i-5:i].max():
                swing_highs.append(bars['high'].iloc[i])
            if bars['low'].iloc[i] == lows.iloc[i] and bars['low'].iloc[i] < lows.iloc[i+1:i+6].min():
                swing_lows.append(bars['low'].iloc[i])
        
        # Cluster levels
        current = bars['close'].iloc[-1]
        
        resistance = sorted(set([h for h in swing_highs if h > current]))[:3]
        support = sorted(set([l for l in swing_lows if l < current]))[-3:]
        
        return {"support": support, "resistance": resistance}
    
    def _analyze_volume(self, bars: pd.DataFrame) -> Dict:
        """Analyze volume profile."""
        if len(bars) < 20:
            return {"profile": "unknown"}
        
        volume = bars['volume'].values
        avg_volume = np.mean(volume[-20:])
        current_volume = volume[-1]
        
        ratio = current_volume / avg_volume if avg_volume > 0 else 1
        
        if ratio > 1.5:
            profile = "high"
        elif ratio < 0.5:
            profile = "low"
        else:
            profile = "normal"
            
        return {
            "profile": profile,
            "ratio": ratio,
            "avg_volume": avg_volume
        }
    
    def _generate_recommendation(self, analysis: Dict) -> Dict:
        """Generate trading recommendation based on all analysis."""
        score = 0
        factors = []
        
        # Trend contribution
        if analysis["trend"]["direction"] == "bullish":
            score += 1 * analysis["trend"]["strength"]
            factors.append(f"Uptrend (strength: {analysis['trend']['strength']:.2f})")
        elif analysis["trend"]["direction"] == "bearish":
            score -= 1 * analysis["trend"]["strength"]
            factors.append(f"Downtrend (strength: {analysis['trend']['strength']:.2f})")
        
        # Momentum contribution
        rsi = analysis["momentum"]["rsi"]
        if rsi < 30:
            score += 0.5
            factors.append("Oversold RSI")
        elif rsi > 70:
            score -= 0.5
            factors.append("Overbought RSI")
            
        # Regime contribution
        regime = analysis["regime"]
        if regime == "uptrend":
            score += 0.5
        elif regime == "downtrend":
            score -= 0.5
            
        # Final recommendation
        if score > 0.5:
            recommendation = "buy"
        elif score < -0.5:
            recommendation = "sell"
        else:
            recommendation = "neutral"
            
        return {
            "action": recommendation,
            "score": score,
            "confidence": min(abs(score) / 2, 1.0),
            "factors": factors
        }


class PatternRecognitionAgent(Agent):
    """Identifies chart patterns and generates pattern-based signals."""
    
    def __init__(self, tool_registry: ToolRegistry):
        super().__init__(
            id="pattern_recognition",
            name="Vera",
            role="Pattern Recognition Specialist",
            capabilities=[
                AgentCapability.DETECT_PATTERN,
                AgentCapability.DRAW_ON_CHART,
                AgentCapability.ANALYZE_CHART
            ],
            tools=[]
        )
        self.tool_registry = tool_registry
        self.learned_patterns: Dict[str, Dict] = {}
        
    async def detect_patterns(self, symbol: str, bars: pd.DataFrame) -> List[Dict]:
        """Detect all known patterns in the chart."""
        patterns = []
        
        # Head and Shoulders
        hs = self._detect_head_shoulders(bars)
        if hs:
            patterns.append(hs)
            
        # Double Top/Bottom
        dt = self._detect_double_top(bars)
        if dt:
            patterns.append(dt)
            
        db = self._detect_double_bottom(bars)
        if db:
            patterns.append(db)
            
        # Triangles
        tri = self._detect_triangle(bars)
        if tri:
            patterns.append(tri)
            
        # Trendlines
        tl = self._detect_trendlines(bars)
        if tl:
            patterns.append(tl)
            
        # Update memory with detected patterns
        for pattern in patterns:
            self.memory.append({
                "type": "pattern",
                "symbol": symbol,
                "pattern": pattern
            })
            
        return patterns
    
    def _detect_head_shoulders(self, bars: pd.DataFrame) -> Optional[Dict]:
        """Detect Head and Shoulders pattern."""
        if len(bars) < 60:
            return None
            
        highs = bars['high'].rolling(5).max()
        
        # Find local maxima
        local_max = []
        for i in range(10, len(bars) - 10):
            if (highs.iloc[i] == bars['high'].iloc[i] and
                bars['high'].iloc[i] > bars['high'].iloc[i-5:i].max() and
                bars['high'].iloc[i] > bars['high'].iloc[i+1:i+6].max()):
                local_max.append((i, bars['high'].iloc[i]))
        
        if len(local_max) < 3:
            return None
            
        # Look for H&S pattern
        for i in range(len(local_max) - 2):
            left_shoulder = local_max[i]
            head = local_max[i + 1]
            right_shoulder = local_max[i + 2]
            
            # Head should be highest
            if head[1] > left_shoulder[1] and head[1] > right_shoulder[1]:
                # Shoulders should be similar height
                shoulder_diff = abs(left_shoulder[1] - right_shoulder[1]) / left_shoulder[1]
                if shoulder_diff < 0.05:  # Within 5%
                    return {
                        "type": "head_shoulders",
                        "bullish": False,
                        "points": [
                            {"time": int(bars['time'].iloc[left_shoulder[0]]), "price": left_shoulder[1]},
                            {"time": int(bars['time'].iloc[head[0]]), "price": head[1]},
                            {"time": int(bars['time'].iloc[right_shoulder[0]]), "price": right_shoulder[1]}
                        ],
                        "neckline": min(left_shoulder[1], right_shoulder[1]),
                        "confidence": 0.8,
                        "target": min(left_shoulder[1], right_shoulder[1]) - (head[1] - min(left_shoulder[1], right_shoulder[1]))
                    }
        
        return None
    
    def _detect_double_top(self, bars: pd.DataFrame) -> Optional[Dict]:
        """Detect Double Top pattern."""
        if len(bars) < 40:
            return None
            
        highs = bars['high'].values
        threshold = 0.02  # 2% tolerance
        
        for i in range(20, len(highs) - 20):
            # Find two similar highs
            if abs(highs[i] - highs[i-20]) / highs[i] < threshold:
                # Check if there's a trough between them
                trough = min(highs[i-19:i])
                if trough < highs[i] * 0.95:  # At least 5% drop
                    return {
                        "type": "double_top",
                        "bullish": False,
                        "points": [
                            {"time": int(bars['time'].iloc[i-20]), "price": highs[i-20]},
                            {"time": int(bars['time'].iloc[i]), "price": highs[i]}
                        ],
                        "neckline": trough,
                        "confidence": 0.75,
                        "target": trough - (highs[i] - trough)
                    }
                    
        return None
    
    def _detect_double_bottom(self, bars: pd.DataFrame) -> Optional[Dict]:
        """Detect Double Bottom pattern."""
        if len(bars) < 40:
            return None
            
        lows = bars['low'].values
        threshold = 0.02
        
        for i in range(20, len(lows) - 20):
            if abs(lows[i] - lows[i-20]) / lows[i] < threshold:
                peak = max(lows[i-19:i])
                if peak > lows[i] * 1.05:
                    return {
                        "type": "double_bottom",
                        "bullish": True,
                        "points": [
                            {"time": int(bars['time'].iloc[i-20]), "price": lows[i-20]},
                            {"time": int(bars['time'].iloc[i]), "price": lows[i]}
                        ],
                        "neckline": peak,
                        "confidence": 0.75,
                        "target": peak + (peak - lows[i])
                    }
                    
        return None
    
    def _detect_triangle(self, bars: pd.DataFrame) -> Optional[Dict]:
        """Detect Triangle patterns."""
        if len(bars) < 40:
            return None
            
        recent = bars.tail(40)
        highs = recent['high'].values
        lows = recent['low'].values
        
        # Fit trendlines
        high_trend = np.polyfit(range(len(highs)), highs, 1)
        low_trend = np.polyfit(range(len(lows)), lows, 1)
        
        # Check for convergence
        high_slope = high_trend[0]
        low_slope = low_trend[0]
        
        if high_slope < 0 and low_slope > 0:
            pattern_type = "symmetrical_triangle"
        elif high_slope < 0 and low_slope > -0.01:
            pattern_type = "ascending_triangle"
        elif low_slope > 0 and high_slope < 0.01:
            pattern_type = "descending_triangle"
        else:
            return None
            
        current_price = bars['close'].iloc[-1]
        
        return {
            "type": pattern_type,
            "bullish": pattern_type in ["symmetrical_triangle", "ascending_triangle"],
            "high_trendline": {"slope": high_slope, "intercept": high_trend[1]},
            "low_trendline": {"slope": low_slope, "intercept": low_trend[1]},
            "confidence": 0.7,
            "breakout_direction": "up" if pattern_type != "descending_triangle" else "down"
        }
    
    def _detect_trendlines(self, bars: pd.DataFrame) -> Optional[Dict]:
        """Detect significant trendlines."""
        if len(bars) < 30:
            return None
            
        # Find swing highs for resistance
        highs = bars['high'].rolling(5).max()
        swing_highs = []
        for i in range(5, len(bars) - 5):
            if highs.iloc[i] == bars['high'].iloc[i]:
                swing_highs.append((i, bars['high'].iloc[i]))
        
        # Find swing lows for support
        lows = bars['low'].rolling(5).min()
        swing_lows = []
        for i in range(5, len(bars) - 5):
            if lows.iloc[i] == bars['low'].iloc[i]:
                swing_lows.append((i, bars['low'].iloc[i]))
        
        if len(swing_highs) >= 2 and len(swing_lows) >= 2:
            return {
                "type": "trendlines",
                "resistance": {
                    "points": [(int(bars['time'].iloc[h[0]]), h[1]) for h in swing_highs[-3:]]
                },
                "support": {
                    "points": [(int(bars['time'].iloc[l[0]]), l[1]) for l in swing_lows[-3:]]
                },
                "confidence": 0.65
            }
            
        return None


class RiskManagerAgent(Agent):
    """Manages risk, position sizing, and portfolio risk."""
    
    def __init__(self, tool_registry: ToolRegistry):
        super().__init__(
            id="risk_manager",
            name="Elena",
            role="Chief Risk Officer",
            capabilities=[
                AgentCapability.MANAGE_RISK,
                AgentCapability.MONITOR_PORTFOLIO
            ],
            tools=[]
        )
        self.tool_registry = tool_registry
        self.max_risk_per_trade = 0.02  # 2% max risk
        self.max_portfolio_risk = 0.10   # 10% max portfolio risk
        self.current_positions: Dict[str, Dict] = {}
        self.daily_loss_limit = 0.05  # 5% daily loss limit
        
    async def calculate_position_size(self, symbol: str, entry_price: float, 
                                     stop_loss: float, portfolio_value: float) -> Dict:
        """Calculate optimal position size based on risk management rules."""
        
        # Calculate risk amount
        risk_amount = portfolio_value * self.max_risk_per_trade
        
        # Calculate stop loss distance
        stop_distance = abs(entry_price - stop_loss) / entry_price
        
        # Calculate position size
        if stop_distance == 0:
            return {"size": 0, "reason": "No stop loss"}
            
        position_value = risk_amount / stop_distance
        shares = int(position_value / entry_price)
        
        # Check portfolio risk
        current_portfolio_risk = self._calculate_current_portfolio_risk()
        potential_portfolio_risk = current_portfolio_risk + (position_value / portfolio_value)
        
        if potential_portfolio_risk > self.max_portfolio_risk:
            # Reduce position size
            available_risk = self.max_portfolio_risk - current_portfolio_risk
            reduced_position = (available_risk * portfolio_value) / stop_distance
            shares = int(reduced_position / entry_price)
            
        return {
            "size": shares,
            "position_value": shares * entry_price,
            "risk_amount": shares * abs(entry_price - stop_loss),
            "risk_percent": (shares * abs(entry_price - stop_loss)) / portfolio_value,
            "reason": "adjusted" if shares < position_value / entry_price else "full"
        }
    
    def _calculate_current_portfolio_risk(self) -> float:
        """Calculate current portfolio risk exposure."""
        total_risk = 0
        for pos in self.current_positions.values():
            total_risk += pos.get("risk_percent", 0)
        return total_risk
    
    async def validate_trade(self, trade: TradeDecision, portfolio_value: float) -> Dict:
        """Validate if a trade meets risk management criteria."""
        validations = []
        is_valid = True
        
        # Check position size
        if trade.position_size <= 0:
            validations.append({"check": "position_size", "passed": False, "reason": "Zero or negative size"})
            is_valid = False
        else:
            validations.append({"check": "position_size", "passed": True})
            
        # Check risk per trade
        trade_risk = trade.position_size * abs(trade.entry_price - trade.stop_loss)
        trade_risk_percent = trade_risk / portfolio_value
        if trade_risk_percent > self.max_risk_per_trade:
            validations.append({
                "check": "risk_per_trade", 
                "passed": False, 
                "reason": f"Risk {trade_risk_percent:.2%} exceeds limit {self.max_risk_per_trade:.2%}"
            })
            is_valid = False
        else:
            validations.append({"check": "risk_per_trade", "passed": True})
            
        # Check portfolio risk
        current_risk = self._calculate_current_portfolio_risk()
        if current_risk + trade_risk_percent > self.max_portfolio_risk:
            validations.append({
                "check": "portfolio_risk", 
                "passed": False, 
                "reason": f"Portfolio risk would exceed limit"
            })
            is_valid = False
        else:
            validations.append({"check": "portfolio_risk", "passed": True})
            
        # Check confidence threshold
        if trade.confidence < 0.5:
            validations.append({
                "check": "confidence", 
                "passed": False, 
                "reason": f"Confidence {trade.confidence:.2f} below threshold"
            })
            is_valid = False
        else:
            validations.append({"check": "confidence", "passed": True})
            
        return {
            "is_valid": is_valid,
            "validations": validations,
            "adjusted_confidence": trade.confidence if is_valid else trade.confidence * 0.5
        }
    
    async def calculate_stop_loss(self, entry_price: float, direction: str, 
                                 atr: float, volatility: str) -> float:
        """Calculate appropriate stop loss based on volatility."""
        if volatility == "high":
            multiplier = 2.5
        elif volatility == "medium":
            multiplier = 2.0
        else:
            multiplier = 1.5
            
        stop_distance = atr * multiplier
        
        if direction == "long":
            return entry_price - stop_distance
        else:
            return entry_price + stop_distance
    
    async def calculate_take_profit(self, entry_price: float, stop_loss: float,
                                   direction: str, risk_reward_ratio: float = 2.0) -> float:
        """Calculate take profit based on risk:reward ratio."""
        risk = abs(entry_price - stop_loss)
        reward = risk * risk_reward_ratio
        
        if direction == "long":
            return entry_price + reward
        else:
            return entry_price - reward


class SignalGeneratorAgent(Agent):
    """Generates trading signals by combining inputs from all other agents."""
    
    def __init__(self, tool_registry: ToolRegistry, market_analyst: MarketAnalystAgent,
                 pattern_agent: PatternRecognitionAgent, risk_agent: RiskManagerAgent):
        super().__init__(
            id="signal_generator",
            name="Alex",
            role="Chief Trading Officer",
            capabilities=[
                AgentCapability.GENERATE_SIGNAL,
                AgentCapability.ANALYZE_CHART,
                AgentCapability.MANAGE_RISK
            ],
            tools=[]
        )
        self.tool_registry = tool_registry
        self.market_analyst = market_analyst
        self.pattern_agent = pattern_agent
        self.risk_agent = risk_agent
        self.signal_history: deque = deque(maxlen=100)
        
    async def generate_signal(self, symbol: str, bars: pd.DataFrame, 
                           portfolio_value: float) -> Optional[TradeDecision]:
        """Generate a trading signal based on all available analysis."""
        
        # Get analysis from other agents
        market_analysis = await self.market_analyst.analyze(symbol, bars)
        patterns = await self.pattern_agent.detect_patterns(symbol, bars)
        
        # Calculate signal score
        signal_score = 0
        contributing_factors = []
        
        # Market trend contribution (40%)
        trend_score = 0
        if market_analysis["trend"]["direction"] == "bullish":
            trend_score = market_analysis["trend"]["strength"]
        elif market_analysis["trend"]["direction"] == "bearish":
            trend_score = -market_analysis["trend"]["strength"]
        signal_score += trend_score * 0.4
        contributing_factors.append(f"Trend: {trend_score * 0.4:.2f}")
        
        # Momentum contribution (20%)
        momentum_score = market_analysis["momentum"]["momemtum_score"]
        signal_score += momentum_score * 0.2
        contributing_factors.append(f"Momentum: {momentum_score * 0.2:.2f}")
        
        # Pattern contribution (25%)
        pattern_score = 0
        bullish_patterns = [p for p in patterns if p.get("bullish", False)]
        bearish_patterns = [p for p in patterns if not p.get("bullish", True)]
        
        for pattern in bullish_patterns:
            pattern_score += pattern.get("confidence", 0.5)
        for pattern in bearish_patterns:
            pattern_score -= pattern.get("confidence", 0.5)
            
        if bullish_patterns or bearish_patterns:
            pattern_score = pattern_score / (len(bullish_patterns) + len(bearish_patterns))
        signal_score += pattern_score * 0.25
        contributing_factors.append(f"Patterns: {pattern_score * 0.25:.2f}")
        
        # Regime contribution (15%)
        regime = market_analysis["regime"]
        regime_score = 0
        if regime in ["uptrend", "calm"]:
            regime_score = 0.5
        elif regime in ["downtrend", "volatile"]:
            regime_score = -0.5
        signal_score += regime_score * 0.15
        contributing_factors.append(f"Regime: {regime_score * 0.15:.2f}")
        
        # Determine direction and entry
        if abs(signal_score) < 0.2:
            # Signal too weak
            return None
            
        direction = "long" if signal_score > 0 else "short"
        confidence = min(abs(signal_score), 1.0)
        
        entry_price = bars['close'].iloc[-1]
        atr = market_analysis["volatility"].get("atr_value", entry_price * 0.02)
        volatility = market_analysis["volatility"].get("level", "medium")
        
        # Calculate stop loss and take profit
        stop_loss = await self.risk_agent.calculate_stop_loss(
            entry_price, direction, atr, volatility
        )
        take_profit = await self.risk_agent.calculate_take_profit(
            entry_price, stop_loss, direction
        )
        
        # Calculate position size
        position_calc = await self.risk_agent.calculate_position_size(
            symbol, entry_price, stop_loss, portfolio_value
        )
        
        # Create trade decision
        trade = TradeDecision(
            id=str(uuid.uuid4())[:8],
            timestamp=time.time(),
            symbol=symbol,
            direction=direction,
            entry_price=entry_price,
            position_size=position_calc["size"],
            stop_loss=stop_loss,
            take_profit=take_profit,
            confidence=confidence,
            reasoning=f"Signal score: {signal_score:.2f}. Factors: {', '.join(contributing_factors)}",
            agents_involved=["market_analyst", "pattern_recognition", "risk_manager", "signal_generator"],
            expected_return=abs(take_profit - entry_price) / entry_price,
            risk_score=abs(entry_price - stop_loss) / entry_price
        )
        
        # Validate trade
        validation = await self.risk_agent.validate_trade(trade, portfolio_value)
        trade.confidence = validation["adjusted_confidence"]
        
        if validation["is_valid"]:
            self.signal_history.append(trade)
            return trade
        else:
            logger.info(f"Trade rejected: {validation['validations']}")
            return None


class NewsSentimentAgent(Agent):
    """Analyzes news and social media for sentiment."""
    
    def __init__(self, tool_registry: ToolRegistry):
        super().__init__(
            id="news_sentiment",
            name="Nina",
            role="News & Sentiment Analyst",
            capabilities=[
                AgentCapability.ANALYZE_NEWS,
                AgentCapability.RESEARCH
            ],
            tools=[]
        )
        self.tool_registry = tool_registry
        self.sentiment_cache: Dict[str, List[Dict]] = defaultdict(list)
        
    async def analyze_sentiment(self, symbol: str, headlines: List[Dict]) -> Dict:
        """Analyze sentiment from news headlines."""
        if not headlines:
            return {
                "symbol": symbol,
                "sentiment": 0,
                "confidence": 0,
                "classification": "neutral",
                "headline_count": 0
            }
        
        # Simple sentiment scoring (in production, use FinBERT or similar)
        positive_words = ["bullish", "surge", "gain", "growth", "profit", "beat", "upgrade", "rally", "high"]
        negative_words = ["bearish", "drop", "loss", "miss", "downgrade", "crash", "low", "risk", "concern"]
        
        scores = []
        for headline in headlines:
            text = headline.get("title", "").lower()
            score = 0
            
            for word in positive_words:
                if word in text:
                    score += 1
            for word in negative_words:
                if word in text:
                    score -= 1
                    
            scores.append(score)
        
        avg_score = np.mean(scores) if scores else 0
        
        # Normalize to -1 to 1
        normalized_score = max(-1, min(1, avg_score / 3))
        
        classification = "neutral"
        if normalized_score > 0.3:
            classification = "bullish"
        elif normalized_score < -0.3:
            classification = "bearish"
            
        return {
            "symbol": symbol,
            "sentiment": normalized_score,
            "confidence": min(abs(normalized_score), 1.0),
            "classification": classification,
            "headline_count": len(headlines),
            "raw_score": avg_score
        }


class PortfolioManagerAgent(Agent):
    """Manages overall portfolio allocation and rebalancing."""
    
    def __init__(self, tool_registry: ToolRegistry):
        super().__init__(
            id="portfolio_manager",
            name="Sarah",
            role="Portfolio Manager",
            capabilities=[
                AgentCapability.MONITOR_PORTFOLIO,
                AgentCapability.MANAGE_RISK,
                AgentCapability.OPTIMIZE_STRATEGY
            ],
            tools=[]
        )
        self.tool_registry = tool_registry
        self.positions: Dict[str, Dict] = {}
        self.cash = 100000
        self.initial_capital = 100000
        
    async def get_portfolio_status(self) -> Dict:
        """Get current portfolio status."""
        total_value = self.cash
        positions_value = 0
        
        for symbol, pos in self.positions.items():
            current_value = pos["shares"] * pos["current_price"]
            positions_value += current_value
            total_value += current_value
            
        total_return = (total_value - self.initial_capital) / self.initial_capital
        positions_count = len(self.positions)
        
        return {
            "total_value": total_value,
            "cash": self.cash,
            "positions_value": positions_value,
            "total_return": total_return,
            "positions_count": positions_count,
            "positions": [
                {
                    "symbol": symbol,
                    "shares": pos["shares"],
                    "avg_entry": pos["avg_entry"],
                    "current_price": pos["current_price"],
                    "pnl": (pos["current_price"] - pos["avg_entry"]) * pos["shares"],
                    "pnl_percent": (pos["current_price"] - pos["avg_entry"]) / pos["avg_entry"]
                }
                for symbol, pos in self.positions.items()
            ]
        }
    
    async def rebalance(self, target_allocations: Dict[str, float]) -> List[Dict]:
        """Rebalance portfolio to target allocations."""
        current_status = await self.get_portfolio_status()
        rebalancing_actions = []
        
        for symbol, target_pct in target_allocations.items():
            target_value = current_status["total_value"] * target_pct
            current_pos = self.positions.get(symbol)
            
            if current_pos:
                current_value = current_pos["shares"] * current_pos["current_price"]
            else:
                current_value = 0
                
            diff = target_value - current_value
            
            if abs(diff) > current_status["total_value"] * 0.01:  # Only if > 1% difference
                action = "buy" if diff > 0 else "sell"
                shares = int(abs(diff) / current_status.get("positions", [{}])[0].get("current_price", 100))
                
                rebalancing_actions.append({
                    "symbol": symbol,
                    "action": action,
                    "shares": shares,
                    "value": abs(diff),
                    "reason": f"Rebalance to {target_pct:.0%}"
                })
                
        return rebalancing_actions


class ResearchAgent(Agent):
    """Conducts research and generates trade ideas."""
    
    def __init__(self, tool_registry: ToolRegistry):
        super().__init__(
            id="researcher",
            name="David",
            role="Research Analyst",
            capabilities=[
                AgentCapability.RESEARCH,
                AgentCapability.ANALYZE_CHART,
                AgentCapability.OPTIMIZE_STRATEGY
            ],
            tools=[]
        )
        self.tool_registry = tool_registry
        self.watchlist: List[str] = []
        
    async def scan_for_opportunities(self, symbols: List[str], 
                                    bars_cache: Dict[str, pd.DataFrame]) -> List[Dict]:
        """Scan watchlist for trading opportunities."""
        opportunities = []
        
        for symbol in symbols:
            if symbol not in bars_cache:
                continue
                
            bars = bars_cache[symbol]
            if len(bars) < 50:
                continue
                
            # Calculate various scores
            close = bars['close'].values
            current = close[-1]
            
            # Trend score
            sma_20 = bars['close'].rolling(20).mean().iloc[-1]
            sma_50 = bars['close'].rolling(50).mean().iloc[-1] if len(bars) >= 50 else sma_20
            
            if current > sma_20 > sma_50:
                trend_score = 1
            elif current < sma_20 < sma_50:
                trend_score = -1
            else:
                trend_score = 0
                
            # Momentum score (RSI)
            rsi = self._calculate_rsi(bars)
            
            # Volume score
            volume_ratio = bars['volume'].iloc[-1] / bars['volume'].rolling(20).mean().iloc[-1]
            
            # Combine scores
            opportunity_score = (trend_score * 0.4) + (rsi * 0.3) + ((volume_ratio - 1) * 0.3)
            
            if abs(opportunity_score) > 0.3:
                opportunities.append({
                    "symbol": symbol,
                    "score": opportunity_score,
                    "trend_score": trend_score,
                    "rsi": rsi,
                    "volume_ratio": volume_ratio,
                    "direction": "long" if opportunity_score > 0 else "short",
                    "recommendation": "strong_buy" if opportunity_score > 0.6 else "buy" if opportunity_score > 0.3 else "neutral"
                })
                
        # Sort by score
        opportunities.sort(key=lambda x: abs(x["score"]), reverse=True)
        return opportunities
    
    def _calculate_rsi(self, bars: pd.DataFrame, period: int = 14) -> float:
        """Calculate RSI."""
        if len(bars) < period + 1:
            return 0.5
            
        delta = bars['close'].diff()
        gain = delta.where(delta > 0, 0).rolling(period).mean().iloc[-1]
        loss = (-delta.where(delta < 0, 0)).rolling(period).mean().iloc[-1]
        
        if loss == 0:
            return 1.0
            
        rs = gain / loss
        return (100 - (100 / (1 + rs))) / 100  # Normalize to 0-1


# ============================================================================
# Multi-Agent Coordinator
# ============================================================================

class AgentCoordinator:
    """Coordinates communication between agents."""
    
    def __init__(self):
        self.agents: Dict[str, Agent] = {}
        self.message_queue: deque = deque(maxlen=1000)
        self.tool_registry: Optional[ToolRegistry] = None
        
    def register_agent(self, agent: Agent):
        self.agents[agent.id] = agent
        logger.info(f"Registered agent: {agent.name} ({agent.id})")
        
    def send_message(self, sender_id: str, receiver_id: str, content: Dict, priority: str = "normal"):
        """Send a message between agents."""
        message = Message(
            id=str(uuid.uuid4())[:8],
            sender=sender_id,
            receiver=receiver_id,
            content=content,
            timestamp=time.time(),
            priority=priority
        )
        self.message_queue.append(message)
        
        # Deliver message
        if receiver_id != "all" and receiver_id in self.agents:
            self.agents[receiver_id].memory.append({
                "type": "message",
                "message": content
            })
            
        return message
        
    def broadcast(self, sender_id: str, content: Dict, priority: str = "normal"):
        """Broadcast message to all agents."""
        return self.send_message(sender_id, "all", content, priority)
        
    def get_agent(self, agent_id: str) -> Optional[Agent]:
        return self.agents.get(agent_id)
        
    def list_agents(self) -> List[Dict]:
        return [
            {
                "id": agent.id,
                "name": agent.name,
                "role": agent.role,
                "capabilities": [c.value for c in agent.capabilities],
                "memory_size": len(agent.memory)
            }
            for agent in self.agents.values()
        ]


# ============================================================================
# Trading Company - Main System
# ============================================================================

class TradingCompany:
    """
    Complete autonomous trading company.
    Operates as a multi-agent system capable of running a full trading business.
    """
    
    def __init__(self, name: str = "AI Trading Co."):
        self.name = name
        self.coordinator = AgentCoordinator()
        self.tool_registry = ToolRegistry()
        
        # Initialize all agents
        self._initialize_agents()
        
        # Trading state
        self.bars_cache: Dict[str, pd.DataFrame] = {}
        self.watchlist: List[str] = ["AAPL", "GOOGL", "MSFT", "AMZN", "NVDA", "TSLA"]
        self.trade_history: List[TradeDecision] = []
        self.initial_capital = 100000
        self.current_capital = 100000
        
        # Performance tracking
        self.performance_metrics = {
            "total_trades": 0,
            "winning_trades": 0,
            "losing_trades": 0,
            "total_pnl": 0,
            "max_drawdown": 0,
            "sharpe_ratio": 0
        }
        
        logger.info(f"Trading Company '{name}' initialized with {len(self.coordinator.list_agents())} agents")
        
    def _initialize_agents(self):
        """Initialize all agents in the system."""
        # Market Analyst
        market_analyst = MarketAnalystAgent(self.tool_registry)
        self.coordinator.register_agent(market_analyst)
        
        # Pattern Recognition
        pattern_agent = PatternRecognitionAgent(self.tool_registry)
        self.coordinator.register_agent(pattern_agent)
        
        # Risk Manager
        risk_agent = RiskManagerAgent(self.tool_registry)
        self.coordinator.register_agent(risk_agent)
        
        # Signal Generator
        signal_gen = SignalGeneratorAgent(
            self.tool_registry, market_analyst, pattern_agent, risk_agent
        )
        self.coordinator.register_agent(signal_gen)
        
        # News Sentiment
        news_agent = NewsSentimentAgent(self.tool_registry)
        self.coordinator.register_agent(news_agent)
        
        # Portfolio Manager
        portfolio_agent = PortfolioManagerAgent(self.tool_registry)
        self.coordinator.register_agent(portfolio_agent)
        
        # Research Agent
        research_agent = ResearchAgent(self.tool_registry)
        self.coordinator.register_agent(research_agent)
        
        # Store references
        self.market_analyst = market_analyst
        self.pattern_agent = pattern_agent
        self.risk_agent = risk_agent
        self.signal_generator = signal_gen
        self.news_agent = news_agent
        self.portfolio_manager = portfolio_agent
        self.research_agent = research_agent
        
    async def analyze_symbol(self, symbol: str, bars: pd.DataFrame) -> Dict:
        """Comprehensive analysis of a symbol."""
        # Store bars in cache
        self.bars_cache[symbol] = bars
        
        # Get analysis from all agents
        market_analysis = await self.market_analyst.analyze(symbol, bars)
        patterns = await self.pattern_agent.detect_patterns(symbol, bars)
        
        # Generate signal
        signal = await self.signal_generator.generate_signal(symbol, bars, self.current_capital)
        
        # Compile results
        result = {
            "symbol": symbol,
            "timestamp": time.time(),
            "market_analysis": market_analysis,
            "patterns_detected": patterns,
            "signal": asdict(signal) if signal else None,
            "agents_involved": [a.id for a in self.coordinator.agents.values()]
        }
        
        # Broadcast to all agents
        self.coordinator.broadcast("system", {
            "type": "analysis_complete",
            "symbol": symbol,
            "result": result
        })
        
        return result
    
    async def scan_market(self) -> List[Dict]:
        """Scan entire watchlist for opportunities."""
        opportunities = await self.research_agent.scan_for_opportunities(
            self.watchlist, self.bars_cache
        )
        
        # Notify portfolio manager
        self.coordinator.send_message("researcher", "portfolio_manager", {
            "type": "opportunities_found",
            "opportunities": opportunities
        })
        
        return opportunities
    
    async def execute_trade(self, trade: TradeDecision) -> Dict:
        """Execute a trade (simulated)."""
        if trade.position_size <= 0:
            return {"success": False, "reason": "Invalid position size"}
            
        # Update positions
        self.risk_agent.current_positions[trade.symbol] = {
            "direction": trade.direction,
            "shares": trade.position_size,
            "entry_price": trade.entry_price,
            "stop_loss": trade.stop_loss,
            "take_profit": trade.take_profit,
            "entry_time": trade.timestamp,
            "risk_percent": trade.risk_score
        }
        
        # Update capital
        cost = trade.position_size * trade.entry_price
        if trade.direction == "long":
            self.current_capital -= cost
        else:
            self.current_capital += cost  # For short, we add proceeds
            
        # Record trade
        self.trade_history.append(trade)
        self.performance_metrics["total_trades"] += 1
        
        # Notify all agents
        self.coordinator.broadcast("execution_agent", {
            "type": "trade_executed",
            "trade": asdict(trade)
        })
        
        logger.info(f"Executed trade: {trade.direction} {trade.position_size} {trade.symbol} @ {trade.entry_price}")
        
        return {
            "success": True,
            "trade_id": trade.id,
            "execution_details": asdict(trade)
        }
    
    async def close_trade(self, symbol: str, reason: str = "signal") -> Dict:
        """Close an existing position."""
        if symbol not in self.risk_agent.current_positions:
            return {"success": False, "reason": "No position found"}
            
        pos = self.risk_agent.current_positions[symbol]
        bars = self.bars_cache.get(symbol)
        
        if not bars:
            return {"success": False, "reason": "No data available"}
            
        exit_price = bars['close'].iloc[-1]
        
        # Calculate P&L
        if pos["direction"] == "long":
            pnl = (exit_price - pos["entry_price"]) * pos["shares"]
        else:
            pnl = (pos["entry_price"] - exit_price) * pos["shares"]
            
        pnl_percent = pnl / (pos["entry_price"] * pos["shares"])
        
        # Update capital
        if pos["direction"] == "long":
            self.current_capital += pos["shares"] * exit_price
        else:
            self.current_capital -= pos["shares"] * exit_price
            
        # Update performance
        if pnl > 0:
            self.performance_metrics["winning_trades"] += 1
        else:
            self.performance_metrics["losing_trades"] += 1
            
        self.performance_metrics["total_pnl"] += pnl
        
        # Remove position
        del self.risk_agent.current_positions[symbol]
        
        result = {
            "success": True,
            "symbol": symbol,
            "entry_price": pos["entry_price"],
            "exit_price": exit_price,
            "pnl": pnl,
            "pnl_percent": pnl_percent,
            "reason": reason
        }
        
        # Notify agents
        self.coordinator.broadcast("execution_agent", {
            "type": "trade_closed",
            "result": result
        })
        
        logger.info(f"Closed trade {symbol}: P&L = {pnl:.2f} ({pnl_percent:.2%})")
        
        return result
    
    async def check_positions(self) -> List[Dict]:
        """Check all positions for stop loss / take profit hits."""
        closed = []
        
        for symbol, pos in list(self.risk_agent.current_positions.items()):
            bars = self.bars_cache.get(symbol)
            if not bars:
                continue
                
            current_price = bars['close'].iloc[-1]
            high = bars['high'].iloc[-1]
            low = bars['low'].iloc[-1]
            
            if pos["direction"] == "long":
                # Check stop loss
                if low <= pos["stop_loss"]:
                    result = await self.close_trade(symbol, "stop_loss")
                    closed.append(result)
                # Check take profit
                elif high >= pos["take_profit"]:
                    result = await self.close_trade(symbol, "take_profit")
                    closed.append(result)
            else:
                # Check stop loss (for shorts)
                if high >= pos["stop_loss"]:
                    result = await self.close_trade(symbol, "stop_loss")
                    closed.append(result)
                # Check take profit (for shorts)
                elif low <= pos["take_profit"]:
                    result = await self.close_trade(symbol, "take_profit")
                    closed.append(result)
                    
        return closed
    
    async def get_performance_report(self) -> Dict:
        """Generate comprehensive performance report."""
        total_trades = self.performance_metrics["total_trades"]
        winning = self.performance_metrics["winning_trades"]
        
        win_rate = winning / total_trades if total_trades > 0 else 0
        avg_win = self.performance_metrics["total_pnl"] / total_trades if total_trades > 0 else 0
        
        total_return = (self.current_capital - self.initial_capital) / self.initial_capital
        
        return {
            "company_name": self.name,
            "timestamp": time.time(),
            "capital": {
                "initial": self.initial_capital,
                "current": self.current_capital,
                "total_return": total_return,
                "return_percent": total_return * 100
            },
            "performance": {
                "total_trades": total_trades,
                "winning_trades": winning,
                "losing_trades": self.performance_metrics["losing_trades"],
                "win_rate": win_rate,
                "average_win": avg_win,
                "total_pnl": self.performance_metrics["total_pnl"]
            },
            "positions": {
                "open": len(self.risk_agent.current_positions),
                "details": [
                    {
                        "symbol": symbol,
                        **pos,
                        "current_pnl": (bars['close'].iloc[-1] - pos["entry_price"]) * pos["shares"]
                        if symbol in self.bars_cache else 0
                    }
                    for symbol, pos in self.risk_agent.current_positions.items()
                    for bars in [self.bars_cache.get(symbol)]
                    if bars is not None
                ]
            },
            "agents": self.coordinator.list_agents()
        }
    
    async def run_daily_operations(self) -> Dict:
        """Run daily trading operations - the main loop."""
        results = {
            "timestamp": time.time(),
            "operations": []
        }
        
        # 1. Check existing positions
        closed_positions = await self.check_positions()
        results["operations"].append({
            "type": "position_check",
            "closed": len(closed_positions),
            "details": closed_positions
        })
        
        # 2. Scan for new opportunities
        opportunities = await self.scan_market()
        results["operations"].append({
            "type": "market_scan",
            "opportunities_found": len(opportunities),
            "top_opportunities": opportunities[:5]
        })
        
        # 3. Generate signals for top opportunities
        for opp in opportunities[:3]:
            symbol = opp["symbol"]
            if symbol in self.bars_cache and symbol not in self.risk_agent.current_positions:
                analysis = await self.analyze_symbol(symbol, self.bars_cache[symbol])
                if analysis["signal"]:
                    trade_result = await self.execute_trade(analysis["signal"])
                    results["operations"].append({
                        "type": "trade_executed",
                        "symbol": symbol,
                        "result": trade_result
                    })
                    
        # 4. Get performance report
        results["performance"] = await self.get_performance_report()
        
        return results
