// WebSocket message types
export interface BarData {
  time: number;
  open: number;
  high: number;
  low: number;
  close: number;
  volume: number;
}

export interface PatternPoint {
  time: number;
  price: number;
  type: 'swing_high' | 'swing_low' | 'breakout';
}

export interface Pattern {
  id: string;
  type: 'head_and_shoulders' | 'inverse_head_and_shoulders' | 'double_top' | 'double_bottom' | 
        'ascending_triangle' | 'descending_triangle' | 'symmetric_triangle' | 'rising_wedge' | 
        'falling_wedge' | 'trendline' | 'channel';
  symbol: string;
  points: PatternPoint[];
  breakoutPrice?: number;
  breakoutTime?: number;
  confidence: number;
  status: 'forming' | 'confirmed' | 'invalidated';
}

export interface FibonacciLevels {
  symbol: string;
  trend: 'up' | 'down';
  start: { time: number; price: number };
  end: { time: number; price: number };
  levels: { level: number; price: number }[];
}

export interface IndicatorData {
  id: string;
  name: string;
  symbol: string;
  type: 'overlay' | 'separate_pane';
  data: { time: number; value: number }[];
  color: string;
}

export interface NewsArticle {
  id: string;
  title: string;
  source: string;
  url: string;
  publishedAt: string;
  sentiment: {
    positive: number;
    negative: number;
    neutral: number;
    score: number;
  };
}

export interface SentimentData {
  symbol: string;
  score: number;
  trend: 'bullish' | 'bearish' | 'neutral';
  headlines: NewsArticle[];
  lastUpdated: number;
}

export interface SymbolInfo {
  symbol: string;
  name: string;
  type: 'stock' | 'crypto' | 'forex' | 'index';
  exchange: string;
  currency?: string;
}

export interface WatchlistItem {
  symbol: string;
  name: string;
  price: number;
  change: number;
  changePercent: number;
  volume: number;
  high24h: number;
  low24h: number;
}

export interface AppSettings {
  ai_patterns_enabled: boolean;
  ai_indicators_enabled: boolean;
  sentiment_enabled: boolean;
  selected_symbol: string;
  selected_interval: string;
}

// WebSocket message union type
export type WSMessage =
  | { type: 'bar'; symbol: string; data: BarData }
  | { type: 'pattern'; symbol: string; pattern: Pattern }
  | { type: 'pattern_removed'; patternId: string }
  | { type: 'fib'; data: FibonacciLevels }
  | { type: 'fib_removed'; symbol: string }
  | { type: 'indicator'; indicator: IndicatorData }
  | { type: 'indicator_removed'; indicatorId: string }
  | { type: 'sentiment'; sentiment: SentimentData }
  | { type: 'history'; symbol: string; bars: BarData[] }
  | { type: 'symbol_info'; symbol: string; info: SymbolInfo }
  | { type: 'connection_status'; connected: boolean }
  | { type: 'error'; message: string };

// Subscription request
export interface SubscribeRequest {
  action: 'subscribe' | 'unsubscribe';
  symbols?: string[];
  types?: ('bars' | 'patterns' | 'fib' | 'indicators' | 'sentiment')[];
}

// Chart intervals
export type Interval = '1' | '5' | '15' | '30' | '60' | 'D' | 'W' | 'M';
