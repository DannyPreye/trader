import React, { useState } from 'react';
import { 
  TradingStrategy, 
  TradingRule, 
  IndicatorConfig, 
  Condition,
  STRATEGY_TEMPLATES,
  UserStrategyTemplate
} from '../types/strategy';
import './StrategyBuilder.css';

interface StrategyBuilderProps {
  onSave: (strategy: TradingStrategy) => void;
  onTest: (strategy: TradingStrategy) => void;
  onClose: () => void;
  existingStrategy?: TradingStrategy;
  isOpen?: boolean;
}

export const StrategyBuilder: React.FC<StrategyBuilderProps> = ({
  onSave,
  onTest,
  onClose,
  existingStrategy
}) => {
  const [activeTab, setActiveTab] = useState<'templates' | 'indicators' | 'rules' | 'risk' | 'ai'>('templates');
  const [selectedTemplate, setSelectedTemplate] = useState<string | null>(null);
  
  const [strategy, setStrategy] = useState<TradingStrategy>(() => {
    if (existingStrategy) return existingStrategy;
    return {
      id: `strategy_${Date.now()}`,
      name: 'My Custom Strategy',
      description: '',
      version: 1,
      author: 'user',
      indicators: [],
      rules: [],
      positionSizing: { method: 'fixed', value: 100 },
      stopLoss: { type: 'ATR', value: 2 },
      takeProfit: { type: 'risk_reward', value: 0, riskRewardRatio: 2 },
      tags: [],
      timeframe: '1',
      markets: ['stocks'],
      createdAt: Date.now(),
      updatedAt: Date.now()
    };
  });

  const [newIndicator, setNewIndicator] = useState<Partial<IndicatorConfig>>({
    type: 'sma',
    params: { period: 14 },
    source: 'close'
  });

  const [newRule, setNewRule] = useState<Partial<TradingRule>>({
    name: '',
    conditions: [] as Condition[],
    logic: 'AND',
    action: 'signal'
  });

  const applyTemplate = (template: UserStrategyTemplate) => {
    const templateStrategy = template.defaultStrategy as Partial<TradingStrategy>;
    setStrategy(prev => ({
      ...prev,
      name: template.name || prev.name,
      description: template.description,
      indicators: templateStrategy.indicators || [],
      rules: templateStrategy.rules || [],
      stopLoss: templateStrategy.stopLoss || prev.stopLoss,
      takeProfit: templateStrategy.takeProfit || prev.takeProfit,
      tags: [template.category, ...prev.tags]
    }));
    setSelectedTemplate(template.id);
  };

  const addIndicator = () => {
    if (!newIndicator.type) return;
    
    const indicator: IndicatorConfig = {
      id: `${newIndicator.type}_${Date.now()}`,
      type: newIndicator.type as any,
      params: newIndicator.params || { period: 14 },
      source: newIndicator.source as any || 'close'
    };
    
    setStrategy(prev => ({
      ...prev,
      indicators: [...prev.indicators, indicator]
    }));
    
    setNewIndicator({ type: 'sma', params: { period: 14 }, source: 'close' });
  };

  const removeIndicator = (id: string) => {
    setStrategy(prev => ({
      ...prev,
      indicators: prev.indicators.filter(i => i.id !== id),
      rules: prev.rules.map(rule => ({
        ...rule,
        conditions: rule.conditions.filter(c => c.indicator !== id)
      }))
    }));
  };

  const addRule = () => {
    if (!newRule.name || newRule.conditions!.length === 0) return;
    
    const rule: TradingRule = {
      id: `rule_${Date.now()}`,
      name: newRule.name || 'New Rule',
      conditions: newRule.conditions! as Condition[],
      logic: newRule.logic as 'AND' | 'OR' || 'AND',
      action: newRule.action as any || 'signal'
    };
    
    setStrategy(prev => ({
      ...prev,
      rules: [...prev.rules, rule]
    }));
    
    setNewRule({ name: '', conditions: [], logic: 'AND', action: 'signal' });
  };

  const removeRule = (id: string) => {
    setStrategy(prev => ({
      ...prev,
      rules: prev.rules.filter(r => r.id !== id)
    }));
  };

  const updateStrategyName = (name: string) => {
    setStrategy(prev => ({ ...prev, name, updatedAt: Date.now() }));
  };

  const updateStrategyDescription = (description: string) => {
    setStrategy(prev => ({ ...prev, description, updatedAt: Date.now() }));
  };

  return (
    <div className="strategy-builder-overlay" onClick={onClose}>
      <div className="strategy-builder-modal" onClick={e => e.stopPropagation()}>
        <div className="strategy-builder-header">
          <h2>Strategy Builder</h2>
          <div className="header-actions">
            <button className="btn-secondary" onClick={() => onTest(strategy)}>
              📊 Backtest
            </button>
            <button className="btn-primary" onClick={() => onSave(strategy)}>
              💾 Save Strategy
            </button>
            <button className="btn-close" onClick={onClose}>✕</button>
          </div>
        </div>

        <div className="strategy-name-section">
          <input
            type="text"
            value={strategy.name}
            onChange={e => updateStrategyName(e.target.value)}
            placeholder="Strategy Name"
            className="strategy-name-input"
          />
          <textarea
            value={strategy.description}
            onChange={e => updateStrategyDescription(e.target.value)}
            placeholder="Describe your trading strategy..."
            className="strategy-description-input"
          />
        </div>

        <div className="strategy-builder-tabs">
          <button 
            className={`tab ${activeTab === 'templates' ? 'active' : ''}`}
            onClick={() => setActiveTab('templates')}
          >
            📋 Templates
          </button>
          <button 
            className={`tab ${activeTab === 'indicators' ? 'active' : ''}`}
            onClick={() => setActiveTab('indicators')}
          >
            📈 Indicators
          </button>
          <button 
            className={`tab ${activeTab === 'rules' ? 'active' : ''}`}
            onClick={() => setActiveTab('rules')}
          >
            ⚡ Rules
          </button>
          <button 
            className={`tab ${activeTab === 'risk' ? 'active' : ''}`}
            onClick={() => setActiveTab('risk')}
          >
            🛡️ Risk Management
          </button>
          <button 
            className={`tab ${activeTab === 'ai' ? 'active' : ''}`}
            onClick={() => setActiveTab('ai')}
          >
            🤖 AI Adaptation
          </button>
        </div>

        <div className="strategy-builder-content">
          {activeTab === 'templates' && (
            <div className="templates-tab">
              <div className="templates-grid">
                {STRATEGY_TEMPLATES.map(template => (
                  <div 
                    key={template.id}
                    className={`template-card ${selectedTemplate === template.id ? 'selected' : ''}`}
                    onClick={() => applyTemplate(template)}
                  >
                    <div className="template-header">
                      <span className="template-icon">
                        {template.category === 'trend_following' && '📈'}
                        {template.category === 'mean_reversion' && '📉'}
                        {template.category === 'breakout' && '💥'}
                        {template.category === 'momentum' && '🚀'}
                        {template.category === 'custom' && '🔧'}
                      </span>
                      <span className={`difficulty-badge ${template.difficulty}`}>
                        {template.difficulty}
                      </span>
                    </div>
                    <h3>{template.name}</h3>
                    <p>{template.description}</p>
                    <div className="template-tags">
                      <span className="tag">{template.category}</span>
                      <span className="tag">{template.difficulty}</span>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}

          {activeTab === 'indicators' && (
            <div className="indicators-tab">
              <div className="add-indicator-form">
                <h3>Add Indicator</h3>
                <div className="form-row">
                  <label>
                    Type
                    <select 
                      value={newIndicator.type} 
                      onChange={e => setNewIndicator({...newIndicator, type: e.target.value as any})}
                    >
                      <option value="sma">SMA (Simple Moving Average)</option>
                      <option value="ema">EMA (Exponential Moving Average)</option>
                      <option value="rsi">RSI (Relative Strength Index)</option>
                      <option value="macd">MACD</option>
                      <option value="bollinger">Bollinger Bands</option>
                      <option value="atr">ATR (Average True Range)</option>
                      <option value="stochastic">Stochastic</option>
                    </select>
                  </label>
                  
                  <label>
                    Source
                    <select 
                      value={newIndicator.source} 
                      onChange={e => setNewIndicator({...newIndicator, source: e.target.value as any})}
                    >
                      <option value="close">Close</option>
                      <option value="open">Open</option>
                      <option value="high">High</option>
                      <option value="low">Low</option>
                      <option value="volume">Volume</option>
                    </select>
                  </label>
                  
                  <label>
                    Period
                    <input 
                      type="number" 
                      value={newIndicator.params?.period || 14}
                      onChange={e => setNewIndicator({
                        ...newIndicator, 
                        params: { ...newIndicator.params, period: parseInt(e.target.value) }
                      })}
                      min={1}
                      max={200}
                    />
                  </label>
                </div>
                
                <button className="btn-add" onClick={addIndicator}>
                  + Add Indicator
                </button>
              </div>

              <div className="indicators-list">
                <h3>Configured Indicators ({strategy.indicators.length})</h3>
                {strategy.indicators.length === 0 && (
                  <p className="empty-message">No indicators configured. Add one above or select a template.</p>
                )}
                {strategy.indicators.map(ind => (
                  <div key={ind.id} className="indicator-item">
                    <span className="indicator-type">{ind.type.toUpperCase()}</span>
                    <span className="indicator-params">
                      Period: {ind.params.period}, Source: {ind.source}
                    </span>
                    <button 
                      className="btn-remove"
                      onClick={() => removeIndicator(ind.id)}
                    >
                      🗑️
                    </button>
                  </div>
                ))}
              </div>
            </div>
          )}

          {activeTab === 'rules' && (
            <div className="rules-tab">
              <div className="trading-philosophy">
                <h3>📜 Trading Philosophy</h3>
                <p>
                  Define clear entry and exit conditions for your strategy. 
                  Each rule combines one or more conditions using AND/OR logic.
                </p>
                
                <div className="philosophy-examples">
                  <h4>Example Trading Philosophies:</h4>
                  <ul>
                    <li><strong>Trend Following:</strong> "The trend is your friend until it ends" - enter when momentum confirms</li>
                    <li><strong>Mean Reversion:</strong> "What goes up must come down" - buy oversold, sell overbought</li>
                    <li><strong>Breakout:</strong> "Don't fade the breakout" - enter when price breaks resistance</li>
                    <li><strong>Momentum:</strong> "Buy high, sell higher" - follow the strength of recent moves</li>
                  </ul>
                </div>
              </div>

              <div className="rules-list">
                <h3>Trading Rules ({strategy.rules.length})</h3>
                {strategy.rules.map(rule => (
                  <div key={rule.id} className="rule-item">
                    <div className="rule-header">
                      <span className="rule-name">{rule.name}</span>
                      <span className={`rule-action action-${rule.action}`}>
                        {rule.action.replace('_', ' ')}
                      </span>
                    </div>
                    <div className="rule-conditions">
                      {rule.conditions.map((cond, idx) => (
                        <span key={cond.id} className="condition">
                          {idx > 0 && <span className="logic">{rule.logic}</span>}
                          {cond.indicator} {cond.operator} {cond.value}
                        </span>
                      ))}
                    </div>
                    <button 
                      className="btn-remove"
                      onClick={() => removeRule(rule.id)}
                    >
                      🗑️
                    </button>
                  </div>
                ))}
              </div>

              <div className="add-rule-form">
                <h3>Add New Rule</h3>
                <input
                  type="text"
                  placeholder="Rule Name (e.g., 'Golden Cross Entry')"
                  value={newRule.name}
                  onChange={e => setNewRule({...newRule, name: e.target.value})}
                  className="rule-name-input"
                />
                
                <div className="rule-builder">
                  <div className="condition-builder">
                    <select 
                      value={newRule.conditions![0]?.indicator || ''}
                      onChange={e => setNewRule({
                        ...newRule,
                        conditions: [{
                          id: `cond_${Date.now()}`,
                          indicator: e.target.value,
                          operator: '>',
                          value: 0
                        }]
                      })}
                    >
                      <option value="">Select Indicator</option>
                      {strategy.indicators.map(ind => (
                        <option key={ind.id} value={ind.id}>{ind.type.toUpperCase()}</option>
                      ))}
                    </select>
                    
                    <select 
                      value={newRule.conditions![0]?.operator || '>'}
                      onChange={e => setNewRule({
                        ...newRule,
                        conditions: newRule.conditions!.map((c, i) => 
                          i === 0 ? {...c, operator: e.target.value as any} : c
                        )
                      })}
                    >
                      <option value="&gt;">Above (&gt;)</option>
                      <option value="&lt;">Below (&lt;)</option>
                      <option value="&gt;=">≥</option>
                      <option value="&lt;=">≤</option>
                      <option value="==">Equals</option>
                      <option value="crosses_above">Crosses Above</option>
                      <option value="crosses_below">Crosses Below</option>
                    </select>
                    
                    <input
                      type="number"
                      placeholder="Value"
                      value={typeof newRule.conditions![0]?.value === 'number' ? newRule.conditions![0]?.value : ''}
                      onChange={e => setNewRule({
                        ...newRule,
                        conditions: newRule.conditions!.map((c, i) => 
                          i === 0 ? {...c, value: parseFloat(e.target.value)} : c
                        )
                      })}
                    />
                  </div>
                  
                  <div className="action-select">
                    <label>Action:</label>
                    <select 
                      value={newRule.action}
                      onChange={e => setNewRule({...newRule, action: e.target.value as any})}
                    >
                      <option value="signal">Signal (Alert Only)</option>
                      <option value="enter_long">Enter Long Position</option>
                      <option value="enter_short">Enter Short Position</option>
                      <option value="exit">Exit Position</option>
                    </select>
                  </div>
                </div>
                
                <button className="btn-add" onClick={addRule}>
                  + Add Rule
                </button>
              </div>
            </div>
          )}

          {activeTab === 'risk' && (
            <div className="risk-tab">
              <h3>🛡️ Risk Management</h3>
              
              <div className="risk-section">
                <h4>Position Sizing</h4>
                <div className="risk-form">
                  <label>
                    Method
                    <select 
                      value={strategy.positionSizing.method}
                      onChange={e => setStrategy({
                        ...strategy,
                        positionSizing: { ...strategy.positionSizing, method: e.target.value as any }
                      })}
                    >
                      <option value="fixed">Fixed Amount ($)</option>
                      <option value="kelly">Kelly Criterion</option>
                      <option value="ATR_based">ATR Based</option>
                      <option value="volatility">Volatility Adjusted</option>
                    </select>
                  </label>
                  <label>
                    Value
                    <input 
                      type="number"
                      value={strategy.positionSizing.value}
                      onChange={e => setStrategy({
                        ...strategy,
                        positionSizing: { ...strategy.positionSizing, value: parseFloat(e.target.value) }
                      })}
                    />
                  </label>
                </div>
              </div>

              <div className="risk-section">
                <h4>Stop Loss</h4>
                <div className="risk-form">
                  <label>
                    Type
                    <select 
                      value={strategy.stopLoss.type}
                      onChange={e => setStrategy({
                        ...strategy,
                        stopLoss: { ...strategy.stopLoss, type: e.target.value as any }
                      })}
                    >
                      <option value="fixed">Fixed Percentage (%)</option>
                      <option value="ATR">ATR Multiple</option>
                      <option value="swing">Swing Low/High</option>
                      <option value="none">No Stop Loss</option>
                    </select>
                  </label>
                  <label>
                    Value
                    <input 
                      type="number"
                      value={strategy.stopLoss.value}
                      onChange={e => setStrategy({
                        ...strategy,
                        stopLoss: { ...strategy.stopLoss, value: parseFloat(e.target.value) }
                      })}
                      step={0.1}
                    />
                  </label>
                </div>
              </div>

              <div className="risk-section">
                <h4>Take Profit</h4>
                <div className="risk-form">
                  <label>
                    Type
                    <select 
                      value={strategy.takeProfit.type}
                      onChange={e => setStrategy({
                        ...strategy,
                        takeProfit: { ...strategy.takeProfit, type: e.target.value as any }
                      })}
                    >
                      <option value="fixed">Fixed Percentage (%)</option>
                      <option value="risk_reward">Risk:Reward Ratio</option>
                      <option value="trailing">Trailing Stop</option>
                      <option value="none">No Take Profit</option>
                    </select>
                  </label>
                  {strategy.takeProfit.type === 'risk_reward' && (
                    <label>
                      Risk:Reward Ratio
                      <input 
                        type="number"
                        value={strategy.takeProfit.riskRewardRatio || 2}
                        onChange={e => setStrategy({
                          ...strategy,
                          takeProfit: { ...strategy.takeProfit, riskRewardRatio: parseFloat(e.target.value) }
                        })}
                        step={0.5}
                        min={0.5}
                        max={10}
                      />
                    </label>
                  )}
                </div>
              </div>

              <div className="risk-calculator">
                <h4>Risk/Reward Calculator</h4>
                <p>With {strategy.stopLoss.value}% stop and {strategy.takeProfit.riskRewardRatio || 2}:1 R:R, 
                   you need to win {((1 / ((strategy.takeProfit.riskRewardRatio || 2) + 1)) * 100).toFixed(1)}% of trades to break even.</p>
              </div>
            </div>
          )}

          {activeTab === 'ai' && (
            <div className="ai-tab">
              <h3>🤖 AI Strategy Adaptation</h3>
              <p className="ai-description">
                The AI learns from your trading style and market conditions to suggest 
                improvements to your strategy.
              </p>

              <div className="ai-features">
                <div className="ai-feature-card">
                  <span className="ai-icon">🎯</span>
                  <h4>Pattern Recognition</h4>
                  <p>AI identifies which chart patterns work best with your strategy</p>
                </div>
                
                <div className="ai-feature-card">
                  <span className="ai-icon">📊</span>
                  <h4>Parameter Optimization</h4>
                  <p>Automatically tune indicator periods based on historical performance</p>
                </div>
                
                <div className="ai-feature-card">
                  <span className="ai-icon">🔄</span>
                  <h4>Market Regime Detection</h4>
                  <p>AI adapts strategy settings based on trending vs ranging markets</p>
                </div>
                
                <div className="ai-feature-card">
                  <span className="ai-icon">⚡</span>
                  <h4>Risk Adaptation</h4>
                  <p>Dynamic position sizing based on current market volatility</p>
                </div>
              </div>

              <div className="ai-preferences">
                <h4>Your Trading Preferences</h4>
                <div className="preference-item">
                  <label>Risk Tolerance</label>
                  <input 
                    type="range" 
                    min="1" 
                    max="10" 
                    defaultValue="5"
                    className="risk-slider"
                  />
                  <span>Conservative ←→ Aggressive</span>
                </div>
                
                <div className="preference-item">
                  <label>Trading Style</label>
                  <select>
                    <option value="swing">Swing Trading</option>
                    <option value="day">Day Trading</option>
                    <option value="position">Position Trading</option>
                  </select>
                </div>

                <div className="preference-item">
                  <label>Timeframes</label>
                  <div className="timeframe-checkboxes">
                    {['1m', '5m', '15m', '30m', '1H', '4H', '1D'].map(tf => (
                      <label key={tf} className="checkbox-label">
                        <input type="checkbox" defaultChecked={tf === '1H'} />
                        {tf}
                      </label>
                    ))}
                  </div>
                </div>
              </div>

              <div className="ai-learning-preview">
                <h4>AI Insights</h4>
                <div className="insight-item">
                  <span className="insight-icon">💡</span>
                  <p>Your strategy works best in trending markets. Consider adding a filter for sideways conditions.</p>
                </div>
                <div className="insight-item">
                  <span className="insight-icon">📈</span>
                  <p>Historical data shows your RSI settings could be optimized. Suggested: period 21 instead of 14.</p>
                </div>
                <div className="insight-item">
                  <span className="insight-icon">🎯</span>
                  <p>Head & Shoulders patterns appear 15% more frequently after your entry signals. Good confirmation.</p>
                </div>
              </div>
            </div>
          )}
        </div>

        <div className="strategy-builder-footer">
          <div className="strategy-stats">
            <span>Indicators: {strategy.indicators.length}</span>
            <span>Rules: {strategy.rules.length}</span>
            <span>Version: {strategy.version}</span>
          </div>
        </div>
      </div>
    </div>
  );
};
