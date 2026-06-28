"""
Adaptive AI Trading System
Uses reinforcement learning, genetic algorithms, and pattern recognition to improve trading strategies.
"""

import asyncio
import json
import logging
import uuid
import random
import math
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, field, asdict
from collections import defaultdict, deque
import copy

import pandas as pd
import numpy as np

logger = logging.getLogger(__name__)

# ============================================================================
# Genetic Algorithm for Strategy Optimization
# ============================================================================

@dataclass
class Gene:
    """Represents a gene in the strategy chromosome."""
    parameter: str
    value: float
    min_value: float
    max_value: float
    mutation_rate: float = 0.1
    mutation_strength: float = 0.2

@dataclass
class Individual:
    """Represents a candidate strategy in the population."""
    id: str
    genes: List[Gene]
    fitness: float = 0.0
    age: int = 0
    parent_ids: List[str] = field(default_factory=list)

@dataclass
class EvolutionResult:
    """Result of an evolution cycle."""
    generation: int
    best_individual: Individual
    population_avg_fitness: float
    population_diversity: float
    improvement: float

class GeneticOptimizer:
    """Genetic algorithm for optimizing trading strategy parameters."""
    
    def __init__(self, population_size: int = 20, elite_count: int = 4):
        self.population_size = population_size
        self.elite_count = elite_count
        self.mutation_rate = 0.15
        self.crossover_rate = 0.7
        self.generation = 0
        self.population: List[Individual] = []
        self.best_ever: Optional[Individual] = None
        self.fitness_history: List[float] = []
        
    def initialize_population(self, parameter_ranges: Dict[str, Tuple[float, float]]) -> List[Individual]:
        """Create initial random population."""
        self.population = []
        
        for i in range(self.population_size):
            genes = []
            for param, (min_val, max_val) in parameter_ranges.items():
                gene = Gene(
                    parameter=param,
                    value=random.uniform(min_val, max_val),
                    min_value=min_val,
                    max_value=max_val,
                    mutation_rate=self.mutation_rate,
                    mutation_strength=(max_val - min_val) * 0.1
                )
                genes.append(gene)
            
            individual = Individual(
                id=str(uuid.uuid4())[:8],
                genes=genes
            )
            self.population.append(individual)
        
        return self.population
    
    def evaluate_population(self, fitness_fn) -> None:
        """Evaluate fitness for all individuals."""
        for individual in self.population:
            params = {g.parameter: g.value for g in individual.genes}
            individual.fitness = fitness_fn(params)
            individual.age += 1
            
            # Track best ever
            if not self.best_ever or individual.fitness > self.best_ever.fitness:
                self.best_ever = copy.deepcopy(individual)
        
        self.fitness_history.append(np.mean([i.fitness for i in self.population]))
    
    def selection(self) -> List[Individual]:
        """Select individuals for breeding using tournament selection."""
        tournament_size = 3
        selected = []
        
        for _ in range(self.population_size // 2):
            tournament = random.sample(self.population, tournament_size)
            winner = max(tournament, key=lambda x: x.fitness)
            selected.append(winner)
        
        return selected
    
    def crossover(self, parent1: Individual, parent2: Individual) -> Tuple[Individual, Individual]:
        """Perform crossover between two parents."""
        if random.random() > self.crossover_rate:
            return copy.deepcopy(parent1), copy.deepcopy(parent2)
        
        child1_genes = []
        child2_genes = []
        
        for g1, g2 in zip(parent1.genes, parent2.genes):
            if random.random() < 0.5:
                child1_genes.append(copy.deepcopy(g1))
                child2_genes.append(copy.deepcopy(g2))
            else:
                child1_genes.append(copy.deepcopy(g2))
                child2_genes.append(copy.deepcopy(g1))
        
        return (
            Individual(id=str(uuid.uuid4())[:8], genes=child1_genes, parent_ids=[parent1.id, parent2.id]),
            Individual(id=str(uuid.uuid4())[:8], genes=child2_genes, parent_ids=[parent1.id, parent2.id])
        )
    
    def mutate(self, individual: Individual) -> Individual:
        """Apply mutation to an individual."""
        for gene in individual.genes:
            if random.random() < gene.mutation_rate:
                # Gaussian mutation
                delta = random.gauss(0, gene.mutation_strength)
                gene.value += delta
                gene.value = max(gene.min_value, min(gene.max_value, gene.value))
        return individual
    
    def evolve(self) -> EvolutionResult:
        """Run one generation of evolution."""
        self.generation += 1
        
        # Sort by fitness and keep elites
        self.population.sort(key=lambda x: x.fitness, reverse=True)
        elites = self.population[:self.elite_count]
        
        # Selection
        selected = self.selection()
        
        # Create new generation
        new_population = list(elites)  # Keep elites unchanged
        
        while len(new_population) < self.population_size:
            parent1, parent2 = random.sample(selected, 2)
            child1, child2 = self.crossover(parent1, parent2)
            child1 = self.mutate(child1)
            child2 = self.mutate(child2)
            new_population.extend([child1, child2])
        
        self.population = new_population[:self.population_size]
        
        # Calculate diversity
        fitnesses = [i.fitness for i in self.population]
        diversity = np.std(fitnesses) if len(fitnesses) > 1 else 0
        
        # Calculate improvement
        improvement = 0
        if len(self.fitness_history) >= 2:
            improvement = self.fitness_history[-1] - self.fitness_history[-2]
        
        return EvolutionResult(
            generation=self.generation,
            best_individual=max(self.population, key=lambda x: x.fitness),
            population_avg_fitness=np.mean(fitnesses),
            population_diversity=diversity,
            improvement=improvement
        )
    
    def get_best_parameters(self) -> Dict[str, float]:
        """Get the best parameters found so far."""
        if not self.best_ever:
            return {}
        return {g.parameter: g.value for g in self.best_ever.genes}

# ============================================================================
# Reinforcement Learning for Strategy Adaptation
# ============================================================================

@dataclass
class MarketState:
    """Represents the current market state for RL."""
    regime: str  # trending, ranging, volatile, calm
    trend_strength: float
    volatility: float
    volume_profile: str  # high, normal, low
    momentum: float
    sentiment: float
    
@dataclass
class TradingAction:
    """Represents a trading action."""
    action_type: str  # enter_long, enter_short, hold, exit
    confidence: float
    position_size: float
    
@dataclass
class Experience:
    """Represents a single experience in the replay buffer."""
    state: Dict
    action: str
    reward: float
    next_state: Dict
    done: bool

class QLearningAgent:
    """Q-Learning agent for trading decisions."""
    
    def __init__(self, state_dim: int = 6, action_dim: int = 4, learning_rate: float = 0.01, 
                 discount_factor: float = 0.95, epsilon: float = 0.1):
        self.state_dim = state_dim
        self.action_dim = action_dim
        self.lr = learning_rate
        self.gamma = discount_factor
        self.epsilon = epsilon
        
        # Q-table (simplified - in production use neural network)
        self.q_table: Dict[str, np.ndarray] = defaultdict(lambda: np.zeros(action_dim))
        
        # Replay buffer
        self.replay_buffer: deque = deque(maxlen=10000)
        self.batch_size = 32
        
    def discretize_state(self, state: MarketState) -> str:
        """Convert continuous state to discrete for Q-table."""
        features = [
            state.trend_strength,  # -1 to 1
            state.volatility,  # 0 to 1
            state.momentum,  # -1 to 1
            state.sentiment,  # -1 to 1
        ]
        
        discrete = []
        for f in features:
            if f < -0.5:
                discrete.append('neg')
            elif f < 0:
                discrete.append('slight_neg')
            elif f < 0.5:
                discrete.append('slight_pos')
            else:
                discrete.append('pos')
        
        return '_'.join(discrete)
    
    def choose_action(self, state: MarketState) -> TradingAction:
        """Choose action based on current state using epsilon-greedy."""
        state_key = self.discretize_state(state)
        
        if random.random() < self.epsilon:
            action_idx = random.randint(0, self.action_dim - 1)
        else:
            action_idx = np.argmax(self.q_table[state_key])
        
        actions = ['enter_long', 'enter_short', 'hold', 'exit']
        action_type = actions[action_idx]
        
        # Calculate confidence based on Q-values
        q_values = self.q_table[state_key]
        max_q = np.max(q_values)
        confidence = (max_q - np.mean(q_values)) / (max_q + 0.001)
        
        return TradingAction(
            action_type=action_type,
            confidence=min(1.0, max(0.0, confidence)),
            position_size=0.1  # Base position size
        )
    
    def store_experience(self, state: MarketState, action: str, reward: float, 
                        next_state: MarketState, done: bool) -> None:
        """Store experience in replay buffer."""
        self.replay_buffer.append(Experience(
            state=self.discretize_state(state),
            action=action,
            reward=reward,
            next_state=self.discretize_state(next_state),
            done=done
        ))
    
    def learn(self) -> float:
        """Learn from batch of experiences using Q-learning update."""
        if len(self.replay_buffer) < self.batch_size:
            return 0.0
        
        batch = random.sample(list(self.replay_buffer), self.batch_size)
        total_loss = 0.0
        
        for exp in batch:
            current_q = self.q_table[exp.state][self._action_to_idx(exp.action)]
            max_next_q = np.max(self.q_table[exp.next_state])
            
            # Q-learning update
            if exp.done:
                target = exp.reward
            else:
                target = exp.reward + self.gamma * max_next_q
            
            # Update Q-value
            self.q_table[exp.state][self._action_to_idx(exp.action)] += \
                self.lr * (target - current_q)
            
            total_loss += abs(target - current_q)
        
        # Decay epsilon
        self.epsilon = max(0.01, self.epsilon * 0.995)
        
        return total_loss / self.batch_size
    
    def _action_to_idx(self, action: str) -> int:
        actions = ['enter_long', 'enter_short', 'hold', 'exit']
        return actions.index(action)
    
    def get_policy(self) -> Dict[str, str]:
        """Get the current policy (best action for each known state)."""
        actions = ['enter_long', 'enter_short', 'hold', 'exit']
        return {
            state: actions[idx] 
            for state, q_values in self.q_table.items()
            for idx in [np.argmax(q_values)]
        }

# ============================================================================
# Pattern Recognition & Learning
# ============================================================================

@dataclass
class PatternMatch:
    """Represents a matched historical pattern."""
    pattern_id: str
    pattern_type: str
    similarity: float
    future_outcome: float  # Average return after pattern
    occurrences: int
    timeframe: str
    
@dataclass
class LearnedPattern:
    """A pattern discovered through machine learning."""
    id: str
    name: str
    features: List[float]
    category: str
    success_rate: float
    avg_return: float
    sample_count: int
    last_updated: int

class PatternLearner:
    """Learn and recognize profitable trading patterns."""
    
    def __init__(self):
        self.patterns: Dict[str, LearnedPattern] = {}
        self.pattern_history: deque = deque(maxlen=1000)
        self.feature_scaler = None  # Would use sklearn StandardScaler in production
        
    def extract_features(self, bars: pd.DataFrame) -> np.ndarray:
        """Extract features from price data for pattern recognition."""
        if len(bars) < 20:
            return np.zeros(12)
        
        close = bars['close'].values
        high = bars['high'].values
        low = bars['low'].values
        volume = bars['volume'].values
        
        # Normalize to recent range
        recent_max = close[-20:].max()
        recent_min = close[-20:].min()
        price_range = recent_max - recent_min if recent_max != recent_min else 1
        
        features = [
            # Momentum features
            (close[-1] - close[-5]) / price_range,  # 5-period momentum
            (close[-1] - close[-10]) / price_range,  # 10-period momentum
            (close[-1] - close[-20]) / price_range,  # 20-period momentum
            
            # Volatility features
            np.std(close[-20:]) / price_range,  # 20-period volatility
            np.std(close[-5:]) / price_range,  # 5-period volatility
            
            # Range features
            (high[-1] - low[-1]) / price_range,  # Today's range
            max(high[-20:]) / price_range - min(low[-20:]) / price_range,  # 20-bar range
            
            # Volume features
            np.mean(volume[-20:]) / (np.mean(volume) + 1),  # Relative volume
            volume[-1] / (np.mean(volume[-20:]) + 1),  # Volume spike
            
            # Trend features
            self._calculate_trend_strength(close[-20:]),
            self._calculate_trend_strength(close[-5:]),
            
            # Shape features
            self._calculate_momentum_direction(close[-5:]),
            self._calculate_momentum_direction(close[-20:])
        ]
        
        return np.array(features)
    
    def _calculate_trend_strength(self, prices: np.ndarray) -> float:
        """Calculate trend strength using linear regression slope."""
        if len(prices) < 2:
            return 0.0
        x = np.arange(len(prices))
        slope = np.polyfit(x, prices, 1)[0]
        return slope / (np.std(prices) + 0.001)
    
    def _calculate_momentum_direction(self, prices: np.ndarray) -> float:
        """Calculate momentum direction."""
        if len(prices) < 2:
            return 0.0
        return (prices[-1] - prices[0]) / (prices[0] + 0.001)
    
    def learn_from_outcome(self, features: np.ndarray, outcome: float) -> None:
        """Update pattern knowledge based on trade outcome."""
        pattern_id = self._features_to_pattern_id(features)
        
        if pattern_id in self.patterns:
            pattern = self.patterns[pattern_id]
            # Update running average
            n = pattern.sample_count
            pattern.avg_return = (pattern.avg_return * n + outcome) / (n + 1)
            pattern.success_rate = (pattern.success_rate * n + (outcome > 0)) / (n + 1)
            pattern.sample_count += 1
        else:
            self.patterns[pattern_id] = LearnedPattern(
                id=pattern_id,
                name=f"Pattern_{len(self.patterns)}",
                features=features.tolist(),
                category=self._categorize_pattern(features),
                success_rate=1.0 if outcome > 0 else 0.0,
                avg_return=outcome,
                sample_count=1,
                last_updated=int(datetime.now().timestamp())
            )
        
        self.pattern_history.append({
            'features': features,
            'outcome': outcome,
            'timestamp': datetime.now().timestamp()
        })
    
    def _features_to_pattern_id(self, features: np.ndarray) -> str:
        """Convert features to a pattern ID by discretization."""
        discrete = []
        for f in features:
            if f < -0.3:
                discrete.append('N')
            elif f < 0:
                discrete.append('n')
            elif f < 0.3:
                discrete.append('p')
            else:
                discrete.append('P')
        return ''.join(discrete)
    
    def _categorize_pattern(self, features: np.ndarray) -> str:
        """Categorize pattern based on features."""
        momentum = np.mean(features[:3])
        volatility = np.mean(features[3:5])
        
        if momentum > 0.3:
            return 'bullish_momentum'
        elif momentum < -0.3:
            return 'bearish_momentum'
        elif volatility > 0.5:
            return 'high_volatility'
        elif volatility < 0.2:
            return 'low_volatility'
        else:
            return 'neutral'
    
    def find_similar_patterns(self, features: np.ndarray, top_n: int = 5) -> List[PatternMatch]:
        """Find historically similar patterns."""
        matches = []
        
        for pattern_id, pattern in self.patterns.items():
            if pattern.sample_count < 5:  # Minimum sample size
                continue
            
            similarity = 1.0 / (1.0 + np.linalg.norm(features - np.array(pattern.features)))
            
            matches.append(PatternMatch(
                pattern_id=pattern_id,
                pattern_type=pattern.category,
                similarity=similarity,
                future_outcome=pattern.avg_return,
                occurrences=pattern.sample_count,
                timeframe='1H'
            ))
        
        matches.sort(key=lambda x: x.similarity * math.sqrt(x.occurrences), reverse=True)
        return matches[:top_n]
    
    def predict_outcome(self, features: np.ndarray) -> float:
        """Predict outcome based on learned patterns."""
        similar = self.find_similar_patterns(features, top_n=3)
        
        if not similar:
            return 0.0
        
        # Weighted average based on similarity and sample count
        total_weight = 0
        weighted_sum = 0
        
        for match in similar:
            weight = match.similarity * math.sqrt(match.occurrences)
            weighted_sum += match.future_outcome * weight
            total_weight += weight
        
        return weighted_sum / total_weight if total_weight > 0 else 0.0

# ============================================================================
# Adaptive Strategy Advisor
# ============================================================================

@dataclass
class StrategyAdvice:
    """AI-generated advice for improving a strategy."""
    id: str
    type: str  # 'parameter_change', 'new_rule', 'filter', 'exit_strategy'
    priority: str  # 'high', 'medium', 'low'
    title: str
    description: str
    current_value: Any
    suggested_value: Any
    confidence: float
    reasoning: str
    expected_impact: str  # 'high', 'medium', 'low'

class AdaptiveStrategyAdvisor:
    """AI advisor that learns from results and suggests improvements."""
    
    def __init__(self):
        self.pattern_learner = PatternLearner()
        self.q_agent = QLearningAgent()
        self.trade_history: deque = deque(maxlen=500)
        self.performance_metrics: Dict[str, List[float]] = defaultdict(list)
        
    def analyze_trade(self, trade_data: Dict) -> None:
        """Analyze a completed trade and update learning systems."""
        self.trade_history.append(trade_data)
        
        # Update pattern learner
        if 'features' in trade_data and 'outcome' in trade_data:
            self.pattern_learner.learn_from_outcome(
                np.array(trade_data['features']),
                trade_data['outcome']
            )
        
        # Update RL agent
        state = trade_data.get('market_state')
        action = trade_data.get('action')
        reward = trade_data.get('outcome', 0)
        next_state = trade_data.get('next_state')
        
        if state and action:
            self.q_agent.store_experience(
                state, action, reward, next_state or state, trade_data.get('done', False)
            )
            self.q_agent.learn()
        
        # Track performance metrics
        for metric, value in trade_data.get('metrics', {}).items():
            self.performance_metrics[metric].append(value)
    
    def generate_advice(self, backtest_result: Dict, strategy: Dict) -> List[StrategyAdvice]:
        """Generate advice for improving a strategy based on analysis."""
        advice_list = []
        
        # Analyze win rate
        win_rate = backtest_result.get('win_rate', 0)
        if win_rate < 40:
            advice_list.append(StrategyAdvice(
                id=str(uuid.uuid4())[:8],
                type='filter',
                priority='high',
                title='Low Win Rate Detected',
                description='Consider adding confirmation filters to reduce false signals',
                current_value=f'{win_rate:.1f}%',
                suggested_value='45-55%',
                confidence=0.85,
                reasoning=f'Win rate of {win_rate:.1f}% is below optimal range. '
                         'Adding momentum confirmation or volume filters can help.',
                expected_impact='high'
            ))
        
        # Analyze max drawdown
        max_dd = backtest_result.get('max_drawdown', 0)
        if max_dd > 20:
            advice_list.append(StrategyAdvice(
                id=str(uuid.uuid4())[:8],
                type='risk_management',
                priority='high',
                title='Reduce Drawdown',
                description='Implement tighter stops or reduce position sizing',
                current_value=f'{max_dd:.1f}%',
                suggested_value='10-15%',
                confidence=0.90,
                reasoning=f'Drawdown of {max_dd:.1f}% is high. Reducing position size '
                         'or adding correlation filters can improve risk-adjusted returns.',
                expected_impact='high'
            ))
        
        # Analyze profit factor
        profit_factor = backtest_result.get('profit_factor', 0)
        if profit_factor < 1.5 and profit_factor > 0:
            advice_list.append(StrategyAdvice(
                id=str(uuid.uuid4())[:8],
                type='parameter_change',
                priority='medium',
                title='Improve Risk/Reward',
                description='Adjust stop loss and take profit levels',
                current_value=f'{profit_factor:.2f}',
                suggested_value='2.0+',
                confidence=0.75,
                reasoning=f'Profit factor of {profit_factor:.2f} suggests suboptimal '
                         'risk/reward ratio. Wider take profit or tighter stop could help.',
                expected_impact='medium'
            ))
        
        # Analyze trade frequency
        total_trades = backtest_result.get('total_trades', 0)
        if total_trades < 20:
            advice_list.append(StrategyAdvice(
                id=str(uuid.uuid4())[:8],
                type='new_rule',
                priority='medium',
                title='Increase Trading Opportunities',
                description='Add additional entry conditions or adjust parameters',
                current_value=total_trades,
                suggested_value='30+',
                confidence=0.70,
                reasoning=f'Only {total_trades} trades in backtest period. '
                         'Adding parallel conditions or relaxing filters could help.',
                expected_impact='medium'
            ))
        
        # Learn from patterns
        if hasattr(self, 'pattern_learner') and self.pattern_learner.patterns:
            best_pattern = max(self.pattern_learner.patterns.values(), 
                             key=lambda p: p.success_rate * p.sample_count)
            
            if best_pattern.success_rate > 0.6:
                advice_list.append(StrategyAdvice(
                    id=str(uuid.uuid4())[:8],
                    type='filter',
                    priority='low',
                    title='Pattern-Based Filter',
                    description=f'Your patterns show {best_pattern.success_rate:.0%} success when market is {best_pattern.category}',
                    current_value='no filter',
                    suggested_value=f'confirm {best_pattern.category}',
                    confidence=best_pattern.success_rate,
                    reasoning=f'Historical analysis shows {best_pattern.occurrences} occurrences '
                             f'of {best_pattern.category} patterns with {best_pattern.success_rate:.0%} success rate.',
                    expected_impact='medium'
                ))
        
        # Analyze by market regime
        regime_performance = self._analyze_regime_performance()
        if regime_performance:
            best_regime = max(regime_performance.items(), key=lambda x: x[1]['return'])
            worst_regime = min(regime_performance.items(), key=lambda x: x[1]['return'])
            
            if best_regime[1]['trades'] >= 5 and worst_regime[1]['return'] < 0:
                advice_list.append(StrategyAdvice(
                    id=str(uuid.uuid4())[:8],
                    type='filter',
                    priority='high',
                    title=f'Avoid {worst_regime[0].title()} Markets',
                    description=f'Your strategy performs poorly in {worst_regime[0]} conditions',
                    current_value=f'{worst_regime[1]["return"]:.1f}% return',
                    suggested_value='0% exposure',
                    confidence=0.80,
                    reasoning=f'Backtest shows {worst_regime[1]["return"]:.1f}% return in '
                             f'{worst_regime[0]} vs {best_regime[1]["return"]:.1f}% in {best_regime[0]}. '
                             f'Consider adding regime filters.',
                    expected_impact='high'
                ))
        
        return advice_list
    
    def _analyze_regime_performance(self) -> Dict[str, Dict]:
        """Analyze performance by market regime."""
        regime_stats = defaultdict(lambda: {'return': [], 'trades': 0})
        
        for trade in self.trade_history:
            regime = trade.get('regime', 'unknown')
            outcome = trade.get('outcome', 0)
            regime_stats[regime]['return'].append(outcome)
            regime_stats[regime]['trades'] += 1
        
        return {
            regime: {
                'return': np.mean(stats['return']) if stats['return'] else 0,
                'trades': stats['trades']
            }
            for regime, stats in regime_stats.items()
            if stats['trades'] > 0
        }
    
    def get_market_state(self, bars: pd.DataFrame) -> MarketState:
        """Analyze current market state for RL agent."""
        if len(bars) < 50:
            return MarketState(
                regime='unknown',
                trend_strength=0,
                volatility=0,
                volume_profile='normal',
                momentum=0,
                sentiment=0
            )
        
        # Calculate features
        close = bars['close'].values
        volume = bars['volume'].values
        
        # Trend strength
        trend_strength = self.pattern_learner._calculate_trend_strength(close[-50:])
        
        # Volatility
        returns = np.diff(close[-50:]) / close[-50:-1]
        volatility = np.std(returns) * math.sqrt(252)
        
        # Volume profile
        recent_vol = np.mean(volume[-20:])
        avg_vol = np.mean(volume[-50:])
        if recent_vol > avg_vol * 1.5:
            volume_profile = 'high'
        elif recent_vol < avg_vol * 0.5:
            volume_profile = 'low'
        else:
            volume_profile = 'normal'
        
        # Momentum
        momentum = (close[-1] - close[-20]) / close[-20] if len(close) >= 20 else 0
        
        # Determine regime
        if volatility > 0.3:
            regime = 'volatile'
        elif volatility < 0.1 and abs(trend_strength) < 0.2:
            regime = 'calm'
        elif abs(trend_strength) > 0.5:
            regime = 'trending'
        else:
            regime = 'ranging'
        
        return MarketState(
            regime=regime,
            trend_strength=trend_strength,
            volatility=volatility,
            volume_profile=volume_profile,
            momentum=momentum,
            sentiment=0.0  # Would come from sentiment analyzer
        )
    
    def suggest_action(self, bars: pd.DataFrame) -> TradingAction:
        """Get suggested trading action based on learned policy."""
        state = self.get_market_state(bars)
        return self.q_agent.choose_action(state)

# ============================================================================
# Complete Adaptive Trading System
# ============================================================================

class AdaptiveTradingSystem:
    """Main system coordinating all adaptive learning components."""
    
    def __init__(self):
        self.advisor = AdaptiveStrategyAdvisor()
        self.genetic_optimizer = GeneticOptimizer(population_size=15, elite_count=3)
        self.current_strategy: Optional[Dict] = None
        self.learning_enabled = True
        
    def set_strategy(self, strategy: Dict) -> None:
        """Set the current strategy for optimization."""
        self.current_strategy = strategy
        
        # Initialize genetic optimizer with strategy parameter ranges
        parameter_ranges = self._extract_parameter_ranges(strategy)
        if parameter_ranges:
            self.genetic_optimizer.initialize_population(parameter_ranges)
    
    def _extract_parameter_ranges(self, strategy: Dict) -> Dict[str, Tuple[float, float]]:
        """Extract optimizable parameters from strategy."""
        ranges = {}
        
        for ind in strategy.get('indicators', []):
            if 'period' in ind.get('params', {}):
                ranges[f'{ind["id"]}_period'] = (5, 100)
        
        # Add stop loss and take profit ranges
        if strategy.get('stopLoss', {}).get('type') == 'ATR':
            ranges['stop_atr_mult'] = (0.5, 4.0)
        
        if strategy.get('takeProfit', {}).get('type') == 'risk_reward':
            ranges['risk_reward'] = (0.5, 5.0)
        
        return ranges
    
    def optimize_strategy(self, fitness_fn) -> Dict[str, float]:
        """Run genetic optimization to find better parameters."""
        if not self.current_strategy or not self.genetic_optimizer.population:
            return {}
        
        # Run several generations
        for _ in range(10):
            self.genetic_optimizer.evaluate_population(fitness_fn)
            self.genetic_optimizer.evolve()
        
        return self.genetic_optimizer.get_best_parameters()
    
    def learn_from_trade(self, trade_data: Dict) -> None:
        """Learn from a completed trade."""
        if not self.learning_enabled:
            return
        
        self.advisor.analyze_trade(trade_data)
        
        # Extract features if not present
        if 'features' not in trade_data:
            bars = trade_data.get('bars')
            if bars is not None:
                trade_data['features'] = self.advisor.pattern_learner.extract_features(bars).tolist()
    
    def get_advice(self, backtest_result: Dict) -> List[StrategyAdvice]:
        """Get comprehensive advice for strategy improvement."""
        if not self.current_strategy:
            return []
        
        return self.advisor.generate_advice(backtest_result, self.current_strategy)
    
    def get_trading_signal(self, bars: pd.DataFrame) -> Dict:
        """Get current trading signal based on learned knowledge."""
        if not self.learning_enabled:
            return {'action': 'hold', 'confidence': 0}
        
        action = self.advisor.suggest_action(bars)
        pattern_prediction = self.advisor.pattern_learner.predict_outcome(
            self.advisor.pattern_learner.extract_features(bars)
        )
        
        # Combine RL action with pattern prediction
        if action.action_type in ['enter_long', 'enter_short'] and pattern_prediction != 0:
            confidence = (action.confidence + min(abs(pattern_prediction), 1.0)) / 2
        else:
            confidence = action.confidence
        
        return {
            'action': action.action_type,
            'confidence': confidence,
            'position_size': action.position_size,
            'pattern_prediction': pattern_prediction,
            'market_state': asdict(self.advisor.get_market_state(bars))
        }
    
    def export_knowledge(self) -> Dict:
        """Export learned patterns and policies for persistence."""
        return {
            'patterns': {
                pid: asdict(p) for pid, p in self.advisor.pattern_learner.patterns.items()
            },
            'policy': self.advisor.q_agent.get_policy(),
            'performance_history': {
                metric: list(values)
                for metric, values in self.advisor.performance_metrics.items()
            }
        }
    
    def import_knowledge(self, knowledge: Dict) -> None:
        """Import previously learned knowledge."""
        if 'patterns' in knowledge:
            for pid, pattern_data in knowledge['patterns'].items():
                self.advisor.pattern_learner.patterns[pid] = LearnedPattern(**pattern_data)
        
        # Policy would need to be restored to Q-table format
