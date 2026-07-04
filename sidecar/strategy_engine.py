"""
AI Trading Strategy Engine
Handles strategy execution, backtesting, and AI adaptation.
"""

import asyncio
import json
import logging
import uuid
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Set, Any
from dataclasses import dataclass, asdict
from collections import defaultdict
import random

import pandas as pd
import numpy as np

logger = logging.getLogger(__name__)

# ============================================================================
# Data Classes
# ============================================================================

@dataclass
class IndicatorValue:
    time: int
    value: float
    extra: Optional[Dict] = None  # For multi-value indicators like Bollinger

@dataclass
class StrategySignal:
    id: str
    strategy_id: str
    symbol: str
    timestamp: int
    signal_type: str  # 'enter_long', 'enter_short', 'exit', 'signal'
    confidence: float
    price: float
    indicators_used: List[str]
    reasoning: str

@dataclass 
class BacktestTrade:
    id: str
    entry_time: int
    exit_time: int
    direction: str  # 'long' or 'short'
    entry_price: float
    exit_price: float
    size: float
    pnl: float
    pnl_percent: float
    exit_reason: str
    indicators: Dict

@dataclass
class BacktestResult:
    strategy_id: str
    symbol: str
    period_start: int
    period_end: int
    total_trades: int
    winning_trades: int
    losing_trades: int
    win_rate: float
    total_return: float
    max_drawdown: float
    sharpe_ratio: float
    profit_factor: float
    average_win: float
    average_loss: float
    trades: List[BacktestTrade]
    equity_curve: List[Dict]

@dataclass
class AILearningInsight:
    id: str
    type: str  # 'parameter_tweak', 'new_rule', 'pattern_match', 'risk_adjustment'
    priority: str
    title: str
    description: str
    reasoning: str
    confidence: float
    original_value: Any
    suggested_value: Any
    created_at: int

# ============================================================================
# Technical Indicator Calculator
# ============================================================================

class IndicatorCalculator:
    """Calculate technical indicators for trading strategies."""
    
    @staticmethod
    def calculate_sma(data: pd.Series, period: int) -> pd.Series:
        return data.rolling(window=period).mean()
    
    @staticmethod
    def calculate_ema(data: pd.Series, period: int) -> pd.Series:
        return data.ewm(span=period, adjust=False).mean()
    
    @staticmethod
    def calculate_rsi(data: pd.Series, period: int = 14) -> pd.Series:
        delta = data.diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
        rs = gain / loss
        rsi = 100 - (100 / (1 + rs))
        return rsi
    
    @staticmethod
    def calculate_macd(data: pd.Series, fast: int = 12, slow: int = 26, signal: int = 9) -> Dict:
        ema_fast = data.ewm(span=fast, adjust=False).mean()
        ema_slow = data.ewm(span=slow, adjust=False).mean()
        macd_line = ema_fast - ema_slow
        signal_line = macd_line.ewm(span=signal, adjust=False).mean()
        histogram = macd_line - signal_line
        return {
            'macd': macd_line,
            'signal': signal_line,
            'histogram': histogram
        }
    
    @staticmethod
    def calculate_bollinger_bands(data: pd.Series, period: int = 20, std_dev: float = 2) -> Dict:
        sma = data.rolling(window=period).mean()
        std = data.rolling(window=period).std()
        upper = sma + (std * std_dev)
        lower = sma - (std * std_dev)
        return {
            'middle': sma,
            'upper': upper,
            'lower': lower,
            'bandwidth': upper - lower
        }
    
    @staticmethod
    def calculate_atr(high: pd.Series, low: pd.Series, close: pd.Series, period: int = 14) -> pd.Series:
        tr1 = high - low
        tr2 = abs(high - close.shift())
        tr3 = abs(low - close.shift())
        tr = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)
        atr = tr.rolling(window=period).mean()
        return atr
    
    @staticmethod
    def calculate_stochastic(high: pd.Series, low: pd.Series, close: pd.Series, 
                           k_period: int = 14, d_period: int = 3) -> Dict:
        lowest_low = low.rolling(window=k_period).min()
        highest_high = high.rolling(window=k_period).max()
        k = 100 * ((close - lowest_low) / (highest_high - lowest_low))
        d = k.rolling(window=d_period).mean()
        return {'k': k, 'd': d}
    
    def calculate_all(self, bars: pd.DataFrame, config: Dict) -> Dict[str, pd.Series]:
        """Calculate all indicators based on configuration."""
        results = {}
        
        close = bars['close']
        open_ = bars['open']
        high = bars['high']
        low = bars['low']
        volume = bars['volume']
        
        for ind_config in config.get('indicators', []):
            ind_id = ind_config['id']
            ind_type = ind_config['type']
            params = ind_config.get('params', {})
            source = ind_config.get('source', 'close')
            
            data = {
                'close': close,
                'open': open_,
                'high': high,
                'low': low,
                'volume': volume
            }.get(source, close)
            
            try:
                if ind_type == 'sma':
                    results[ind_id] = self.calculate_sma(data, params.get('period', 14))
                elif ind_type == 'ema':
                    results[ind_id] = self.calculate_ema(data, params.get('period', 14))
                elif ind_type == 'rsi':
                    results[ind_id] = self.calculate_rsi(data, params.get('period', 14))
                elif ind_type == 'macd':
                    macd_data = self.calculate_macd(
                        data, 
                        params.get('fast', 12), 
                        params.get('slow', 26),
                        params.get('signal', 9)
                    )
                    results[f'{ind_id}_macd'] = macd_data['macd']
                    results[f'{ind_id}_signal'] = macd_data['signal']
                    results[f'{ind_id}_histogram'] = macd_data['histogram']
                elif ind_type == 'bollinger':
                    bb_data = self.calculate_bollinger_bands(
                        data,
                        params.get('period', 20),
                        params.get('stdDev', 2)
                    )
                    results[f'{ind_id}_middle'] = bb_data['middle']
                    results[f'{ind_id}_upper'] = bb_data['upper']
                    results[f'{ind_id}_lower'] = bb_data['lower']
                elif ind_type == 'atr':
                    results[ind_id] = self.calculate_atr(high, low, close, params.get('period', 14))
                elif ind_type == 'stochastic':
                    stoch_data = self.calculate_stochastic(
                        high, low, close,
                        params.get('k_period', 14),
                        params.get('d_period', 3)
                    )
                    results[f'{ind_id}_k'] = stoch_data['k']
                    results[f'{ind_id}_d'] = stoch_data['d']
            except Exception as e:
                logger.error(f"Error calculating {ind_type}: {e}")
        
        return results

# ============================================================================
# Strategy Rule Engine
# ============================================================================

class RuleEngine:
    """Evaluate trading rules against indicator values."""
    
    def __init__(self, calculator: IndicatorCalculator):
        self.calculator = calculator
    
    def evaluate_condition(self, condition: Dict, indicators: Dict[str, pd.Series], 
                         current_values: Dict[str, float]) -> bool:
        """Evaluate a single condition."""
        indicator = condition.get('indicator', '')
        operator = condition.get('operator', '>')
        value = condition.get('value')
        
        # Get current value of indicator
        if indicator in current_values:
            current = current_values[indicator]
        elif indicator in indicators and len(indicators[indicator]) > 0:
            current = indicators[indicator].iloc[-1]
        else:
            return False
        
        # Handle special values (indicator references)
        if isinstance(value, str) and value in current_values:
            value = current_values[value]
        elif isinstance(value, str) and value in indicators:
            value = indicators[value].iloc[-1] if len(indicators[value]) > 0 else 0
        
        # Evaluate operator
        try:
            if operator == '>':
                return current > value
            elif operator == '<':
                return current < value
            elif operator == '>=':
                return current >= value
            elif operator == '<=':
                return current <= value
            elif operator == '==':
                return abs(current - value) < 0.0001
            elif operator == 'crosses_above':
                if len(indicators.get(indicator, [])) >= 2:
                    prev = indicators[indicator].iloc[-2]
                    return prev <= value and current > value
                return False
            elif operator == 'crosses_below':
                if len(indicators.get(indicator, [])) >= 2:
                    prev = indicators[indicator].iloc[-2]
                    return prev >= value and current < value
                return False
            elif operator == 'between':
                value2 = condition.get('value2', value)
                return min(value, value2) <= current <= max(value, value2)
        except Exception as e:
            logger.debug(f"Condition evaluation error: {e}")
        
        return False
    
    def evaluate_rule(self, rule: Dict, indicators: Dict[str, pd.Series],
                    current_values: Dict[str, float]) -> bool:
        """Evaluate a trading rule (all conditions)."""
        conditions = rule.get('conditions', [])
        logic = rule.get('logic', 'AND')
        
        if not conditions:
            return False
        
        results = [
            self.evaluate_condition(c, indicators, current_values) 
            for c in conditions
        ]
        
        if logic == 'AND':
            return all(results)
        elif logic == 'OR':
            return any(results)
        
        return False

# ============================================================================
# Backtesting Engine
# ============================================================================

class BacktestEngine:
    """Run backtests on trading strategies."""
    
    def __init__(self):
        self.calculator = IndicatorCalculator()
        self.rule_engine = RuleEngine(self.calculator)
    
    def run_backtest(self, strategy: Dict, bars: pd.DataFrame, 
                    initial_capital: float = 10000) -> BacktestResult:
        """Run a backtest on historical data."""
        strategy_id = strategy.get('id', 'unknown')
        symbol = strategy.get('symbol', 'UNKNOWN')
        
        # Calculate indicators
        indicators = self.calculator.calculate_all(bars, strategy)
        
        # Initialize tracking variables
        capital = initial_capital
        position = None
        trades = []
        equity_curve = []
        peak_capital = capital
        
        stop_loss_pct = strategy.get('stopLoss', {}).get('value', 2) / 100
        take_profit_pct = strategy.get('takeProfit', {}).get('riskRewardRatio', 2)
        
        # Iterate through bars
        for i in range(20, len(bars)):  # Start after indicator warmup
            current_bar = bars.iloc[i]
            timestamp = int(current_bar['time'])
            close = current_bar['close']
            
            # Get current indicator values
            current_values = {}
            for key, series in indicators.items():
                if len(series) > i:
                    val = series.iloc[i]
                    if pd.notna(val):
                        current_values[key] = float(val)
            
            # Check for exit signal if in position
            if position:
                should_exit = False
                exit_reason = 'signal'
                
                # Check stop loss
                if position['direction'] == 'long':
                    pnl_pct = (close - position['entry_price']) / position['entry_price']
                    if pnl_pct <= -stop_loss_pct:
                        should_exit = True
                        exit_reason = 'stop_loss'
                    elif pnl_pct >= stop_loss_pct * take_profit_pct:
                        should_exit = True
                        exit_reason = 'take_profit'
                else:  # short
                    pnl_pct = (position['entry_price'] - close) / position['entry_price']
                    if pnl_pct <= -stop_loss_pct:
                        should_exit = True
                        exit_reason = 'stop_loss'
                    elif pnl_pct >= stop_loss_pct * take_profit_pct:
                        should_exit = True
                        exit_reason = 'take_profit'
                
                # Check rule-based exit
                for rule in strategy.get('rules', []):
                    if rule.get('action') == 'exit':
                        if self.rule_engine.evaluate_rule(rule, indicators, current_values):
                            should_exit = True
                            exit_reason = 'rule'
                
                if should_exit:
                    exit_price = close
                    if position['direction'] == 'long':
                        pnl = (exit_price - position['entry_price']) * position['size']
                    else:
                        pnl = (position['entry_price'] - exit_price) * position['size']
                    
                    trades.append(BacktestTrade(
                        id=str(uuid.uuid4())[:8],
                        entry_time=position['entry_time'],
                        exit_time=timestamp,
                        direction=position['direction'],
                        entry_price=position['entry_price'],
                        exit_price=exit_price,
                        size=position['size'],
                        pnl=pnl,
                        pnl_percent=pnl / position['entry_price'] * 100,
                        exit_reason=exit_reason,
                        indicators=position.get('indicators', {})
                    ))
                    
                    capital += pnl
                    position = None
            
            # Check for entry signal if not in position
            if not position:
                for rule in strategy.get('rules', []):
                    action = rule.get('action')
                    if action in ['enter_long', 'enter_short']:
                        if self.rule_engine.evaluate_rule(rule, indicators, current_values):
                            direction = 'long' if action == 'enter_long' else 'short'
                            size = capital / close
                            
                            position = {
                                'direction': direction,
                                'entry_price': close,
                                'entry_time': timestamp,
                                'size': size,
                                'indicators': {k: v for k, v in current_values.items() if k.startswith(tuple(strategy.get('indicators', [])))}
                            }
                            break
            
            # Track equity
            equity = capital
            if position:
                if position['direction'] == 'long':
                    equity += (close - position['entry_price']) * position['size']
                else:
                    equity += (position['entry_price'] - close) * position['size']
            
            equity_curve.append({'time': timestamp, 'value': equity})
            peak_capital = max(peak_capital, equity)
        
        # Calculate metrics
        winning_trades = [t for t in trades if t.pnl > 0]
        losing_trades = [t for t in trades if t.pnl <= 0]
        
        total_return = (capital - initial_capital) / initial_capital * 100
        max_drawdown = (peak_capital - min(e['value'] for e in equity_curve)) / peak_capital * 100 if equity_curve else 0
        
        return BacktestResult(
            strategy_id=strategy_id,
            symbol=symbol,
            period_start=int(bars['time'].iloc[0]),
            period_end=int(bars['time'].iloc[-1]),
            total_trades=len(trades),
            winning_trades=len(winning_trades),
            losing_trades=len(losing_trades),
            win_rate=len(winning_trades) / len(trades) * 100 if trades else 0,
            total_return=total_return,
            max_drawdown=max_drawdown,
            sharpe_ratio=self._calculate_sharpe(trades),
            profit_factor=sum(t.pnl for t in winning_trades) / abs(sum(t.pnl for t in losing_trades)) if losing_trades and sum(t.pnl for t in winning_trades) > 0 else 0,
            average_win=sum(t.pnl for t in winning_trades) / len(winning_trades) if winning_trades else 0,
            average_loss=sum(t.pnl for t in losing_trades) / len(losing_trades) if losing_trades else 0,
            trades=trades,
            equity_curve=equity_curve
        )
    
    def _calculate_sharpe(self, trades: List[BacktestTrade], risk_free_rate: float = 0.02) -> float:
        """Calculate Sharpe ratio from trades."""
        if not trades:
            return 0
        
        returns = [t.pnl_percent for t in trades]
        if not returns:
            return 0
        
        avg_return = np.mean(returns)
        std_return = np.std(returns)
        
        if std_return == 0:
            return 0
        
        sharpe = (avg_return - risk_free_rate) / std_return * np.sqrt(252)  # Annualized
        return sharpe

# ============================================================================
# AI Strategy Adapter
# ============================================================================

class AIStrategyAdapter:
    """Learn from user behavior and market conditions to adapt strategies."""
    
    def __init__(self):
        self.user_preferences = {
            'risk_tolerance': 0.5,
            'preferred_timeframes': ['1H', '4H'],
            'successful_patterns': [],
            'avoided_patterns': [],
            'win_rate_history': [],
            'avg_hold_time': 0
        }
        self.insights: List[AILearningInsight] = []
    
    def analyze_performance(self, backtest_result: BacktestResult) -> List[AILearningInsight]:
        """Analyze backtest results and generate insights."""
        insights = []
        
        # Win rate analysis
        if backtest_result.win_rate < 40:
            insights.append(AILearningInsight(
                id=str(uuid.uuid4())[:8],
                type='risk_adjustment',
                priority='high',
                title='Low Win Rate Detected',
                description='Your strategy has a win rate below 40%. Consider adjusting entry conditions or using tighter stops.',
                reasoning=f'Win rate: {backtest_result.win_rate:.1f}% over {backtest_result.total_trades} trades',
                confidence=0.85,
                original_value=backtest_result.win_rate,
                suggested_value=50.0,
                created_at=int(datetime.now().timestamp())
            ))
        
        # Max drawdown analysis
        if backtest_result.max_drawdown > 20:
            insights.append(AILearningInsight(
                id=str(uuid.uuid4())[:8],
                type='risk_adjustment',
                priority='high',
                title='High Drawdown Warning',
                description='Maximum drawdown exceeds 20%. Consider reducing position size or adding correlation filters.',
                reasoning=f'Max drawdown: {backtest_result.max_drawdown:.1f}%',
                confidence=0.90,
                original_value=backtest_result.max_drawdown,
                suggested_value=15.0,
                created_at=int(datetime.now().timestamp())
            ))
        
        # Profit factor analysis
        if backtest_result.profit_factor < 1.5 and backtest_result.profit_factor > 0:
            insights.append(AILearningInsight(
                id=str(uuid.uuid4())[:8],
                type='parameter_tweak',
                priority='medium',
                title='Improve Profit Factor',
                description='Profit factor is below 1.5. Try adjusting the risk:reward ratio or adding filters.',
                reasoning=f'Profit factor: {backtest_result.profit_factor:.2f}',
                confidence=0.75,
                original_value=backtest_result.profit_factor,
                suggested_value=2.0,
                created_at=int(datetime.now().timestamp())
            ))
        
        # Trade frequency analysis
        if backtest_result.total_trades < 10:
            insights.append(AILearningInsight(
                id=str(uuid.uuid4())[:8],
                type='new_rule',
                priority='low',
                title='Low Trade Frequency',
                description='Strategy generated few trades. Consider adding additional entry conditions for more opportunities.',
                reasoning=f'Total trades: {backtest_result.total_trades}',
                confidence=0.70,
                original_value=backtest_result.total_trades,
                suggested_value=30,
                created_at=int(datetime.now().timestamp())
            ))
        
        # Sharpe ratio analysis
        if backtest_result.sharpe_ratio < 1:
            insights.append(AILearningInsight(
                id=str(uuid.uuid4())[:8],
                type='parameter_tweak',
                priority='medium',
                title='Sharpe Ratio Below 1',
                description='Risk-adjusted returns could be improved. Consider optimizing stop loss and position sizing.',
                reasoning=f'Sharpe ratio: {backtest_result.sharpe_ratio:.2f}',
                confidence=0.80,
                original_value=backtest_result.sharpe_ratio,
                suggested_value=1.5,
                created_at=int(datetime.now().timestamp())
            ))
        
        self.insights = insights
        return insights
    
    def detect_market_regime(self, bars: pd.DataFrame) -> str:
        """Detect current market regime (trending, ranging, volatile, calm)."""
        if len(bars) < 50:
            return 'unknown'
        
        # Calculate trend strength
        sma_20 = bars['close'].rolling(20).mean()
        sma_50 = bars['close'].rolling(50).mean()
        trend_strength = abs(sma_20 - sma_50) / sma_50 * 100
        
        # Calculate volatility
        returns = bars['close'].pct_change()
        volatility = returns.std() * np.sqrt(252) * 100
        
        # Determine regime
        avg_trend = trend_strength.tail(20).mean()
        
        if volatility > 30:
            return 'volatile'
        elif volatility < 10 and avg_trend < 2:
            return 'calm'
        elif avg_trend > 5:
            return 'trending'
        else:
            return 'ranging'
    
    def suggest_timeframe_adjustment(self, regime: str) -> Dict:
        """Suggest timeframe adjustments based on market regime."""
        suggestions = {
            'trending': {
                'recommended': '4H, 1D',
                'reason': 'Higher timeframes capture longer trends better',
                'avoid': 'Very short timeframes (1m, 5m)'
            },
            'ranging': {
                'recommended': '1H, 4H',
                'reason': 'Mean reversion works well on medium timeframes',
                'avoid': 'Daily+ timeframes in tight ranges'
            },
            'volatile': {
                'recommended': '4H, 1D',
                'reason': 'Reduce noise with higher timeframes',
                'avoid': 'Scalping during high volatility'
            },
            'calm': {
                'recommended': '1H, 4H',
                'reason': 'Good conditions for range-bound strategies',
                'avoid': 'Overnight positions'
            }
        }
        return suggestions.get(regime, suggestions['ranging'])
    
    def optimize_parameters(self, strategy: Dict, backtest_result: BacktestResult) -> Dict:
        """Suggest parameter optimizations based on results."""
        suggestions = {}
        
        # Analyze winning vs losing trades
        winning_trades = [t for t in backtest_result.trades if t.pnl > 0]
        losing_trades = [t for t in backtest_result.trades if t.pnl <= 0]
        
        if winning_trades:
            # Find patterns in winning trades
            avg_holding = np.mean([t.exit_time - t.entry_time for t in winning_trades])
            suggestions['optimal_hold_time'] = avg_holding
        
        # Check indicator performance
        for ind in strategy.get('indicators', []):
            ind_id = ind['id']
            period = ind.get('params', {}).get('period', 14)
            
            # Simple optimization: suggest nearby periods
            if period < 21:
                suggestions[f'{ind_id}_suggested_period'] = period + 1
            else:
                suggestions[f'{ind_id}_suggested_period'] = max(5, period - 1)
        
        return suggestions
    
    def generate_strategy_advice(self, strategy: Dict, backtest_result: BacktestResult) -> str:
        """Generate comprehensive strategy advice."""
        advices = []
        
        # Overall assessment
        if backtest_result.sharpe_ratio > 2:
            advices.append("✅ Excellent strategy with strong risk-adjusted returns")
        elif backtest_result.sharpe_ratio > 1:
            advices.append("👍 Good strategy, consider fine-tuning for improvement")
        elif backtest_result.sharpe_ratio > 0:
            advices.append("⚠️ Strategy needs optimization")
        else:
            advices.append("❌ Strategy needs significant changes")
        
        # Specific advice
        if backtest_result.win_rate > 55:
            advices.append("📈 High win rate - consider adding more trades")
        elif backtest_result.win_rate < 40:
            advices.append("🎯 Focus on improving win rate with tighter entry conditions")
        
        if backtest_result.max_drawdown < 10:
            advices.append("🛡️ Excellent risk management")
        elif backtest_result.max_drawdown > 25:
            advices.append("⚠️ Risk management needs improvement - reduce position size")
        
        if backtest_result.profit_factor > 2:
            advices.append("💰 Strong profit factor - your risk:reward is working well")
        elif backtest_result.profit_factor < 1.5:
            advices.append("📊 Improve profit factor by adjusting exits or stops")
        
        return "\n".join(advices)

# ============================================================================
# Strategy Manager
# ============================================================================

class StrategyManager:
    """Manage user strategies and AI adaptation."""
    
    def __init__(self):
        self.strategies: Dict[str, Dict] = {}
        self.backtest_engine = BacktestEngine()
        self.ai_adapter = AIStrategyAdapter()
        self.calculator = IndicatorCalculator()
        self.rule_engine = RuleEngine(self.calculator)
    
    def add_strategy(self, strategy: Dict) -> str:
        """Add a new strategy."""
        strategy_id = strategy.get('id', str(uuid.uuid4())[:8])
        strategy['id'] = strategy_id
        strategy['version'] = strategy.get('version', 1) + 1
        self.strategies[strategy_id] = strategy
        return strategy_id
    
    def remove_strategy(self, strategy_id: str) -> bool:
        """Remove a strategy."""
        if strategy_id in self.strategies:
            del self.strategies[strategy_id]
            return True
        return False
    
    def get_strategy(self, strategy_id: str) -> Optional[Dict]:
        """Get a strategy by ID."""
        return self.strategies.get(strategy_id)
    
    def update_strategy(self, strategy: Dict) -> bool:
        """Update an existing strategy."""
        strategy_id = strategy.get('id')
        if strategy_id and strategy_id in self.strategies:
            strategy['version'] = self.strategies[strategy_id].get('version', 0) + 1
            self.strategies[strategy_id] = strategy
            return True
        return False
    
    def backtest_strategy(self, strategy_id: str, bars: pd.DataFrame) -> Optional[BacktestResult]:
        """Run backtest for a strategy."""
        strategy = self.strategies.get(strategy_id)
        if not strategy:
            return None
        
        strategy['symbol'] = bars['symbol'].iloc[0] if 'symbol' in bars.columns else 'UNKNOWN'
        return self.backtest_engine.run_backtest(strategy, bars)
    
    def run_live_signals(self, strategy: Dict, bars: pd.DataFrame) -> List[StrategySignal]:
        """Run strategy on recent data and generate signals."""
        signals = []
        
        if len(bars) < 20:
            return signals
        
        # Calculate indicators
        indicators = self.calculator.calculate_all(bars, strategy)
        
        # Get current values
        current_values = {}
        for key, series in indicators.items():
            if len(series) > 0:
                val = series.iloc[-1]
                if pd.notna(val):
                    current_values[key] = float(val)
        
        # Check each rule
        for rule in strategy.get('rules', []):
            action = rule.get('action')
            if action in ['enter_long', 'enter_short', 'exit', 'signal']:
                if self.rule_engine.evaluate_rule(rule, indicators, current_values):
                    current_price = float(bars['close'].iloc[-1])
                    timestamp = int(bars['time'].iloc[-1])
                    
                    signal = StrategySignal(
                        id=str(uuid.uuid4())[:8],
                        strategy_id=strategy.get('id', 'unknown'),
                        symbol=strategy.get('symbol', 'UNKNOWN'),
                        timestamp=timestamp,
                        signal_type=action,
                        confidence=0.75,
                        price=current_price,
                        indicators_used=[c['indicator'] for c in rule.get('conditions', [])],
                        reasoning=f"{rule.get('name', 'Rule')} triggered"
                    )
                    signals.append(signal)
        
        return signals
    
    def get_ai_insights(self, strategy_id: str, bars: pd.DataFrame) -> List[AILearningInsight]:
        """Get AI-generated insights for a strategy."""
        backtest_result = self.backtest_strategy(strategy_id, bars)
        if not backtest_result:
            return []
        
        return self.ai_adapter.analyze_performance(backtest_result)
    
    def get_market_regime(self, bars: pd.DataFrame) -> Dict:
        """Get current market regime analysis."""
        regime = self.ai_adapter.detect_market_regime(bars)
        return {
            'regime': regime,
            'timeframe_suggestions': self.ai_adapter.suggest_timeframe_adjustment(regime)
        }
