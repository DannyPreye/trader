import React, { useState, useEffect } from 'react';
import { useTradingStore } from '../store';
import './AILearningPanel.css';

interface AILearningPanelProps {
  isOpen: boolean;
  onClose: () => void;
}

interface LearnedPattern {
  id: string;
  name: string;
  category: string;
  success_rate: number;
  avg_return: number;
  sample_count: number;
}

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

interface MarketState {
  regime: string;
  trend_strength: number;
  volatility: number;
  volume_profile: string;
  momentum: number;
  sentiment: number;
}

export const AILearningPanel: React.FC<AILearningPanelProps> = ({ isOpen, onClose }) => {
  const [activeTab, setActiveTab] = useState<'signals' | 'patterns' | 'advice' | 'performance'>('signals');
  const [patterns, setPatterns] = useState<LearnedPattern[]>([]);
  const [advice, setAdvice] = useState<StrategyAdvice[]>([]);
  const [marketState, setMarketState] = useState<MarketState | null>(null);
  const [currentSignal, setCurrentSignal] = useState<any>(null);
  const [loading, setLoading] = useState(false);
  const [evolutionProgress, setEvolutionProgress] = useState(0);
  
  const { selectedSymbol, activeStrategyId } = useTradingStore();

  // Fetch AI data
  useEffect(() => {
    if (isOpen) {
      fetchMarketState();
      fetchPatterns();
      fetchSignal();
    }
  }, [isOpen, selectedSymbol]);

  const fetchMarketState = async () => {
    try {
      const response = await fetch(`http://127.0.0.1:8765/ai/market-state?symbol=${selectedSymbol}`);
      if (response.ok) {
        const data = await response.json();
        setMarketState(data);
      }
    } catch (error) {
      console.log('Could not fetch market state');
    }
  };

  const fetchPatterns = async () => {
    try {
      const response = await fetch('http://127.0.0.1:8765/ai/patterns');
      if (response.ok) {
        const data = await response.json();
        setPatterns(data.patterns || []);
      }
    } catch (error) {
      console.log('Could not fetch patterns');
    }
  };

  const fetchSignal = async () => {
    try {
      const response = await fetch(`http://127.0.0.1:8765/ai/signal?symbol=${selectedSymbol}`);
      if (response.ok) {
        const data = await response.json();
        setCurrentSignal(data);
      }
    } catch (error) {
      console.log('Could not fetch signal');
    }
  };

  const fetchAdvice = async () => {
    if (!activeStrategyId) return;
    
    setLoading(true);
    try {
      const response = await fetch(
        `http://127.0.0.1:8765/ai/advice/${activeStrategyId}?symbol=${selectedSymbol}`
      );
      if (response.ok) {
        const data = await response.json();
        setAdvice(data.advice || []);
      }
    } catch (error) {
      console.log('Could not fetch advice');
    }
    setLoading(false);
  };

  const optimizeStrategy = async () => {
    if (!activeStrategyId) return;
    
    setLoading(true);
    setEvolutionProgress(0);
    
    // Simulate evolution progress
    const interval = setInterval(() => {
      setEvolutionProgress(prev => Math.min(prev + 10, 90));
    }, 200);
    
    try {
      await fetch(`http://127.0.0.1:8765/ai/optimize/${activeStrategyId}?symbol=${selectedSymbol}`);
      setEvolutionProgress(100);
      setTimeout(() => setEvolutionProgress(0), 1000);
    } catch (error) {
      console.log('Optimization failed');
    }
    
    clearInterval(interval);
    setLoading(false);
  };

  const recordTrade = async (outcome: 'win' | 'loss') => {
    try {
      await fetch('http://127.0.0.1:8765/ai/learn', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          symbol: selectedSymbol,
          action: currentSignal?.action || 'hold',
          outcome: outcome === 'win' ? 1 : -1,
          market_state: marketState
        })
      });
      fetchPatterns();
    } catch (error) {
      console.log('Could not record trade');
    }
  };

  if (!isOpen) return null;

  const getRegimeColor = (regime: string) => {
    switch (regime) {
      case 'trending': return '#00ff88';
      case 'ranging': return '#ffe66d';
      case 'volatile': return '#ff6b6b';
      case 'calm': return '#00d9ff';
      default: return '#8b8b9e';
    }
  };

  const getActionColor = (action: string) => {
    switch (action) {
      case 'enter_long': return '#00ff88';
      case 'enter_short': return '#ff6b6b';
      case 'exit': return '#ffe66d';
      default: return '#8b8b9e';
    }
  };

  return (
    <div className="ai-panel-overlay" onClick={onClose}>
      <div className="ai-panel" onClick={e => e.stopPropagation()}>
        <div className="ai-panel-header">
          <div className="ai-title">
            <span className="ai-icon">🤖</span>
            <h2>AI Trading Intelligence</h2>
          </div>
          <div className="header-actions">
            {activeStrategyId && (
              <button 
                className="btn-optimize"
                onClick={optimizeStrategy}
                disabled={loading}
              >
                {loading ? '⏳ Optimizing...' : '🧬 Evolve Strategy'}
              </button>
            )}
            <button className="btn-close" onClick={onClose}>✕</button>
          </div>
        </div>

        {evolutionProgress > 0 && (
          <div className="evolution-progress">
            <div className="progress-bar" style={{ width: `${evolutionProgress}%` }} />
            <span>Genetic Optimization: {evolutionProgress}%</span>
          </div>
        )}

        <div className="market-state-banner">
          {marketState && (
            <>
              <div className="state-item">
                <span className="state-label">Market Regime</span>
                <span 
                  className="state-value regime"
                  style={{ color: getRegimeColor(marketState.regime) }}
                >
                  {marketState.regime.toUpperCase()}
                </span>
              </div>
              <div className="state-item">
                <span className="state-label">Trend</span>
                <span className="state-value">
                  {marketState.trend_strength > 0 ? '📈' : marketState.trend_strength < 0 ? '📉' : '➡️'}
                  {(marketState.trend_strength * 100).toFixed(1)}%
                </span>
              </div>
              <div className="state-item">
                <span className="state-label">Volatility</span>
                <span className="state-value">{(marketState.volatility * 100).toFixed(1)}%</span>
              </div>
              <div className="state-item">
                <span className="state-label">Volume</span>
                <span className="state-value">{marketState.volume_profile}</span>
              </div>
            </>
          )}
        </div>

        <div className="ai-tabs">
          <button 
            className={`ai-tab ${activeTab === 'signals' ? 'active' : ''}`}
            onClick={() => setActiveTab('signals')}
          >
            ⚡ Live Signals
          </button>
          <button 
            className={`ai-tab ${activeTab === 'patterns' ? 'active' : ''}`}
            onClick={() => setActiveTab('patterns')}
          >
            🎯 Learned Patterns
          </button>
          <button 
            className={`ai-tab ${activeTab === 'advice' ? 'active' : ''}`}
            onClick={() => { setActiveTab('advice'); fetchAdvice(); }}
          >
            💡 AI Advice
          </button>
          <button 
            className={`ai-tab ${activeTab === 'performance' ? 'active' : ''}`}
            onClick={() => setActiveTab('performance')}
          >
            📊 Learning Progress
          </button>
        </div>

        <div className="ai-content">
          {activeTab === 'signals' && (
            <div className="signals-tab">
              <div className="current-signal">
                <h3>Current Signal</h3>
                {currentSignal ? (
                  <div className="signal-card">
                    <div className="signal-header">
                      <span 
                        className="action-badge"
                        style={{ background: getActionColor(currentSignal.action) + '22', color: getActionColor(currentSignal.action) }}
                      >
                        {currentSignal.action.replace('_', ' ').toUpperCase()}
                      </span>
                      <span className="confidence">
                        Confidence: {(currentSignal.confidence * 100).toFixed(0)}%
                      </span>
                    </div>
                    
                    <div className="signal-details">
                      <div className="detail-row">
                        <span>Position Size:</span>
                        <span>{(currentSignal.position_size * 100).toFixed(0)}%</span>
                      </div>
                      <div className="detail-row">
                        <span>Pattern Prediction:</span>
                        <span className={currentSignal.pattern_prediction > 0 ? 'positive' : currentSignal.pattern_prediction < 0 ? 'negative' : ''}>
                          {currentSignal.pattern_prediction > 0 ? '+' : ''}{(currentSignal.pattern_prediction * 100).toFixed(1)}%
                        </span>
                      </div>
                    </div>

                    <div className="signal-actions">
                      <button 
                        className="btn-win"
                        onClick={() => recordTrade('win')}
                      >
                        ✅ Won Trade
                      </button>
                      <button 
                        className="btn-loss"
                        onClick={() => recordTrade('loss')}
                      >
                        ❌ Lost Trade
                      </button>
                    </div>
                  </div>
                ) : (
                  <p className="no-signal">Analyzing market data...</p>
                )}
              </div>

              <div className="regime-indicator">
                <h4>Market Regime Analysis</h4>
                <div className="regime-explanation">
                  {marketState?.regime === 'trending' && (
                    <p>📈 Strong trend detected. Momentum strategies tend to work well.</p>
                  )}
                  {marketState?.regime === 'ranging' && (
                    <p>📊 Price oscillating in a range. Mean reversion strategies may work.</p>
                  )}
                  {marketState?.regime === 'volatile' && (
                    <p>⚠️ High volatility detected. Consider wider stops and smaller positions.</p>
                  )}
                  {marketState?.regime === 'calm' && (
                    <p>😌 Low volatility. Good for range-bound strategies with tight stops.</p>
                  )}
                </div>
              </div>
            </div>
          )}

          {activeTab === 'patterns' && (
            <div className="patterns-tab">
              <h3>📚 Learned Patterns</h3>
              <p className="pattern-description">
                The AI has learned {patterns.length} patterns from your trading history. 
                These patterns help predict future price movements.
              </p>
              
              <div className="patterns-grid">
                {patterns.length === 0 && (
                  <div className="no-patterns">
                    <span className="empty-icon">🧠</span>
                    <p>No patterns learned yet. Start trading to build pattern knowledge!</p>
                    <span className="hint">Win or lose trades will help the AI learn</span>
                  </div>
                )}
                
                {patterns.map(pattern => (
                  <div key={pattern.id} className="pattern-card">
                    <div className="pattern-header">
                      <span className="pattern-name">{pattern.name}</span>
                      <span className="pattern-count">{pattern.sample_count} trades</span>
                    </div>
                    <div className="pattern-category">{pattern.category.replace('_', ' ')}</div>
                    <div className="pattern-stats">
                      <div className="stat">
                        <span className="stat-label">Success Rate</span>
                        <span 
                          className="stat-value"
                          style={{ color: pattern.success_rate > 0.5 ? '#00ff88' : '#ff6b6b' }}
                        >
                          {(pattern.success_rate * 100).toFixed(0)}%
                        </span>
                      </div>
                      <div className="stat">
                        <span className="stat-label">Avg Return</span>
                        <span 
                          className="stat-value"
                          style={{ color: pattern.avg_return > 0 ? '#00ff88' : '#ff6b6b' }}
                        >
                          {pattern.avg_return > 0 ? '+' : ''}{(pattern.avg_return * 100).toFixed(1)}%
                        </span>
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}

          {activeTab === 'advice' && (
            <div className="advice-tab">
              <h3>💡 AI Strategy Advice</h3>
              
              {!activeStrategyId && (
                <div className="no-strategy">
                  <p>Select a strategy to get AI-powered advice for improvement.</p>
                </div>
              )}
              
              {loading && <div className="loading">Analyzing your strategy...</div>}
              
              {advice.length === 0 && !loading && activeStrategyId && (
                <div className="no-advice">
                  <p>Run a backtest first to get AI recommendations.</p>
                </div>
              )}
              
              <div className="advice-list">
                {advice.map(item => (
                  <div key={item.id} className={`advice-card priority-${item.priority}`}>
                    <div className="advice-header">
                      <span className={`priority-badge ${item.priority}`}>{item.priority}</span>
                      <span className="advice-type">{item.type.replace('_', ' ')}</span>
                    </div>
                    <h4>{item.title}</h4>
                    <p className="advice-description">{item.description}</p>
                    <div className="advice-values">
                      <span className="current">Current: {item.current_value}</span>
                      <span className="arrow">→</span>
                      <span className="suggested">Suggested: {item.suggested_value}</span>
                    </div>
                    <div className="confidence-bar">
                      <div 
                        className="confidence-fill"
                        style={{ width: `${item.confidence * 100}%` }}
                      />
                      <span>{(item.confidence * 100).toFixed(0)}% confidence</span>
                    </div>
                    <p className="reasoning">{item.reasoning}</p>
                    <button className="btn-apply">
                      Apply Suggestion
                    </button>
                  </div>
                ))}
              </div>
            </div>
          )}

          {activeTab === 'performance' && (
            <div className="performance-tab">
              <h3>📈 AI Learning Progress</h3>
              
              <div className="learning-stats">
                <div className="stat-card">
                  <span className="stat-icon">🧠</span>
                  <span className="stat-number">{patterns.length}</span>
                  <span className="stat-label">Patterns Learned</span>
                </div>
                <div className="stat-card">
                  <span className="stat-icon">⚡</span>
                  <span className="stat-number">
                    {patterns.length > 0 
                      ? `${(patterns.reduce((acc, p) => acc + p.success_rate, 0) / patterns.length * 100).toFixed(0)}%`
                      : '0%'}
                  </span>
                  <span className="stat-label">Avg Success</span>
                </div>
                <div className="stat-card">
                  <span className="stat-icon">📊</span>
                  <span className="stat-number">
                    {patterns.reduce((acc, p) => acc + p.sample_count, 0)}
                  </span>
                  <span className="stat-label">Total Samples</span>
                </div>
              </div>

              <div className="learning-methods">
                <h4>AI Learning Methods</h4>
                <div className="method-list">
                  <div className="method-item">
                    <span className="method-icon">🧬</span>
                    <div>
                      <strong>Genetic Algorithm</strong>
                      <p>Evolves strategy parameters through selection, crossover, and mutation</p>
                    </div>
                  </div>
                  <div className="method-item">
                    <span className="method-icon">🎯</span>
                    <div>
                      <strong>Pattern Recognition</strong>
                      <p>Learns from historical price patterns and their outcomes</p>
                    </div>
                  </div>
                  <div className="method-item">
                    <span className="method-icon">⚡</span>
                    <div>
                      <strong>Reinforcement Learning</strong>
                      <p>Adapts to market conditions using Q-learning</p>
                    </div>
                  </div>
                  <div className="method-item">
                    <span className="method-icon">📈</span>
                    <div>
                      <strong>Performance Analysis</strong>
                      <p>Continuously analyzes trade outcomes to improve strategy</p>
                    </div>
                  </div>
                </div>
              </div>

              <div className="export-knowledge">
                <h4>Knowledge Management</h4>
                <div className="export-actions">
                  <button className="btn-export">
                    📥 Export Learned Patterns
                  </button>
                  <button className="btn-import">
                    📤 Import Patterns
                  </button>
                </div>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};
