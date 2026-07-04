import React, { useState, useEffect } from 'react';
import { useTradingStore } from '../store';
import './TradingCompanyPanel.css';

interface TradingCompanyPanelProps {
  isOpen: boolean;
  onClose: () => void;
}

interface Agent {
  id: string;
  name: string;
  role: string;
  capabilities: string[];
  status: 'active' | 'idle' | 'thinking';
}

interface Trade {
  id: string;
  symbol: string;
  direction: 'long' | 'short';
  entry_price: number;
  current_price: number;
  pnl: number;
  pnl_percent: number;
  status: 'open' | 'closed';
}

interface PerformanceReport {
  company_name: string;
  capital: {
    initial: number;
    current: number;
    total_return: number;
    return_percent: number;
  };
  performance: {
    total_trades: number;
    winning_trades: number;
    losing_trades: number;
    win_rate: number;
    total_pnl: number;
  };
  positions: {
    open: number;
    details: any[];
  };
}

export const TradingCompanyPanel: React.FC<TradingCompanyPanelProps> = ({ isOpen, onClose }) => {
  const [activeTab, setActiveTab] = useState<'dashboard' | 'agents' | 'trades' | 'research'>('dashboard');
  const [agents, setAgents] = useState<Agent[]>([]);
  const [trades, setTrades] = useState<Trade[]>([]);
  const [performance, setPerformance] = useState<PerformanceReport | null>(null);
  const [analysis, setAnalysis] = useState<any>(null);
  const [isRunning, setIsRunning] = useState(false);
  const [loading, setLoading] = useState(false);

  const { selectedSymbol } = useTradingStore();

  // Initialize agents
  const fetchAgents = async () => {
    try {
      const response = await fetch('http://127.0.0.1:8765/trading-company/agents');
      if (response.ok) {
        const data = await response.json();
        setAgents(data.agents || []);
      }
    } catch (error) {
      // Use mock data if server not available
      setAgents([
        { id: 'market_analyst', name: 'Marcus', role: 'Chief Market Analyst', capabilities: ['Analyze Chart', 'Calculate Indicator', 'Detect Pattern'], status: 'active' },
        { id: 'pattern_recognition', name: 'Vera', role: 'Pattern Recognition Specialist', capabilities: ['Detect Patterns', 'Draw on Chart'], status: 'active' },
        { id: 'risk_manager', name: 'Elena', role: 'Chief Risk Officer', capabilities: ['Manage Risk', 'Monitor Portfolio'], status: 'active' },
        { id: 'signal_generator', name: 'Alex', role: 'Chief Trading Officer', capabilities: ['Generate Signal', 'Execute Trade'], status: 'idle' },
        { id: 'news_sentiment', name: 'Nina', role: 'News & Sentiment Analyst', capabilities: ['Analyze News', 'Research'], status: 'active' },
        { id: 'portfolio_manager', name: 'Sarah', role: 'Portfolio Manager', capabilities: ['Monitor Portfolio', 'Optimize Strategy'], status: 'active' },
        { id: 'researcher', name: 'David', role: 'Research Analyst', capabilities: ['Research', 'Analyze Chart'], status: 'thinking' },
      ]);
    }
  };

  const fetchPerformance = async () => {
    try {
      const response = await fetch('http://127.0.0.1:8765/trading-company/performance');
      if (response.ok) {
        const data = await response.json();
        setPerformance(data);
      }
    } catch (error) {
      // Mock performance data
      setPerformance({
        company_name: 'AI Trading Co.',
        capital: {
          initial: 100000,
          current: 105750,
          total_return: 0.0575,
          return_percent: 5.75
        },
        performance: {
          total_trades: 24,
          winning_trades: 16,
          losing_trades: 8,
          win_rate: 0.667,
          total_pnl: 5750
        },
        positions: {
          open: 2,
          details: [
            { symbol: 'AAPL', direction: 'long', shares: 100, entry_price: 175.50, current_price: 178.25, pnl: 275 },
            { symbol: 'NVDA', direction: 'long', shares: 50, entry_price: 850.00, current_price: 875.50, pnl: 1275 }
          ]
        }
      });
    }
  };

  const fetchTrades = async () => {
    try {
      const response = await fetch('http://127.0.0.1:8765/trading-company/trades');
      if (response.ok) {
        const data = await response.json();
        setTrades(data.trades || []);
      }
    } catch (error) {
      setTrades([
        { id: '1', symbol: 'AAPL', direction: 'long', entry_price: 175.50, current_price: 178.25, pnl: 275, pnl_percent: 1.57, status: 'open' },
        { id: '2', symbol: 'NVDA', direction: 'long', entry_price: 850.00, current_price: 875.50, pnl: 1275, pnl_percent: 3.0, status: 'open' },
        { id: '3', symbol: 'GOOGL', direction: 'short', entry_price: 142.00, current_price: 141.25, pnl: 75, pnl_percent: 0.53, status: 'closed' },
        { id: '4', symbol: 'MSFT', direction: 'long', entry_price: 375.00, current_price: 378.90, pnl: 390, pnl_percent: 1.04, status: 'closed' },
      ]);
    }
  };

  const analyzeSymbol = async (symbol: string) => {
    setLoading(true);
    try {
      const response = await fetch(`http://127.0.0.1:8765/trading-company/analyze/${symbol}`);
      if (response.ok) {
        const data = await response.json();
        setAnalysis(data);
      }
    } catch (error) {
      // Mock analysis
      setAnalysis({
        symbol: symbol,
        market_analysis: {
          regime: 'uptrend',
          trend: { direction: 'bullish', strength: 0.75 },
          volatility: { level: 'medium', atr_percent: 1.8 },
          momentum: { rsi: 58, signal: 'neutral' }
        },
        patterns_detected: [
          { type: 'ascending_triangle', bullish: true, confidence: 0.78 },
          { type: 'double_bottom', bullish: true, confidence: 0.72 }
        ],
        signal: {
          direction: 'long',
          confidence: 0.85,
          entry_price: 178.50,
          stop_loss: 174.00,
          take_profit: 185.00
        }
      });
    }
    setLoading(false);
  };

  const runOperations = async () => {
    setIsRunning(true);
    try {
      const response = await fetch('http://127.0.0.1:8765/trading-company/run', {
        method: 'POST'
      });
      if (response.ok) {
        const result = await response.json();
        console.log('Operations result:', result);
        fetchPerformance();
        fetchTrades();
      }
    } catch (error) {
      console.log('Running mock operations');
      // Simulate operations
      await new Promise(resolve => setTimeout(resolve, 2000));
      fetchPerformance();
    }
    setIsRunning(false);
  };

  useEffect(() => {
    if (isOpen) {
      fetchAgents();
      fetchPerformance();
      fetchTrades();
      analyzeSymbol(selectedSymbol);
    }
  }, [isOpen, selectedSymbol]);

  if (!isOpen) return null;

  const getAgentIcon = (role: string) => {
    if (role.includes('Market')) return '📊';
    if (role.includes('Pattern')) return '🔍';
    if (role.includes('Risk')) return '🛡️';
    if (role.includes('Trading')) return '⚡';
    if (role.includes('News')) return '📰';
    if (role.includes('Portfolio')) return '💼';
    if (role.includes('Research')) return '🔬';
    return '🤖';
  };

  return (
    <div className="company-overlay" onClick={onClose}>
      <div className="company-panel" onClick={e => e.stopPropagation()}>
        <div className="company-header">
          <div className="company-title">
            <span className="company-icon">🏢</span>
            <div>
              <h2>AI Trading Company</h2>
              <p>Multi-Agent Autonomous Trading System</p>
            </div>
          </div>
          <div className="header-actions">
            <button 
              className={`run-btn ${isRunning ? 'running' : ''}`}
              onClick={runOperations}
              disabled={isRunning}
            >
              {isRunning ? '⏳ Running...' : '▶️ Run Operations'}
            </button>
            <button className="btn-close" onClick={onClose}>✕</button>
          </div>
        </div>

        <div className="company-stats">
          <div className="stat-card">
            <span className="stat-label">Total Return</span>
            <span className={`stat-value ${(performance?.capital?.total_return || 0) >= 0 ? 'positive' : 'negative'}`}>
              {(performance?.capital?.return_percent || 0) >= 0 ? '+' : ''}
              {(performance?.capital?.return_percent || 0).toFixed(2)}%
            </span>
          </div>
          <div className="stat-card">
            <span className="stat-label">Win Rate</span>
            <span className="stat-value">
              {((performance?.performance?.win_rate || 0) * 100).toFixed(0)}%
            </span>
          </div>
          <div className="stat-card">
            <span className="stat-label">Open Positions</span>
            <span className="stat-value">
              {performance?.positions?.open || 0}
            </span>
          </div>
          <div className="stat-card">
            <span className="stat-label">Total P&L</span>
            <span className={`stat-value ${(performance?.performance?.total_pnl || 0) >= 0 ? 'positive' : 'negative'}`}>
              ${(performance?.performance?.total_pnl || 0).toLocaleString()}
            </span>
          </div>
        </div>

        <div className="company-tabs">
          <button 
            className={`tab ${activeTab === 'dashboard' ? 'active' : ''}`}
            onClick={() => setActiveTab('dashboard')}
          >
            📊 Dashboard
          </button>
          <button 
            className={`tab ${activeTab === 'agents' ? 'active' : ''}`}
            onClick={() => setActiveTab('agents')}
          >
            🤖 Agents
          </button>
          <button 
            className={`tab ${activeTab === 'trades' ? 'active' : ''}`}
            onClick={() => setActiveTab('trades')}
          >
            📈 Trades
          </button>
          <button 
            className={`tab ${activeTab === 'research' ? 'active' : ''}`}
            onClick={() => setActiveTab('research')}
          >
            🔬 Research
          </button>
        </div>

        <div className="company-content">
          {activeTab === 'dashboard' && (
            <div className="dashboard-tab">
              <div className="analysis-section">
                <h3>📊 Current Analysis: {selectedSymbol}</h3>
                {loading ? (
                  <div className="loading">Analyzing...</div>
                ) : analysis ? (
                  <div className="analysis-grid">
                    <div className="analysis-card">
                      <h4>Market Regime</h4>
                      <div className="regime-badge" data-regime={analysis.market_analysis?.regime}>
                        {analysis.market_analysis?.regime?.toUpperCase()}
                      </div>
                      <p>Trend: {analysis.market_analysis?.trend?.direction} ({analysis.market_analysis?.trend?.strength})</p>
                      <p>Volatility: {analysis.market_analysis?.volatility?.level}</p>
                    </div>
                    
                    <div className="analysis-card">
                      <h4>🎯 Patterns Detected</h4>
                      {analysis.patterns_detected?.map((pattern: any, idx: number) => (
                        <div key={idx} className="pattern-item">
                          <span className="pattern-name">{pattern.type}</span>
                          <span className={`pattern-confidence ${pattern.bullish ? 'bullish' : 'bearish'}`}>
                            {(pattern.confidence * 100).toFixed(0)}%
                          </span>
                        </div>
                      ))}
                      {!analysis.patterns_detected?.length && <p>No patterns detected</p>}
                    </div>
                    
                    <div className="analysis-card signal-card">
                      <h4>⚡ Trading Signal</h4>
                      {analysis.signal ? (
                        <>
                          <div className={`signal-direction ${analysis.signal.direction}`}>
                            {analysis.signal.direction.toUpperCase()}
                          </div>
                          <div className="signal-details">
                            <p>Entry: ${analysis.signal.entry_price}</p>
                            <p>Stop: ${analysis.signal.stop_loss}</p>
                            <p>Target: ${analysis.signal.take_profit}</p>
                          </div>
                          <div className="confidence-bar">
                            <div 
                              className="confidence-fill"
                              style={{ width: `${analysis.signal.confidence * 100}%` }}
                            />
                            <span>{(analysis.signal.confidence * 100).toFixed(0)}% confidence</span>
                          </div>
                        </>
                      ) : (
                        <p>No signal generated</p>
                      )}
                    </div>
                    
                    <div className="analysis-card">
                      <h4>📊 Momentum</h4>
                      <div className="momentum-gauge">
                        <div 
                          className="gauge-fill"
                          style={{ width: `${(analysis.market_analysis?.momentum?.rsi || 50)}%` }}
                        />
                      </div>
                      <p>RSI: {analysis.market_analysis?.momentum?.rsi?.toFixed(1)}</p>
                      <p>Signal: {analysis.market_analysis?.momentum?.signal}</p>
                    </div>
                  </div>
                ) : null}
              </div>
            </div>
          )}

          {activeTab === 'agents' && (
            <div className="agents-tab">
              <h3>🤖 Our Trading Team</h3>
              <p className="team-description">
                Meet our AI agents - each specialized in different aspects of trading.
                They work together autonomously to find and execute profitable trades.
              </p>
              <div className="agents-grid">
                {agents.map(agent => (
                  <div key={agent.id} className="agent-card">
                    <div className="agent-header">
                      <span className="agent-icon">{getAgentIcon(agent.role)}</span>
                      <div className="agent-info">
                        <h4>{agent.name}</h4>
                        <p className="agent-role">{agent.role}</p>
                      </div>
                      <span className={`status-dot ${agent.status}`} />
                    </div>
                    <div className="agent-capabilities">
                      {agent.capabilities.map((cap, idx) => (
                        <span key={idx} className="capability-tag">{cap}</span>
                      ))}
                    </div>
                  </div>
                ))}
              </div>
              
              <div className="collaboration-section">
                <h4>🔄 Agent Collaboration</h4>
                <div className="flow-diagram">
                  <div className="flow-step">📊 Marcus Analyzes Market</div>
                  <div className="flow-arrow">→</div>
                  <div className="flow-step">🔍 Vera Finds Patterns</div>
                  <div className="flow-arrow">→</div>
                  <div className="flow-step">🛡️ Elena Calculates Risk</div>
                  <div className="flow-arrow">→</div>
                  <div className="flow-step">⚡ Alex Generates Signal</div>
                  <div className="flow-arrow">→</div>
                  <div className="flow-step">💼 Sarah Manages Portfolio</div>
                </div>
              </div>
            </div>
          )}

          {activeTab === 'trades' && (
            <div className="trades-tab">
              <h3>📈 Trading History</h3>
              <div className="trades-list">
                {trades.map(trade => (
                  <div key={trade.id} className={`trade-card ${trade.status}`}>
                    <div className="trade-header">
                      <span className="trade-symbol">{trade.symbol}</span>
                      <span className={`trade-direction ${trade.direction}`}>
                        {trade.direction.toUpperCase()}
                      </span>
                      <span className={`trade-status ${trade.status}`}>
                        {trade.status}
                      </span>
                    </div>
                    <div className="trade-details">
                      <div className="detail">
                        <span>Entry</span>
                        <span>${trade.entry_price.toFixed(2)}</span>
                      </div>
                      <div className="detail">
                        <span>Current</span>
                        <span>${trade.current_price.toFixed(2)}</span>
                      </div>
                      <div className="detail">
                        <span>P&L</span>
                        <span className={trade.pnl >= 0 ? 'positive' : 'negative'}>
                          ${trade.pnl.toFixed(2)} ({trade.pnl_percent.toFixed(2)}%)
                        </span>
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}

          {activeTab === 'research' && (
            <div className="research-tab">
              <h3>🔬 Market Research</h3>
              <div className="research-actions">
                <button 
                  className="research-btn"
                  onClick={() => analyzeSymbol(selectedSymbol)}
                >
                  🔄 Re-analyze {selectedSymbol}
                </button>
                <button className="research-btn">
                  📊 Generate Market Report
                </button>
                <button className="research-btn">
                  🎯 Find Opportunities
                </button>
              </div>
              
              <div className="ai-tools-section">
                <h4>🛠️ Available AI Tools</h4>
                <div className="tools-grid">
                  <div className="tool-card">
                    <span className="tool-icon">📈</span>
                    <h5>Chart Analysis</h5>
                    <p>Analyze price action, trends, and patterns</p>
                  </div>
                  <div className="tool-card">
                    <span className="tool-icon">📊</span>
                    <h5>Indicator Calculator</h5>
                    <p>SMA, EMA, RSI, MACD, Bollinger, ATR</p>
                  </div>
                  <div className="tool-card">
                    <span className="tool-icon">🔍</span>
                    <h5>Pattern Scanner</h5>
                    <p>Detect 15+ chart patterns automatically</p>
                  </div>
                  <div className="tool-card">
                    <span className="tool-icon">📰</span>
                    <h5>Sentiment Analysis</h5>
                    <p>Analyze news and social media sentiment</p>
                  </div>
                  <div className="tool-card">
                    <span className="tool-icon">🧬</span>
                    <h5>Strategy Optimizer</h5>
                    <p>Genetic algorithm parameter tuning</p>
                  </div>
                  <div className="tool-card">
                    <span className="tool-icon">📋</span>
                    <h5>Backtesting</h5>
                    <p>Test strategies on historical data</p>
                  </div>
                </div>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};
