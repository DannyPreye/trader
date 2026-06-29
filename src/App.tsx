import { useEffect, useState, useCallback } from 'react';
import { invoke } from '@tauri-apps/api/core';
import { Sidebar } from './components/Sidebar';
import { Chart } from './components/Chart';
import { NewsPanel } from './components/NewsPanel';
import { Settings } from './components/Settings';
import { StrategyBuilder } from './components/StrategyBuilder';
import { AILearningPanel } from './components/AILearningPanel';
import { TradingCompanyPanel } from './components/TradingCompanyPanel';
import { useWebSocket } from './hooks/useWebSocket';
import { useTradingStore } from './store';
import type { Interval } from './types';
import type { TradingStrategy } from './types/strategy';
import './styles/global.css';

function App() {
  const [settingsOpen, setSettingsOpen] = useState(false);
  const [aiPanelOpen, setAiPanelOpen] = useState(false);
  const [companyPanelOpen, setCompanyPanelOpen] = useState(false);
  const {
    selectedSymbol,
    setSelectedSymbol,
    updateSetting,
    connected,
    strategyBuilderOpen,
    setStrategyBuilderOpen,
    addStrategy,
  } = useTradingStore();

  // Connect to WebSocket
  useWebSocket();

  // Initialize app
  useEffect(() => {
    const init = async () => {
      try {
        // Try to start the Python sidecar
        const pid = await invoke<number>('start_sidecar').catch(() => null);
        console.log('[App] Sidecar PID:', pid);
      } catch {
        console.log('[App] Sidecar not managed by Tauri, using direct connection');
      }
    };

    init();

    return () => {
      invoke('stop_sidecar').catch(() => {});
    };
  }, []);

  const handleSymbolSelect = useCallback((symbol: string) => {
    setSelectedSymbol(symbol);
  }, [setSelectedSymbol]);

  const handleIntervalChange = useCallback((interval: Interval) => {
    updateSetting('selected_interval', interval);
  }, [updateSetting]);

  const handleReconnect = useCallback(() => {
    window.location.reload();
  }, []);

  const handleSaveStrategy = useCallback((strategy: TradingStrategy) => {
    addStrategy(strategy);
    setStrategyBuilderOpen(false);
    console.log('[App] Strategy saved:', strategy.name);
  }, [addStrategy, setStrategyBuilderOpen]);

  const handleTestStrategy = useCallback((strategy: TradingStrategy) => {
    console.log('[App] Running backtest for:', strategy.name);
    // In production, this would call the Python API
  }, []);

  return (
    <div className="app">
      <Sidebar onSymbolSelect={handleSymbolSelect} />

      <main className="main-content">
        <div className="top-bar">
          <div className="logo">
            <span className="logo-icon">📈</span>
            <span className="logo-text">AI Trading Desktop</span>
          </div>
          
          <div className="top-bar-actions">
            <button 
              className="strategy-btn"
              onClick={() => setStrategyBuilderOpen(true)}
              title="Strategy Builder"
            >
              🧪 Build Strategy
            </button>
            
            <button 
              className="ai-btn"
              onClick={() => setAiPanelOpen(true)}
              title="AI Trading Intelligence"
            >
              🤖 AI Advisor
            </button>
            
            <button 
              className="company-btn"
              onClick={() => setCompanyPanelOpen(true)}
              title="Trading Company"
            >
              🏢 Company
            </button>
            
            <div className={`connection-indicator ${connected ? 'connected' : ''}`}>
              <span className="dot" />
              <span>{connected ? 'Live Data' : 'Offline'}</span>
            </div>
            
            <button 
              className="icon-btn"
              onClick={handleReconnect}
              title="Reconnect"
            >
              🔄
            </button>
            
            <button 
              className="icon-btn"
              onClick={() => setSettingsOpen(true)}
              title="Settings"
            >
              ⚙️
            </button>
          </div>
        </div>

        <Chart 
          symbol={selectedSymbol}
          onIntervalChange={handleIntervalChange}
        />
      </main>

      <NewsPanel symbol={selectedSymbol} />

      <Settings 
        isOpen={settingsOpen}
        onClose={() => setSettingsOpen(false)}
      />

      <StrategyBuilder
        isOpen={strategyBuilderOpen}
        onClose={() => setStrategyBuilderOpen(false)}
        onSave={handleSaveStrategy}
        onTest={handleTestStrategy}
      />

      <AILearningPanel
        isOpen={aiPanelOpen}
        onClose={() => setAiPanelOpen(false)}
      />

      <TradingCompanyPanel
        isOpen={companyPanelOpen}
        onClose={() => setCompanyPanelOpen(false)}
      />
    </div>
  );
}

export default App;
