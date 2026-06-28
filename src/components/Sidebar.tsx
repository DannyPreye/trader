import React from 'react';
import { useTradingStore } from '../store';
import type { WatchlistItem } from '../types';
import './Sidebar.css';

interface SidebarProps {
  onSymbolSelect: (symbol: string) => void;
}

export const Sidebar: React.FC<SidebarProps> = ({ onSymbolSelect }) => {
  const { 
    watchlist, 
    selectedSymbol, 
    sidebarCollapsed, 
    setSidebarCollapsed,
    connected 
  } = useTradingStore();

  const formatPrice = (price: number): string => {
    if (price >= 1000) {
      return price.toLocaleString('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 });
    }
    return price.toFixed(2);
  };

  const formatChange = (change: number, changePercent: number): string => {
    const sign = change >= 0 ? '+' : '';
    return `${sign}${change.toFixed(2)} (${sign}${changePercent.toFixed(2)}%)`;
  };

  const formatVolume = (volume: number): string => {
    if (volume >= 1e9) return `${(volume / 1e9).toFixed(2)}B`;
    if (volume >= 1e6) return `${(volume / 1e6).toFixed(2)}M`;
    if (volume >= 1e3) return `${(volume / 1e3).toFixed(2)}K`;
    return volume.toString();
  };

  return (
    <aside className={`sidebar ${sidebarCollapsed ? 'collapsed' : ''}`}>
      <div className="sidebar-header">
        <h2 className="sidebar-title">Watchlist</h2>
        <button 
          className="collapse-btn"
          onClick={() => setSidebarCollapsed(!sidebarCollapsed)}
          title={sidebarCollapsed ? 'Expand' : 'Collapse'}
        >
          {sidebarCollapsed ? '→' : '←'}
        </button>
      </div>

      {!sidebarCollapsed && (
        <>
          <div className="connection-status">
            <span className={`status-dot ${connected ? 'connected' : 'disconnected'}`} />
            <span className="status-text">
              {connected ? 'Live' : 'Disconnected'}
            </span>
          </div>

          <div className="watchlist">
            {watchlist.map((item: WatchlistItem) => (
              <div
                key={item.symbol}
                className={`watchlist-item ${selectedSymbol === item.symbol ? 'selected' : ''}`}
                onClick={() => onSymbolSelect(item.symbol)}
              >
                <div className="item-main">
                  <span className="symbol">{item.symbol}</span>
                  <span className="name">{item.name}</span>
                </div>
                <div className="item-data">
                  <span className="price">${formatPrice(item.price)}</span>
                  <span className={`change ${item.change >= 0 ? 'positive' : 'negative'}`}>
                    {formatChange(item.change, item.changePercent)}
                  </span>
                  <span className="volume">Vol: {formatVolume(item.volume)}</span>
                </div>
              </div>
            ))}
          </div>

          <div className="market-summary">
            <h3>Market Summary</h3>
            <div className="summary-grid">
              <div className="summary-item">
                <span className="label">Advancing</span>
                <span className="value positive">1,847</span>
              </div>
              <div className="summary-item">
                <span className="label">Declining</span>
                <span className="value negative">1,523</span>
              </div>
              <div className="summary-item">
                <span className="label">Unchanged</span>
                <span className="value">342</span>
              </div>
            </div>
          </div>
        </>
      )}
    </aside>
  );
};
