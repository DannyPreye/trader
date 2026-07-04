// Trading Strategy Types

export interface IndicatorConfig {
  id: string;
  type: 'sma' | 'ema' | 'rsi' | 'macd' | 'bollinger' | 'atr' | 'volume' | 'stochastic' | 'custom';
  params: Record<string, number>;
  source: 'close' | 'open' | 'high' | 'low' | 'volume';
}

export interface Condition {
  id: string;
  indicator: string; // reference to indicator config id
  operator: '>' | '<' | '>=' | '<=' | '==' | 'crosses_above' | 'crosses_below' | 'between';
  value: number | string;
  value2?: number; // for 'between' operator
}

export interface TradingRule {
  id: string;
  name: string;
  conditions: Condition[];
  logic: 'AND' | 'OR';
  action: 'enter_long' | 'enter_short' | 'exit' | 'signal';
}

export interface TradingStrategy {
  id: string;
  name: string;
  description: string;
  version: number;
  author: 'system' | 'user';
  
  // Strategy components
  indicators: IndicatorConfig[];
  rules: TradingRule[];
  
  // Risk management
  positionSizing: {
    method: 'fixed' | 'kelly' | 'ATR_based' | 'volatility';
    value: number;
  };
  stopLoss: {
    type: 'fixed' | 'ATR' | 'swing' | 'none';
    value: number;
  };
  takeProfit: {
    type: 'fixed' | 'risk_reward' | 'trailing' | 'none';
    value: number;
    riskRewardRatio?: number;
  };
  
  // Meta information
  tags: string[];
  timeframe: string;
  markets: ('stocks' | 'crypto' | 'forex')[];
  createdAt: number;
  updatedAt: number;
}

export interface BacktestResult {
  strategyId: string;
  symbol: string;
  period: { start: number; end: number };
  
  // Performance metrics
  totalReturn: number;
  annualizedReturn: number;
  sharpeRatio: number;
  maxDrawdown: number;
  winRate: number;
  profitFactor: number;
  totalTrades: number;
  winningTrades: number;
  losingTrades: number;
  averageWin: number;
  averageLoss: number;
  
  // Trade log
  trades: Trade[];
  
  // Equity curve (for charting)
  equityCurve: { time: number; value: number }[];
}

export interface Trade {
  id: string;
  entryTime: number;
  exitTime: number;
  direction: 'long' | 'short';
  entryPrice: number;
  exitPrice: number;
  size: number;
  pnl: number;
  pnlPercent: number;
  exitReason: 'stop_loss' | 'take_profit' | 'signal' | 'manual';
}

export interface AILearningState {
  strategyId: string;
  userId: string;
  
  // What the AI has learned
  marketRegime: 'trending' | 'ranging' | 'volatile' | 'calm';
  userPreferences: {
    riskTolerance: number; // 0-1
    preferredTimeframes: string[];
    successfulPatterns: string[];
    avoidedPatterns: string[];
  };
  
  // AI suggestions
  suggestions: AISuggestion[];
  
  lastUpdated: number;
}

export interface AISuggestion {
  id: string;
  type: 'parameter_tweak' | 'new_rule' | 'exit_strategy' | 'risk_adjustment' | 'pattern_match';
  priority: 'high' | 'medium' | 'low';
  title: string;
  description: string;
  reasoning: string;
  confidence: number;
  originalValue?: any;
  suggestedValue?: any;
  actionable: boolean;
  createdAt: number;
}

export interface UserStrategyTemplate {
  id: string;
  name: string;
  category: 'trend_following' | 'mean_reversion' | 'breakout' | 'momentum' | 'custom';
  difficulty: 'beginner' | 'intermediate' | 'advanced';
  description: string;
  longDescription: string;
  defaultStrategy: Partial<TradingStrategy>;
  parameters: TemplateParameter[];
}

export interface TemplateParameter {
  name: string;
  type: 'number' | 'select' | 'boolean';
  default: any;
  min?: number;
  max?: number;
  step?: number;
  options?: { label: string; value: any }[];
  description: string;
}

// Pre-built strategy templates
export const STRATEGY_TEMPLATES: UserStrategyTemplate[] = [
  {
    id: 'ma_crossover',
    name: 'Moving Average Crossover',
    category: 'trend_following',
    difficulty: 'beginner',
    description: 'Enter when fast MA crosses above slow MA',
    longDescription: 'A classic trend-following strategy that generates buy signals when a faster-moving average crosses above a slower one, and sell signals when it crosses below.',
    defaultStrategy: {
      name: 'MA Crossover Strategy',
      indicators: [
        { id: 'fast_ma', type: 'ema', params: { period: 10 }, source: 'close' },
        { id: 'slow_ma', type: 'ema', params: { period: 20 }, source: 'close' }
      ],
      rules: [
        {
          id: 'entry_long',
          name: 'Fast MA crosses above Slow MA',
          conditions: [
            { id: 'c1', indicator: 'fast_ma', operator: 'crosses_above', value: 'slow_ma' }
          ],
          logic: 'AND',
          action: 'enter_long'
        },
        {
          id: 'exit_long',
          name: 'Fast MA crosses below Slow MA',
          conditions: [
            { id: 'c2', indicator: 'fast_ma', operator: 'crosses_below', value: 'slow_ma' }
          ],
          logic: 'AND',
          action: 'exit'
        }
      ],
      stopLoss: { type: 'fixed', value: 2 },
      takeProfit: { type: 'risk_reward', value: 0, riskRewardRatio: 2 }
    },
    parameters: [
      { name: 'fastPeriod', type: 'number', default: 10, min: 5, max: 50, step: 1, description: 'Fast MA period' },
      { name: 'slowPeriod', type: 'number', default: 20, min: 10, max: 200, step: 1, description: 'Slow MA period' },
      { name: 'stopLoss', type: 'number', default: 2, min: 0.5, max: 10, step: 0.5, description: 'Stop loss percentage' },
      { name: 'riskReward', type: 'number', default: 2, min: 1, max: 5, step: 0.5, description: 'Risk:Reward ratio' }
    ]
  },
  {
    id: 'rsi_mean_reversion',
    name: 'RSI Mean Reversion',
    category: 'mean_reversion',
    difficulty: 'beginner',
    description: 'Buy oversold RSI, sell overbought RSI',
    longDescription: 'A mean reversion strategy that buys assets when RSI indicates oversold conditions and sells when it reaches overbought territory.',
    defaultStrategy: {
      name: 'RSI Mean Reversion',
      indicators: [
        { id: 'rsi', type: 'rsi', params: { period: 14 }, source: 'close' }
      ],
      rules: [
        {
          id: 'entry_long',
          name: 'RSI oversold',
          conditions: [
            { id: 'c1', indicator: 'rsi', operator: '<', value: 30 }
          ],
          logic: 'AND',
          action: 'enter_long'
        },
        {
          id: 'exit_long',
          name: 'RSI neutral',
          conditions: [
            { id: 'c2', indicator: 'rsi', operator: '>', value: 50 }
          ],
          logic: 'AND',
          action: 'exit'
        }
      ],
      stopLoss: { type: 'ATR', value: 2 },
      takeProfit: { type: 'risk_reward', value: 0, riskRewardRatio: 2 }
    },
    parameters: [
      { name: 'rsiPeriod', type: 'number', default: 14, min: 7, max: 28, step: 1, description: 'RSI period' },
      { name: 'oversold', type: 'number', default: 30, min: 20, max: 40, step: 1, description: 'Oversold threshold' },
      { name: 'overbought', type: 'number', default: 70, min: 60, max: 80, step: 1, description: 'Overbought threshold' }
    ]
  },
  {
    id: 'breakout_strategy',
    name: 'Volatility Breakout',
    category: 'breakout',
    difficulty: 'intermediate',
    description: 'Trade breakouts from consolidation ranges',
    longDescription: 'Capture large moves when price breaks out of a defined consolidation range, using Bollinger Bands or Donchian channels.',
    defaultStrategy: {
      name: 'Volatility Breakout',
      indicators: [
        { id: 'bb', type: 'bollinger', params: { period: 20, stdDev: 2 }, source: 'close' },
        { id: 'atr', type: 'atr', params: { period: 14 }, source: 'high' }
      ],
      rules: [
        {
          id: 'entry_long',
          name: 'Price breaks above upper BB',
          conditions: [
            { id: 'c1', indicator: 'close', operator: '>', value: 'bb_upper' }
          ],
          logic: 'AND',
          action: 'enter_long'
        },
        {
          id: 'exit_long',
          name: 'Price returns below middle BB',
          conditions: [
            { id: 'c2', indicator: 'close', operator: '<', value: 'bb_middle' }
          ],
          logic: 'AND',
          action: 'exit'
        }
      ],
      stopLoss: { type: 'ATR', value: 1.5 },
      takeProfit: { type: 'trailing', value: 2 }
    },
    parameters: [
      { name: 'bbPeriod', type: 'number', default: 20, min: 10, max: 50, step: 1, description: 'Bollinger period' },
      { name: 'bbStdDev', type: 'number', default: 2, min: 1, max: 3, step: 0.25, description: 'Standard deviations' },
      { name: 'atrMultiplier', type: 'number', default: 1.5, min: 0.5, max: 3, step: 0.25, description: 'ATR stop multiplier' }
    ]
  },
  {
    id: 'macd_momentum',
    name: 'MACD Momentum',
    category: 'momentum',
    difficulty: 'intermediate',
    description: 'Trade with MACD histogram direction',
    longDescription: 'A momentum strategy using MACD histogram to identify trend strength and direction.',
    defaultStrategy: {
      name: 'MACD Momentum',
      indicators: [
        { id: 'macd', type: 'macd', params: { fast: 12, slow: 26, signal: 9 }, source: 'close' }
      ],
      rules: [
        {
          id: 'entry_long',
          name: 'MACD crosses above signal',
          conditions: [
            { id: 'c1', indicator: 'macd', operator: 'crosses_above', value: 'macd_signal' }
          ],
          logic: 'AND',
          action: 'enter_long'
        },
        {
          id: 'exit_long',
          name: 'MACD crosses below signal',
          conditions: [
            { id: 'c2', indicator: 'macd', operator: 'crosses_below', value: 'macd_signal' }
          ],
          logic: 'AND',
          action: 'exit'
        }
      ],
      stopLoss: { type: 'swing', value: 2 },
      takeProfit: { type: 'risk_reward', value: 0, riskRewardRatio: 2 }
    },
    parameters: [
      { name: 'fastPeriod', type: 'number', default: 12, min: 5, max: 20, step: 1, description: 'Fast EMA period' },
      { name: 'slowPeriod', type: 'number', default: 26, min: 15, max: 40, step: 1, description: 'Slow EMA period' },
      { name: 'signalPeriod', type: 'number', default: 9, min: 5, max: 15, step: 1, description: 'Signal line period' }
    ]
  }
];
