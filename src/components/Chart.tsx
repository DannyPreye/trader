import { useRef } from 'react';
import { useChart } from '../hooks/useChart';
import { useTradingStore } from '../store';
import type { Interval } from '../types';
import './Chart.css';

interface ChartProps {
  symbol: string;
  onIntervalChange: (interval: Interval) => void;
}

export const Chart: React.FC<ChartProps> = ({ symbol, onIntervalChange }) => {
  const containerRef = useRef<HTMLDivElement>(null);
  const { 
    settings, 
    currentPrice, 
    dailyHigh, 
    dailyLow,
    patterns,
    sentiment
  } = useTradingStore();

  useChart({
    container: containerRef.current,
    symbol,
  });

  const intervals: Interval[] = ['1', '5', '15', '30', '60', 'D', 'W', 'M'];

  const currentSentiment = sentiment[symbol];

  return (
    <div className="chart-container">
      <div className="chart-header">
        <div className="symbol-info">
          <h2 className="chart-symbol">{symbol}</h2>
          <span className="current-price">${currentPrice.toFixed(2)}</span>
          <div className="price-range">
            <span className="range-item">
              <span className="label">H</span>
              <span className="value high">${dailyHigh.toFixed(2)}</span>
            </span>
            <span className="range-item">
              <span className="label">L</span>
              <span className="value low">${dailyLow.toFixed(2)}</span>
            </span>
          </div>
        </div>

        <div className="chart-controls">
          <div className="interval-selector">
            {intervals.map((interval) => (
              <button
                key={interval}
                className={`interval-btn ${settings.selected_interval === interval ? 'active' : ''}`}
                onClick={() => onIntervalChange(interval)}
              >
                {interval === 'D' ? '1D' : interval === 'W' ? '1W' : interval === 'M' ? '1M' : interval}
              </button>
            ))}
          </div>

          <div className="ai-indicators">
            <span className={`indicator-badge ${settings.ai_patterns_enabled ? 'active' : ''}`} title="AI Pattern Detection">
              🔮 Patterns
            </span>
            <span className={`indicator-badge ${settings.ai_indicators_enabled ? 'active' : ''}`} title="AI Indicators">
              📊 Indicators
            </span>
            <span className={`indicator-badge ${settings.sentiment_enabled ? 'active' : ''}`} title="Sentiment Analysis">
              💬 Sentiment
            </span>
          </div>
        </div>
      </div>

      <div className="chart-wrapper" ref={containerRef} />

      <div className="chart-footer">
        {currentSentiment && (
          <div className="sentiment-badge">
            <span className="sentiment-label">AI Sentiment:</span>
            <span className={`sentiment-score ${currentSentiment.trend}`}>
              {currentSentiment.score.toFixed(2)}
              <span className="sentiment-trend">
                {currentSentiment.trend === 'bullish' ? '📈' : currentSentiment.trend === 'bearish' ? '📉' : '➡️'}
              </span>
            </span>
          </div>
        )}
        
        <div className="patterns-count">
          <span className="count">{patterns.filter(p => p.symbol === symbol).length}</span>
          <span className="label">Patterns Detected</span>
        </div>

        <div className="disclaimer">
          ⚠️ AI predictions are for informational purposes only and do not constitute financial advice.
        </div>
      </div>
    </div>
  );
};
