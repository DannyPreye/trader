import { create } from 'zustand';
import type { 
  AppSettings, 
  WatchlistItem, 
  Pattern, 
  IndicatorData, 
  SentimentData,
  BarData,
  FibonacciLevels 
} from '../types';
import type { TradingStrategy } from '../types/strategy';

interface StrategyAdvice {
  id: string;
  type: string;
  priority: string;
  title: string;
  description: string;
  current_value: any;
  suggested_value: any;
  confidence: number;
  reasoning: string;
  expected_impact: string;
}

interface TradingState {
  // App state
  settings: AppSettings;
  setSettings: (settings: AppSettings) => void;
  updateSetting: <K extends keyof AppSettings>(key: K, value: AppSettings[K]) => void;
  
  // Connection state
  connected: boolean;
  setConnected: (connected: boolean) => void;
  
  // Watchlist
  watchlist: WatchlistItem[];
  setWatchlist: (watchlist: WatchlistItem[]) => void;
  selectedSymbol: string;
  setSelectedSymbol: (symbol: string) => void;
  
  // Current symbol data
  currentPrice: number;
  setCurrentPrice: (price: number) => void;
  dailyHigh: number;
  setDailyHigh: (high: number) => void;
  dailyLow: number;
  setDailyLow: (low: number) => void;
  
  // Chart data
  bars: Record<string, BarData[]>;
  addBar: (symbol: string, bar: BarData) => void;
  setBars: (symbol: string, bars: BarData[]) => void;
  
  // AI Patterns
  patterns: Pattern[];
  addPattern: (pattern: Pattern) => void;
  removePattern: (patternId: string) => void;
  updatePattern: (pattern: Pattern) => void;
  clearPatterns: () => void;
  
  // Fibonacci
  fibLevels: FibonacciLevels | null;
  setFibLevels: (levels: FibonacciLevels | null) => void;
  
  // AI Indicators
  indicators: IndicatorData[];
  addIndicator: (indicator: IndicatorData) => void;
  removeIndicator: (indicatorId: string) => void;
  clearIndicators: () => void;
  
  // Sentiment
  sentiment: Record<string, SentimentData>;
  setSentiment: (symbol: string, sentiment: SentimentData) => void;
  
  // UI state
  sidebarCollapsed: boolean;
  setSidebarCollapsed: (collapsed: boolean) => void;
  newsPanelOpen: boolean;
  setNewsPanelOpen: (open: boolean) => void;
  
  // Strategy Builder
  strategyBuilderOpen: boolean;
  setStrategyBuilderOpen: (open: boolean) => void;
  activeStrategies: TradingStrategy[];
  addStrategy: (strategy: TradingStrategy) => void;
  removeStrategy: (strategyId: string) => void;
  activeStrategyId: string | null;
  setActiveStrategyId: (id: string | null) => void;
  
  // Backtest results
  backtestResults: Record<string, any>;
  setBacktestResult: (strategyId: string, result: any) => void;
  
  // AI Insights
  aiInsights: StrategyAdvice[];
  setAiInsights: (insights: StrategyAdvice[]) => void;
  
  // Trading signals
  activeSignals: any[];
  setActiveSignals: (signals: any[]) => void;
}

export const useTradingStore = create<TradingState>((set) => ({
  // App state
  settings: {
    ai_patterns_enabled: true,
    ai_indicators_enabled: true,
    sentiment_enabled: true,
    selected_symbol: 'AAPL',
    selected_interval: '1',
  },
  setSettings: (settings) => set({ settings }),
  updateSetting: (key, value) => set((state) => ({
    settings: { ...state.settings, [key]: value }
  })),
  
  // Connection state
  connected: false,
  setConnected: (connected) => set({ connected }),
  
  // Watchlist
  watchlist: [
    { symbol: 'AAPL', name: 'Apple Inc.', price: 178.50, change: 2.35, changePercent: 1.33, volume: 52000000, high24h: 180.20, low24h: 175.80 },
    { symbol: 'GOOGL', name: 'Alphabet Inc.', price: 141.25, change: -0.85, changePercent: -0.60, volume: 28000000, high24h: 143.10, low24h: 140.50 },
    { symbol: 'MSFT', name: 'Microsoft Corp.', price: 378.90, change: 4.20, changePercent: 1.12, volume: 22000000, high24h: 380.50, low24h: 373.20 },
    { symbol: 'AMZN', name: 'Amazon.com Inc.', price: 178.25, change: 1.75, changePercent: 0.99, volume: 45000000, high24h: 179.80, low24h: 175.40 },
    { symbol: 'NVDA', name: 'NVIDIA Corp.', price: 875.50, change: 15.30, changePercent: 1.78, volume: 38000000, high24h: 882.00, low24h: 858.20 },
    { symbol: 'TSLA', name: 'Tesla Inc.', price: 248.75, change: -3.25, changePercent: -1.29, volume: 95000000, high24h: 255.40, low24h: 246.80 },
    { symbol: 'BTC-USD', name: 'Bitcoin USD', price: 67450.00, change: 1250.00, changePercent: 1.89, volume: 28000000000, high24h: 68200.00, low24h: 65800.00 },
    { symbol: 'ETH-USD', name: 'Ethereum USD', price: 3450.00, change: 85.00, changePercent: 2.52, volume: 15200000000, high24h: 3520.00, low24h: 3340.00 },
  ],
  setWatchlist: (watchlist) => set({ watchlist }),
  selectedSymbol: 'AAPL',
  setSelectedSymbol: (selectedSymbol) => set({ selectedSymbol }),
  
  // Current symbol data
  currentPrice: 178.50,
  setCurrentPrice: (currentPrice) => set({ currentPrice }),
  dailyHigh: 180.20,
  setDailyHigh: (dailyHigh) => set({ dailyHigh }),
  dailyLow: 175.80,
  setDailyLow: (dailyLow) => set({ dailyLow }),
  
  // Chart data
  bars: {},
  addBar: (symbol, bar) => set((state) => {
    const symbolBars = state.bars[symbol] || [];
    const lastBar = symbolBars[symbolBars.length - 1];
    
    // Update existing bar or add new
    if (lastBar && lastBar.time === bar.time) {
      const newBars = [...symbolBars];
      newBars[newBars.length - 1] = bar;
      return { bars: { ...state.bars, [symbol]: newBars } };
    }
    
    return { 
      bars: { 
        ...state.bars, 
        [symbol]: [...symbolBars, bar].slice(-500) // Keep last 500 bars
      } 
    };
  }),
  setBars: (symbol, bars) => set((state) => ({
    bars: { ...state.bars, [symbol]: bars }
  })),
  
  // AI Patterns
  patterns: [],
  addPattern: (pattern) => set((state) => ({
    patterns: [...state.patterns.filter(p => p.id !== pattern.id), pattern]
  })),
  removePattern: (patternId) => set((state) => ({
    patterns: state.patterns.filter(p => p.id !== patternId)
  })),
  updatePattern: (pattern) => set((state) => ({
    patterns: state.patterns.map(p => p.id === pattern.id ? pattern : p)
  })),
  clearPatterns: () => set({ patterns: [] }),
  
  // Fibonacci
  fibLevels: null,
  setFibLevels: (fibLevels) => set({ fibLevels }),
  
  // AI Indicators
  indicators: [],
  addIndicator: (indicator) => set((state) => ({
    indicators: [...state.indicators.filter(i => i.id !== indicator.id), indicator]
  })),
  removeIndicator: (indicatorId) => set((state) => ({
    indicators: state.indicators.filter(i => i.id !== indicatorId)
  })),
  clearIndicators: () => set({ indicators: [] }),
  
  // Sentiment
  sentiment: {},
  setSentiment: (symbol, sentiment) => set((state) => ({
    sentiment: { ...state.sentiment, [symbol]: sentiment }
  })),
  
  // UI state
  sidebarCollapsed: false,
  setSidebarCollapsed: (sidebarCollapsed) => set({ sidebarCollapsed }),
  newsPanelOpen: true,
  setNewsPanelOpen: (newsPanelOpen) => set({ newsPanelOpen }),
  
  // Strategy Builder
  strategyBuilderOpen: false,
  setStrategyBuilderOpen: (strategyBuilderOpen) => set({ strategyBuilderOpen }),
  activeStrategies: [],
  addStrategy: (strategy) => set((state) => ({
    activeStrategies: [...state.activeStrategies.filter(s => s.id !== strategy.id), strategy]
  })),
  removeStrategy: (strategyId) => set((state) => ({
    activeStrategies: state.activeStrategies.filter(s => s.id !== strategyId)
  })),
  activeStrategyId: null,
  setActiveStrategyId: (activeStrategyId) => set({ activeStrategyId }),
  
  // Backtest results
  backtestResults: {},
  setBacktestResult: (strategyId, result) => set((state) => ({
    backtestResults: { ...state.backtestResults, [strategyId]: result }
  })),
  
  // AI Insights
  aiInsights: [],
  setAiInsights: (aiInsights) => set({ aiInsights }),
  
  // Trading signals
  activeSignals: [],
  setActiveSignals: (activeSignals) => set({ activeSignals }),
}));
