"""
AI Trading Desktop - Python Sidecar
Handles real-time market data, pattern detection, sentiment analysis, AI indicators, and trading strategies.
"""

import asyncio
import json
import logging
import os
import random
import time
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Set
from dataclasses import dataclass, asdict
from pathlib import Path

import pandas as pd
import numpy as np
from dotenv import load_dotenv
from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import uvicorn

# Import strategy engine
from strategy_engine import (
    StrategyManager, BacktestEngine, AILearningInsight,
    IndicatorCalculator, StrategySignal
)

# Import adaptive AI system
from ai_adapter import (
    AdaptiveTradingSystem, AdaptiveStrategyAdvisor, PatternLearner,
    GeneticOptimizer, QLearningAgent, StrategyAdvice
)

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# ============================================================================
# Data Models
# ============================================================================

@dataclass
class Bar:
    time: int  # Unix timestamp
    open: float
    high: float
    low: float
    close: float
    volume: float

@dataclass
class Pattern:
    id: str
    type: str
    symbol: str
    points: List[Dict]
    breakout_price: Optional[float] = None
    breakout_time: Optional[int] = None
    confidence: float = 0.0
    status: str = 'forming'

@dataclass
class FibonacciLevels:
    symbol: str
    trend: str
    start: Dict
    end: Dict
    levels: List[Dict]

@dataclass
class IndicatorData:
    id: str
    name: str
    symbol: str
    type: str
    data: List[Dict]
    color: str

@dataclass
class NewsArticle:
    id: str
    title: str
    source: str
    url: str
    published_at: str
    sentiment: Dict

@dataclass
class SentimentData:
    symbol: str
    score: float
    trend: str
    headlines: List[Dict]
    last_updated: int

# ============================================================================
# Pattern Detection Engine
# ============================================================================

class PatternDetector:
    """AI-powered chart pattern detection using zigzag and classical patterns."""
    
    def __init__(self):
        self.zigzag_tolerance = 0.05  # 5% tolerance for swing detection
        
    def find_swing_points(self, bars: pd.DataFrame, window: int = 5) -> List[Dict]:
        """Find swing highs and lows using a rolling window approach."""
        swings = []
        
        if len(bars) < window * 2:
            return swings
        
        for i in range(window, len(bars) - window):
            left_highs = bars['high'].iloc[i-window:i].values
            right_highs = bars['high'].iloc[i+1:i+window+1].values
            current_high = bars['high'].iloc[i]
            
            if all(current_high > h for h in left_highs) and all(current_high > h for h in right_highs):
                swings.append({
                    'time': int(bars['time'].iloc[i]),
                    'price': float(current_high),
                    'type': 'swing_high'
                })
            
            left_lows = bars['low'].iloc[i-window:i].values
            right_lows = bars['low'].iloc[i+1:i+window+1].values
            current_low = bars['low'].iloc[i]
            
            if all(current_low < l for l in left_lows) and all(current_low < l for l in right_lows):
                swings.append({
                    'time': int(bars['time'].iloc[i]),
                    'price': float(current_low),
                    'type': 'swing_low'
                })
        
        return swings
    
    def detect_head_and_shoulders(self, swings: List[Dict]) -> Optional[Pattern]:
        """Detect Head & Shoulders pattern."""
        if len(swings) < 5:
            return None
        
        highs = [s for s in swings if s['type'] == 'swing_high']
        if len(highs) < 3:
            return None
        
        # Look for H&S: left_shoulder, head, right_shoulder with head being highest
        for i in range(len(highs) - 2):
            left_shoulder = highs[i]
            head = highs[i + 1]
            right_shoulder = highs[i + 2]
            
            if (head['price'] > left_shoulder['price'] and 
                head['price'] > right_shoulder['price'] and
                abs(left_shoulder['price'] - right_shoulder['price']) / left_shoulder['price'] < 0.1):
                
                # Check for neckline (connecting the swing lows)
                return Pattern(
                    id=f"hs_{int(time.time())}_{random.randint(1000, 9999)}",
                    type="head_and_shoulders",
                    symbol="",  # Will be set by caller
                    points=[left_shoulder, head, right_shoulder],
                    confidence=0.75,
                    status='forming'
                )
        
        return None
    
    def detect_double_top(self, swings: List[Dict]) -> Optional[Pattern]:
        """Detect Double Top pattern."""
        highs = [s for s in swings if s['type'] == 'swing_high']
        if len(highs) < 2:
            return None
        
        for i in range(len(highs) - 1):
            first = highs[i]
            second = highs[i + 1]
            
            price_diff = abs(first['price'] - second['price']) / first['price']
            if price_diff < 0.02:  # Within 2% tolerance
                time_diff = second['time'] - first['time']
                if time_diff > 3600:  # At least 1 hour apart
                    return Pattern(
                        id=f"dt_{int(time.time())}_{random.randint(1000, 9999)}",
                        type="double_top",
                        symbol="",
                        points=[first, second],
                        confidence=0.70,
                        status='forming'
                    )
        
        return None
    
    def detect_double_bottom(self, swings: List[Dict]) -> Optional[Pattern]:
        """Detect Double Bottom pattern."""
        lows = [s for s in swings if s['type'] == 'swing_low']
        if len(lows) < 2:
            return None
        
        for i in range(len(lows) - 1):
            first = lows[i]
            second = lows[i + 1]
            
            price_diff = abs(first['price'] - second['price']) / first['price']
            if price_diff < 0.02:
                time_diff = second['time'] - first['time']
                if time_diff > 3600:
                    return Pattern(
                        id=f"db_{int(time.time())}_{random.randint(1000, 9999)}",
                        type="double_bottom",
                        symbol="",
                        points=[first, second],
                        confidence=0.70,
                        status='forming'
                    )
        
        return None
    
    def detect_triangle(self, bars: pd.DataFrame, direction: str) -> Optional[Pattern]:
        """Detect ascending, descending, or symmetric triangle."""
        if len(bars) < 50:
            return None
        
        recent = bars.tail(30)
        
        # Calculate trendlines
        highs = recent['high'].values
        lows = recent['low'].values
        
        # Simple linear regression for trendlines
        x = np.arange(len(highs))
        
        high_slope = np.polyfit(x, highs, 1)[0]
        low_slope = np.polyfit(x, lows, 1)[0]
        
        if direction == 'ascending':
            if low_slope > 0 and abs(high_slope) < abs(low_slope) * 0.3:
                return Pattern(
                    id=f"at_{int(time.time())}_{random.randint(1000, 9999)}",
                    type="ascending_triangle",
                    symbol="",
                    points=[
                        {'time': int(recent['time'].iloc[0]), 'price': float(recent['low'].iloc[0]), 'type': 'swing_low'},
                        {'time': int(recent['time'].iloc[-1]), 'price': float(recent['low'].iloc[-1]), 'type': 'swing_low'},
                        {'time': int(recent['time'].iloc[len(recent)//2]), 'price': float(recent['high'].iloc[len(recent)//2]), 'type': 'swing_high'},
                    ],
                    confidence=0.65,
                    status='forming'
                )
        elif direction == 'descending':
            if high_slope < 0 and abs(low_slope) < abs(high_slope) * 0.3:
                return Pattern(
                    id=f"dt_{int(time.time())}_{random.randint(1000, 9999)}",
                    type="descending_triangle",
                    symbol="",
                    points=[
                        {'time': int(recent['time'].iloc[0]), 'price': float(recent['high'].iloc[0]), 'type': 'swing_high'},
                        {'time': int(recent['time'].iloc[-1]), 'price': float(recent['high'].iloc[-1]), 'type': 'swing_high'},
                        {'time': int(recent['time'].iloc[len(recent)//2]), 'price': float(recent['low'].iloc[len(recent)//2]), 'type': 'swing_low'},
                    ],
                    confidence=0.65,
                    status='forming'
                )
        
        return None
    
    def detect_all_patterns(self, bars: pd.DataFrame, symbol: str) -> List[Pattern]:
        """Run all pattern detection algorithms."""
        patterns = []
        swings = self.find_swing_points(bars)
        
        # Run pattern detectors
        for detector in [
            self.detect_head_and_shoulders,
            self.detect_double_top,
            self.detect_double_bottom,
            lambda s: self.detect_triangle(bars, 'ascending'),
            lambda s: self.detect_triangle(bars, 'descending'),
        ]:
            try:
                pattern = detector(swings)
                if pattern:
                    pattern.symbol = symbol
                    patterns.append(pattern)
            except Exception as e:
                logger.debug(f"Pattern detection error: {e}")
        
        return patterns

# ============================================================================
# Fibonacci Calculator
# ============================================================================

class FibonacciCalculator:
    """Calculate Fibonacci retracement and extension levels."""
    
    def calculate_retracements(self, start: float, end: float, trend: str) -> List[Dict]:
        """Calculate Fibonacci retracement levels."""
        diff = end - start
        direction = 1 if trend == 'up' else -1
        
        levels = [
            {'level': 0, 'price': start},
            {'level': 0.236, 'price': start + diff * 0.236 * direction},
            {'level': 0.382, 'price': start + diff * 0.382 * direction},
            {'level': 0.5, 'price': start + diff * 0.5 * direction},
            {'level': 0.618, 'price': start + diff * 0.618 * direction},
            {'level': 0.786, 'price': start + diff * 0.786 * direction},
            {'level': 1.0, 'price': end},
            {'level': 1.272, 'price': start + diff * 1.272 * direction},
            {'level': 1.618, 'price': start + diff * 1.618 * direction},
        ]
        
        return levels
    
    def find_swing_for_fib(self, bars: pd.DataFrame) -> Optional[FibonacciLevels]:
        """Find the most recent major swing for Fibonacci calculation."""
        if len(bars) < 20:
            return None
        
        recent = bars.tail(20)
        
        high_idx = recent['high'].idxmax()
        low_idx = recent['low'].idxmin()
        
        if high_idx > low_idx:
            # Uptrend
            start_time = int(recent.loc[low_idx, 'time'])
            end_time = int(recent.loc[high_idx, 'time'])
            start_price = float(recent.loc[low_idx, 'low'])
            end_price = float(recent.loc[high_idx, 'high'])
            trend = 'up'
        else:
            # Downtrend
            start_time = int(recent.loc[high_idx, 'time'])
            end_time = int(recent.loc[low_idx, 'time'])
            start_price = float(recent.loc[high_idx, 'high'])
            end_price = float(recent.loc[low_idx, 'low'])
            trend = 'down'
        
        return FibonacciLevels(
            symbol=bars['symbol'].iloc[0] if 'symbol' in bars.columns else '',
            trend=trend,
            start={'time': start_time, 'price': start_price},
            end={'time': end_time, 'price': end_price},
            levels=self.calculate_retracements(start_price, end_price, trend)
        )

# ============================================================================
# AI Indicators Engine
# ============================================================================

class AIIndicatorEngine:
    """Generate AI-powered custom indicators."""
    
    def __init__(self):
        self.sentiment_cache: Dict[str, List[float]] = {}
        
    def calculate_sentiment_ma(self, sentiment_scores: List[float], period: int = 14) -> List[Dict]:
        """Calculate moving average of sentiment scores."""
        if len(sentiment_scores) < period:
            return []
        
        result = []
        for i in range(period - 1, len(sentiment_scores)):
            window = sentiment_scores[i - period + 1:i + 1]
            ma = sum(window) / period
            result.append({
                'time': int(time.time()) - (len(sentiment_scores) - i) * 60,
                'value': float(ma)
            })
        
        return result
    
    def calculate_support_resistance(self, bars: pd.DataFrame, lookback: int = 50) -> Dict:
        """Calculate dynamic support and resistance levels using clustering."""
        if len(bars) < lookback:
            return {'support': [], 'resistance': []}
        
        recent = bars.tail(lookback)
        prices = np.concatenate([recent['high'].values, recent['low'].values])
        
        # Simple approach: use recent highs/lows
        resistance = float(recent['high'].max())
        support = float(recent['low'].min())
        
        return {
            'support': [{'time': int(recent['time'].iloc[-1]), 'value': support}],
            'resistance': [{'time': int(recent['time'].iloc[-1]), 'value': resistance}]
        }
    
    def calculate_predictive_rsi_divergence(self, bars: pd.DataFrame, period: int = 14) -> List[Dict]:
        """Calculate RSI with divergence detection."""
        if len(bars) < period * 2:
            return []
        
        deltas = bars['close'].diff()
        gain = deltas.where(deltas > 0, 0).rolling(window=period).mean()
        loss = (-deltas.where(deltas < 0, 0)).rolling(window=period).mean()
        
        rs = gain / loss
        rsi = 100 - (100 / (1 + rs))
        
        result = []
        for i in range(period, len(rsi)):
            if pd.notna(rsi.iloc[i]):
                result.append({
                    'time': int(bars['time'].iloc[i]),
                    'value': float(rsi.iloc[i])
                })
        
        return result

# ============================================================================
# Sentiment Analyzer (Simulated FinBERT)
# ============================================================================

class SentimentAnalyzer:
    """Analyze financial news sentiment. Simulates FinBERT for demo purposes."""
    
    def __init__(self):
        self.model_loaded = False
        self._load_model()
        
    def _load_model(self):
        """Load sentiment model. Using a simple lexicon-based approach for demo."""
        logger.info("Loading sentiment analyzer...")
        # In production, load actual FinBERT model here
        # from transformers import pipeline
        # self.sentiment_pipeline = pipeline("sentiment-analysis", model="ProsusAI/finbert")
        self.model_loaded = True
        logger.info("Sentiment analyzer ready")
    
    def analyze_headline(self, headline: str) -> Dict:
        """Analyze a single headline for sentiment."""
        # Simple keyword-based sentiment for demo
        positive_words = ['surge', 'gain', 'rise', 'growth', 'profit', 'beat', 'bullish', 'upgrade', 'positive', 'soar', 'rally', 'optimism']
        negative_words = ['fall', 'drop', 'loss', 'miss', 'bearish', 'downgrade', 'negative', 'plunge', 'concern', 'fear', 'crash', 'decline']
        
        headline_lower = headline.lower()
        
        positive_count = sum(1 for word in positive_words if word in headline_lower)
        negative_count = sum(1 for word in negative_words if word in headline_lower)
        
        total = positive_count + negative_count
        
        if total == 0:
            return {'positive': 0.33, 'negative': 0.33, 'neutral': 0.34, 'score': 0.0}
        
        pos_ratio = positive_count / total
        neg_ratio = negative_count / total
        
        # Add some randomness to simulate ML model output
        noise = random.uniform(-0.1, 0.1)
        score = pos_ratio - neg_ratio + noise
        
        return {
            'positive': round(pos_ratio * (1 + random.uniform(0, 0.2)), 3),
            'negative': round(neg_ratio * (1 + random.uniform(0, 0.2)), 3),
            'neutral': round(max(0, 1 - pos_ratio - neg_ratio), 3),
            'score': round(score, 3)
        }
    
    def analyze_batch(self, headlines: List[str]) -> List[Dict]:
        """Analyze multiple headlines."""
        return [self.analyze_headline(h) for h in headlines]

# ============================================================================
# News Fetcher
# ============================================================================

class NewsFetcher:
    """Fetch financial news from various sources."""
    
    def __init__(self, sentiment_analyzer: SentimentAnalyzer):
        self.sentiment_analyzer = sentiment_analyzer
        self.news_api_key = os.getenv('NEWS_API_KEY')
        
        # Sample financial headlines for demo
        self.sample_headlines = [
            ("Apple reports record quarterly revenue, beating analyst expectations", "Bloomberg"),
            ("Tech stocks rally on Fed rate cut speculation", "Reuters"),
            ("NVIDIA announces new AI chip with breakthrough performance", "CNBC"),
            ("Market volatility increases amid geopolitical tensions", "Financial Times"),
            ("Bitcoin surges past key resistance level", "CoinDesk"),
            ("Microsoft cloud revenue exceeds forecasts", "Wall Street Journal"),
            ("Tesla deliveries miss Q4 estimates", "Bloomberg"),
            ("Amazon expands AI services for enterprise customers", "TechCrunch"),
            ("Oil prices stabilize after OPEC meeting", "Reuters"),
            ("Euro zone inflation data supports rate pause", "Financial Times"),
        ]
    
    async def fetch_headlines(self, symbol: str) -> List[NewsArticle]:
        """Fetch headlines for a symbol."""
        headlines = []
        
        # If NewsAPI key is available, fetch real news
        if self.news_api_key and self.news_api_key != 'your_news_api_key_here':
            await self._fetch_from_newsapi(symbol, headlines)
        else:
            # Use sample headlines for demo
            for title, source in self.sample_headlines:
                sentiment = self.sentiment_analyzer.analyze_headline(title)
                headlines.append(NewsArticle(
                    id=f"{int(time.time())}_{random.randint(1000, 9999)}",
                    title=title,
                    source=source,
                    url=f"https://example.com/news/{random.randint(1000, 9999)}",
                    published_at=datetime.now().isoformat(),
                    sentiment=sentiment
                ))
        
        return headlines
    
    async def _fetch_from_newsapi(self, symbol: str, headlines: List[NewsArticle]):
        """Fetch news from NewsAPI."""
        import httpx
        
        try:
            async with httpx.AsyncClient() as client:
                response = await client.get(
                    "https://newsapi.org/v2/everything",
                    params={
                        'q': symbol,
                        'apiKey': self.news_api_key,
                        'language': 'en',
                        'sortBy': 'publishedAt',
                        'pageSize': 10
                    },
                    timeout=10.0
                )
                
                if response.status_code == 200:
                    data = response.json()
                    for article in data.get('articles', []):
                        sentiment = self.sentiment_analyzer.analyze_headline(article['title'])
                        headlines.append(NewsArticle(
                            id=f"{article.get('publishedAt', int(time.time()))}_{random.randint(1000, 9999)}",
                            title=article['title'],
                            source=article['source', {}].get('name', 'Unknown'),
                            url=article.get('url', ''),
                            published_at=article.get('publishedAt', datetime.now().isoformat()),
                            sentiment=sentiment
                        ))
        except Exception as e:
            logger.warning(f"NewsAPI fetch failed: {e}")

# ============================================================================
# Market Data Provider
# ============================================================================

class MarketDataProvider:
    """Provide market data with fallback support."""
    
    def __init__(self):
        self.polygon_api_key = os.getenv('POLYGON_API_KEY')
        self.alpha_vantage_key = os.getenv('ALPHA_VANTAGE_API_KEY')
        
        # Store for real-time bar aggregation
        self.current_bars: Dict[str, Bar] = {}
        self.bar_history: Dict[str, List[Bar]] = {}
        
    async def get_historical_bars(self, symbol: str, interval: str = '1', limit: int = 200) -> List[Bar]:
        """Get historical OHLCV bars."""
        # Try Polygon.io first
        if self.polygon_api_key and self.polygon_api_key != 'your_polygon_api_key_here':
            bars = await self._fetch_from_polygon(symbol, interval, limit)
            if bars:
                return bars
        
        # Fallback to yfinance
        return await self._fetch_from_yfinance(symbol, interval, limit)
    
    async def _fetch_from_polygon(self, symbol: str, interval: str, limit: int) -> List[Bar]:
        """Fetch from Polygon.io."""
        import httpx
        
        multiplier = 1
        timespan = interval if interval in ['minute', 'hour', 'day', 'week', 'month'] else 'minute'
        
        try:
            async with httpx.AsyncClient() as client:
                url = f"https://api.polygon.io/v2/aggs/ticker/{symbol}/range/{multiplier}/{timespan}/{limit}"
                response = await client.get(
                    url,
                    params={'adjusted': 'true', 'sort': 'asc', 'apiKey': self.polygon_api_key},
                    timeout=10.0
                )
                
                if response.status_code == 200:
                    data = response.json()
                    bars = []
                    for result in data.get('results', []):
                        bars.append(Bar(
                            time=result['t'] // 1000,
                            open=float(result['o']),
                            high=float(result['h']),
                            low=float(result['l']),
                            close=float(result['c']),
                            volume=float(result['v'])
                        ))
                    return bars
        except Exception as e:
            logger.warning(f"Polygon fetch failed: {e}")
        
        return []
    
    async def _fetch_from_yfinance(self, symbol: str, interval: str, limit: int) -> List[Bar]:
        """Fetch from yfinance as fallback."""
        try:
            import yfinance as yf
            
            ticker = yf.Ticker(symbol)
            
            # Map interval to yfinance period
            interval_map = {
                '1': ('1m', '7d'),
                '5': ('5m', '7d'),
                '15': ('15m', '60d'),
                '30': ('30m', '60d'),
                '60': ('60m', '60d'),
                'D': ('1d', '1y'),
                'W': ('1wk', '2y'),
            }
            
            yf_interval, period = interval_map.get(interval, ('1m', '7d'))
            
            hist = ticker.history(period=period, interval=yf_interval, actions=False)
            
            if hist.empty:
                # Generate sample data
                return self._generate_sample_bars(symbol, limit)
            
            bars = []
            for timestamp, row in hist.iterrows():
                bars.append(Bar(
                    time=int(timestamp.timestamp()),
                    open=float(row['Open']),
                    high=float(row['High']),
                    low=float(row['Low']),
                    close=float(row['Close']),
                    volume=float(row['Volume'])
                ))
            
            return bars[-limit:]
        except Exception as e:
            logger.warning(f"yfinance fetch failed: {e}")
            return self._generate_sample_bars(symbol, limit)
    
    def _generate_sample_bars(self, symbol: str, count: int) -> List[Bar]:
        """Generate sample bars for demo purposes."""
        bars = []
        base_price = 150.0 if symbol == 'AAPL' else 100.0
        
        # Use symbol-specific base prices
        base_prices = {
            'AAPL': 178.0, 'GOOGL': 141.0, 'MSFT': 378.0, 'AMZN': 178.0,
            'NVDA': 875.0, 'TSLA': 248.0, 'BTC-USD': 67450.0, 'ETH-USD': 3450.0
        }
        base_price = base_prices.get(symbol, base_price)
        
        current_price = base_price
        now = int(time.time())
        
        for i in range(count):
            timestamp = now - (count - i) * 60  # 1-minute bars
            
            # Random walk with slight trend
            change = random.gauss(0, current_price * 0.002)
            open_price = current_price
            close_price = current_price + change
            
            high_price = max(open_price, close_price) + abs(random.gauss(0, current_price * 0.001))
            low_price = min(open_price, close_price) - abs(random.gauss(0, current_price * 0.001))
            
            volume = random.randint(10000, 100000)
            
            bars.append(Bar(
                time=timestamp,
                open=round(open_price, 2),
                high=round(high_price, 2),
                low=round(low_price, 2),
                close=round(close_price, 2),
                volume=volume
            ))
            
            current_price = close_price
        
        return bars
    
    def update_bar(self, symbol: str, price: float, volume: float) -> Optional[Bar]:
        """Update current bar with new trade."""
        now = int(time.time())
        minute_start = now - (now % 60)
        
        if symbol not in self.current_bars or self.current_bars[symbol].time != minute_start:
            # New bar
            self.current_bars[symbol] = Bar(
                time=minute_start,
                open=price,
                high=price,
                low=price,
                close=price,
                volume=volume
            )
        else:
            # Update existing bar
            bar = self.current_bars[symbol]
            bar.high = max(bar.high, price)
            bar.low = min(bar.low, price)
            bar.close = price
            bar.volume += volume
        
        return self.current_bars[symbol]

# ============================================================================
# WebSocket Server
# ============================================================================

class ConnectionManager:
    """Manage WebSocket connections."""
    
    def __init__(self):
        self.active_connections: Set[WebSocket] = set()
        self.subscriptions: Dict[WebSocket, Dict] = {}
    
    async def connect(self, websocket: WebSocket):
        """Accept new WebSocket connection."""
        await websocket.accept()
        self.active_connections.add(websocket)
        self.subscriptions[websocket] = {'symbols': [], 'types': []}
        logger.info(f"Client connected. Total: {len(self.active_connections)}")
    
    def disconnect(self, websocket: WebSocket):
        """Remove WebSocket connection."""
        self.active_connections.discard(websocket)
        self.subscriptions.pop(websocket, None)
        logger.info(f"Client disconnected. Total: {len(self.active_connections)}")
    
    def subscribe(self, websocket: WebSocket, symbols: List[str], types: List[str]):
        """Subscribe to symbols and data types."""
        if websocket in self.subscriptions:
            self.subscriptions[websocket]['symbols'] = list(set(
                self.subscriptions[websocket]['symbols'] + symbols
            ))
            self.subscriptions[websocket]['types'] = list(set(
                self.subscriptions[websocket]['types'] + types
            ))
    
    def unsubscribe(self, websocket: WebSocket, symbols: List[str], types: List[str]):
        """Unsubscribe from symbols and data types."""
        if websocket in self.subscriptions:
            self.subscriptions[websocket]['symbols'] = [
                s for s in self.subscriptions[websocket]['symbols'] if s not in symbols
            ]
            self.subscriptions[websocket]['types'] = [
                t for t in self.subscriptions[websocket]['types'] if t not in types
            ]
    
    async def broadcast(self, message: dict, symbols: List[str] = None, types: List[str] = None):
        """Broadcast message to subscribed clients."""
        for connection in self.active_connections:
            if symbols or types:
                sub = self.subscriptions.get(connection, {})
                sub_symbols = sub.get('symbols', [])
                sub_types = sub.get('types', [])
                
                # Check if client is subscribed
                if symbols and not any(s in sub_symbols for s in symbols):
                    continue
                if types and not any(t in sub_types for t in types):
                    continue
            
            try:
                await connection.send_json(message)
            except Exception as e:
                logger.error(f"Broadcast error: {e}")

# ============================================================================
# Main Application
# ============================================================================

app = FastAPI(title="AI Trading Sidecar", version="1.0.0")

# CORS for development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize components
manager = ConnectionManager()
market_provider = MarketDataProvider()
pattern_detector = PatternDetector()
fib_calculator = FibonacciCalculator()
indicator_engine = AIIndicatorEngine()
sentiment_analyzer = SentimentAnalyzer()
news_fetcher = NewsFetcher(sentiment_analyzer)

# Background tasks
bar_history: Dict[str, pd.DataFrame] = {}
last_pattern_check: Dict[str, int] = {}
last_news_update: Dict[str, int] = {}
sentiment_scores_cache: Dict[str, List[float]] = {}

@app.get("/")
async def root():
    """Health check endpoint."""
    return {"status": "online", "service": "AI Trading Sidecar"}

@app.get("/health")
async def health():
    """Health check for Tauri integration."""
    return {
        "status": "healthy",
        "components": {
            "market_data": True,
            "pattern_detection": True,
            "sentiment": sentiment_analyzer.model_loaded,
            "websocket": len(manager.active_connections)
        }
    }

@app.get("/history/{symbol}")
async def get_history(symbol: str, interval: str = "1", limit: int = 200):
    """Get historical bars for a symbol."""
    bars = await market_provider.get_historical_bars(symbol, interval, limit)
    return {
        "symbol": symbol,
        "bars": [asdict(b) for b in bars]
    }

@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """Main WebSocket endpoint for real-time data."""
    await manager.connect(websocket)
    
    try:
        while True:
            data = await websocket.receive_text()
            message = json.loads(data)
            
            if message.get('action') == 'subscribe':
                symbols = message.get('symbols', [])
                types = message.get('types', ['bars', 'patterns', 'fib', 'indicators', 'sentiment'])
                manager.subscribe(websocket, symbols, types)
                
                # Send initial data
                for symbol in symbols:
                    # Send historical bars
                    bars = await market_provider.get_historical_bars(symbol)
                    await websocket.send_json({
                        'type': 'history',
                        'symbol': symbol,
                        'bars': [asdict(b) for b in bars]
                    })
                    
                    # Store bars for pattern detection
                    bar_history[symbol] = pd.DataFrame([asdict(b) for b in bars])
                    bar_history[symbol]['symbol'] = symbol
                    
                    # Send initial sentiment
                    headlines = await news_fetcher.fetch_headlines(symbol)
                    sentiment_data = SentimentData(
                        symbol=symbol,
                        score=sum(h.sentiment['score'] for h in headlines) / len(headlines) if headlines else 0,
                        trend='neutral',
                        headlines=[{
                            'id': h.id,
                            'title': h.title,
                            'source': h.source,
                            'url': h.url,
                            'publishedAt': h.published_at,
                            'sentiment': h.sentiment
                        } for h in headlines],
                        last_updated=int(time.time())
                    )
                    await websocket.send_json({
                        'type': 'sentiment',
                        'sentiment': asdict(sentiment_data)
                    })
            
            elif message.get('action') == 'unsubscribe':
                symbols = message.get('symbols', [])
                types = message.get('types', ['bars', 'patterns', 'fib', 'indicators', 'sentiment'])
                manager.unsubscribe(websocket, symbols, types)
            
            elif message.get('action') == 'ping':
                await websocket.send_json({'type': 'pong', 'timestamp': int(time.time())})
                
    except WebSocketDisconnect:
        manager.disconnect(websocket)
    except Exception as e:
        logger.error(f"WebSocket error: {e}")
        manager.disconnect(websocket)

async def background_tasks():
    """Background tasks for market data updates."""
    while True:
        try:
            # Get all subscribed symbols
            all_symbols = set()
            for sub in manager.subscriptions.values():
                all_symbols.update(sub.get('symbols', []))
            
            for symbol in all_symbols:
                # Simulate real-time updates
                if symbol in market_provider.current_bars:
                    bar = market_provider.current_bars[symbol]
                    await manager.broadcast({
                        'type': 'bar',
                        'symbol': symbol,
                        'data': asdict(bar)
                    }, symbols=[symbol], types=['bars'])
                
                # Pattern detection (run every 30 seconds per symbol)
                if symbol not in last_pattern_check or (time.time() - last_pattern_check[symbol]) > 30:
                    if symbol in bar_history and len(bar_history[symbol]) >= 20:
                        patterns = pattern_detector.detect_all_patterns(bar_history[symbol], symbol)
                        for pattern in patterns:
                            await manager.broadcast({
                                'type': 'pattern',
                                'symbol': symbol,
                                'pattern': asdict(pattern)
                            }, symbols=[symbol], types=['patterns'])
                        
                        # Fibonacci
                        fib = fib_calculator.find_swing_for_fib(bar_history[symbol])
                        if fib:
                            fib.symbol = symbol
                            await manager.broadcast({
                                'type': 'fib',
                                'data': asdict(fib)
                            }, symbols=[symbol], types=['fib'])
                    
                    last_pattern_check[symbol] = int(time.time())
                
                # News updates (every 60 seconds)
                if symbol not in last_news_update or (time.time() - last_news_update[symbol]) > 60:
                    headlines = await news_fetcher.fetch_headlines(symbol)
                    
                    # Update sentiment cache
                    if symbol not in sentiment_scores_cache:
                        sentiment_scores_cache[symbol] = []
                    for h in headlines:
                        sentiment_scores_cache[symbol].append(h.sentiment['score'])
                        sentiment_scores_cache[symbol] = sentiment_scores_cache[symbol][-100:]
                    
                    # Calculate sentiment
                    avg_score = sum(sentiment_scores_cache[symbol]) / len(sentiment_scores_cache[symbol])
                    trend = 'bullish' if avg_score > 0.3 else 'bearish' if avg_score < -0.3 else 'neutral'
                    
                    sentiment_data = SentimentData(
                        symbol=symbol,
                        score=avg_score,
                        trend=trend,
                        headlines=[{
                            'id': h.id,
                            'title': h.title,
                            'source': h.source,
                            'url': h.url,
                            'publishedAt': h.published_at,
                            'sentiment': h.sentiment
                        } for h in headlines],
                        last_updated=int(time.time())
                    )
                    
                    await manager.broadcast({
                        'type': 'sentiment',
                        'sentiment': asdict(sentiment_data)
                    }, symbols=[symbol], types=['sentiment'])
                    
                    # AI Indicator (Sentiment MA)
                    if len(sentiment_scores_cache[symbol]) >= 14:
                        sentiment_ma = indicator_engine.calculate_sentiment_ma(
                            sentiment_scores_cache[symbol], 14
                        )
                        if sentiment_ma:
                            indicator = IndicatorData(
                                id=f"sentiment_ma_{symbol}",
                                name="AI Sentiment MA",
                                symbol=symbol,
                                type="overlay",
                                data=sentiment_ma,
                                color="#00d9ff"
                            )
                            await manager.broadcast({
                                'type': 'indicator',
                                'indicator': asdict(indicator)
                            }, symbols=[symbol], types=['indicators'])
                    
                    last_news_update[symbol] = int(time.time())
            
            await asyncio.sleep(5)  # Update every 5 seconds
            
        except Exception as e:
            logger.error(f"Background task error: {e}")
            await asyncio.sleep(10)

# Initialize strategy manager
strategy_manager = StrategyManager()

# ============================================================================
# Strategy Management Endpoints
# ============================================================================

@app.get("/strategies")
async def get_strategies():
    """Get all saved strategies."""
    return {"strategies": list(strategy_manager.strategies.values())}

@app.get("/strategies/{strategy_id}")
async def get_strategy(strategy_id: str):
    """Get a specific strategy."""
    strategy = strategy_manager.get_strategy(strategy_id)
    if not strategy:
        raise HTTPException(status_code=404, detail="Strategy not found")
    return strategy

@app.post("/strategies")
async def create_strategy(strategy: dict):
    """Create a new strategy."""
    strategy_id = strategy_manager.add_strategy(strategy)
    return {"id": strategy_id, "message": "Strategy created"}

@app.put("/strategies/{strategy_id}")
async def update_strategy(strategy_id: str, strategy: dict):
    """Update an existing strategy."""
    strategy['id'] = strategy_id
    if strategy_manager.update_strategy(strategy):
        return {"message": "Strategy updated"}
    raise HTTPException(status_code=404, detail="Strategy not found")

@app.delete("/strategies/{strategy_id}")
async def delete_strategy(strategy_id: str):
    """Delete a strategy."""
    if strategy_manager.remove_strategy(strategy_id):
        return {"message": "Strategy deleted"}
    raise HTTPException(status_code=404, detail="Strategy not found")

@app.post("/strategies/{strategy_id}/backtest")
async def backtest_strategy(strategy_id: str, symbol: str, interval: str = "1", limit: int = 500):
    """Run backtest for a strategy."""
    # Get historical data
    bars = await market_provider.get_historical_bars(symbol, interval, limit)
    if not bars:
        raise HTTPException(status_code=400, detail="Could not fetch data")
    
    # Convert to DataFrame
    df = pd.DataFrame([asdict(b) for b in bars])
    df['symbol'] = symbol
    
    # Run backtest
    result = strategy_manager.backtest_strategy(strategy_id, df)
    if not result:
        raise HTTPException(status_code=404, detail="Strategy not found")
    
    return asdict(result)

@app.post("/strategies/{strategy_id}/signals")
async def get_signals(strategy_id: str, symbol: str, interval: str = "1", limit: int = 100):
    """Get current trading signals for a strategy."""
    strategy = strategy_manager.get_strategy(strategy_id)
    if not strategy:
        raise HTTPException(status_code=404, detail="Strategy not found")
    
    # Get recent data
    bars = await market_provider.get_historical_bars(symbol, interval, limit)
    if not bars:
        raise HTTPException(status_code=400, detail="Could not fetch data")
    
    # Convert to DataFrame
    df = pd.DataFrame([asdict(b) for b in bars])
    df['symbol'] = symbol
    
    # Get signals
    signals = strategy_manager.run_live_signals(strategy, df)
    return {"signals": [asdict(s) for s in signals]}

@app.get("/strategies/{strategy_id}/insights")
async def get_strategy_insights(strategy_id: str, symbol: str, interval: str = "1", limit: int = 500):
    """Get AI-generated insights for a strategy."""
    # Get historical data
    bars = await market_provider.get_historical_bars(symbol, interval, limit)
    if not bars:
        raise HTTPException(status_code=400, detail="Could not fetch data")
    
    # Convert to DataFrame
    df = pd.DataFrame([asdict(b) for b in bars])
    df['symbol'] = symbol
    
    # Get insights
    insights = strategy_manager.get_ai_insights(strategy_id, df)
    return {"insights": [asdict(i) for i in insights]}

@app.get("/market/regime")
async def get_market_regime(symbol: str, interval: str = "1", limit: int = 200):
    """Get current market regime analysis."""
    bars = await market_provider.get_historical_bars(symbol, interval, limit)
    if not bars:
        raise HTTPException(status_code=400, detail="Could not fetch data")
    
    df = pd.DataFrame([asdict(b) for b in bars])
    df['symbol'] = symbol
    
    regime_info = strategy_manager.get_market_regime(df)
    return regime_info

@app.get("/indicators/calculate")
async def calculate_indicators(
    symbol: str, 
    indicator_type: str = "sma",
    period: int = 14,
    interval: str = "1",
    limit: int = 200
):
    """Calculate a specific indicator on demand."""
    bars = await market_provider.get_historical_bars(symbol, interval, limit)
    if not bars:
        raise HTTPException(status_code=400, detail="Could not fetch data")
    
    df = pd.DataFrame([asdict(b) for b in bars])
    df['symbol'] = symbol
    
    # Calculate indicator
    calculator = IndicatorCalculator()
    config = {
        'indicators': [{
            'id': 'custom',
            'type': indicator_type,
            'params': {'period': period},
            'source': 'close'
        }]
    }
    
    indicators = calculator.calculate_all(df, config)
    result = []
    
    if 'custom' in indicators:
        for i, val in enumerate(indicators['custom']):
            if pd.notna(val):
                result.append({
                    'time': int(df['time'].iloc[i]),
                    'value': float(val)
                })
    
    return {
        'indicator': indicator_type,
        'period': period,
        'data': result[-100:]  # Last 100 values
    }

# ============================================================================
# Adaptive AI Trading Endpoints
# ============================================================================

# Initialize adaptive trading system
adaptive_system = AdaptiveTradingSystem()

@app.post("/ai/learn")
async def learn_from_trade(trade_data: dict):
    """Submit a completed trade for the AI to learn from."""
    try:
        adaptive_system.learn_from_trade(trade_data)
        return {"message": "Trade data recorded for learning"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/ai/optimize/{strategy_id}")
async def optimize_strategy(strategy_id: str, symbol: str, interval: str = "1"):
    """Run genetic optimization on a strategy."""
    strategy = strategy_manager.get_strategy(strategy_id)
    if not strategy:
        raise HTTPException(status_code=404, detail="Strategy not found")
    
    # Set strategy for optimization
    adaptive_system.set_strategy(strategy)
    
    # Get historical data
    bars = await market_provider.get_historical_bars(symbol, interval, 500)
    if not bars:
        raise HTTPException(status_code=400, detail="Could not fetch data")
    
    df = pd.DataFrame([asdict(b) for b in bars])
    df['symbol'] = symbol
    
    # Define fitness function (Sharpe ratio from backtest)
    def fitness_fn(params):
        # Clone strategy with new parameters
        test_strategy = copy.deepcopy(strategy)
        
        # Apply optimized parameters
        for ind in test_strategy.get('indicators', []):
            ind_id = ind['id']
            if f'{ind_id}_period' in params:
                ind['params']['period'] = int(params[f'{ind_id}_period'])
        
        if 'stop_atr_mult' in params:
            test_strategy['stopLoss']['value'] = params['stop_atr_mult']
        if 'risk_reward' in params:
            test_strategy['takeProfit']['riskRewardRatio'] = params['risk_reward']
        
        # Run quick backtest
        result = strategy_manager.backtest_strategy(strategy_id, df)
        if not result:
            return -1
        
        # Use Sharpe ratio as fitness
        return result.sharpe_ratio if result.sharpe_ratio > 0 else -1
    
    # Run optimization
    optimized_params = adaptive_system.optimize_strategy(fitness_fn)
    
    return {
        "strategy_id": strategy_id,
        "optimized_parameters": optimized_params,
        "message": "Optimization complete"
    }

@app.get("/ai/advice/{strategy_id}")
async def get_strategy_advice(strategy_id: str, symbol: str, interval: str = "1"):
    """Get AI-generated advice for improving a strategy."""
    strategy = strategy_manager.get_strategy(strategy_id)
    if not strategy:
        raise HTTPException(status_code=404, detail="Strategy not found")
    
    # Get historical data
    bars = await market_provider.get_historical_bars(symbol, interval, 500)
    if not bars:
        raise HTTPException(status_code=400, detail="Could not fetch data")
    
    df = pd.DataFrame([asdict(b) for b in bars])
    df['symbol'] = symbol
    
    # Run backtest
    result = strategy_manager.backtest_strategy(strategy_id, df)
    if not result:
        raise HTTPException(status_code=400, detail="Could not run backtest")
    
    backtest_dict = asdict(result)
    advice = adaptive_system.get_advice(backtest_dict)
    
    return {
        "strategy_id": strategy_id,
        "advice": [
            {
                "id": a.id,
                "type": a.type,
                "priority": a.priority,
                "title": a.title,
                "description": a.description,
                "current_value": a.current_value,
                "suggested_value": a.suggested_value,
                "confidence": a.confidence,
                "reasoning": a.reasoning,
                "expected_impact": a.expected_impact
            }
            for a in advice
        ]
    }

@app.get("/ai/signal")
async def get_trading_signal(symbol: str, interval: str = "1", limit: int = 100):
    """Get current trading signal based on learned patterns."""
    bars = await market_provider.get_historical_bars(symbol, interval, limit)
    if not bars:
        raise HTTPException(status_code=400, detail="Could not fetch data")
    
    df = pd.DataFrame([asdict(b) for b in bars])
    df['symbol'] = symbol
    
    signal = adaptive_system.get_trading_signal(df)
    
    return signal

@app.get("/ai/patterns")
async def get_learned_patterns():
    """Get all patterns learned by the AI."""
    patterns = adaptive_system.advisor.pattern_learner.patterns
    
    return {
        "patterns": [
            {
                "id": pid,
                "name": p.name,
                "category": p.category,
                "success_rate": p.success_rate,
                "avg_return": p.avg_return,
                "sample_count": p.sample_count,
                "last_updated": p.last_updated
            }
            for pid, p in patterns.items()
        ]
    }

@app.get("/ai/market-state")
async def get_market_state(symbol: str, interval: str = "1"):
    """Get current market regime analysis."""
    bars = await market_provider.get_historical_bars(symbol, interval, 200)
    if not bars:
        raise HTTPException(status_code=400, detail="Could not fetch data")
    
    df = pd.DataFrame([asdict(b) for b in bars])
    df['symbol'] = symbol
    
    state = adaptive_system.advisor.get_market_state(df)
    
    return {
        "regime": state.regime,
        "trend_strength": state.trend_strength,
        "volatility": state.volatility,
        "volume_profile": state.volume_profile,
        "momentum": state.momentum,
        "sentiment": state.sentiment
    }

@app.get("/ai/export")
async def export_ai_knowledge():
    """Export learned AI knowledge for persistence."""
    knowledge = adaptive_system.export_knowledge()
    return knowledge

@app.post("/ai/import")
async def import_ai_knowledge(knowledge: dict):
    """Import previously learned AI knowledge."""
    try:
        adaptive_system.import_knowledge(knowledge)
        return {"message": "Knowledge imported successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# Start background tasks
@app.on_event("startup")
async def startup():
    asyncio.create_task(background_tasks())
    logger.info("AI Trading Sidecar started on ws://127.0.0.1:8765/ws")

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8765, log_level="info")
