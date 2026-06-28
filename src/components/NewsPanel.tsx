import React, { useState } from 'react';
import { useTradingStore } from '../store';
import type { NewsArticle, SentimentData } from '../types';
import './NewsPanel.css';

interface NewsPanelProps {
  symbol: string;
}

export const NewsPanel: React.FC<NewsPanelProps> = ({ symbol }) => {
  const [expandedArticle, setExpandedArticle] = useState<string | null>(null);
  const { sentiment, newsPanelOpen, setNewsPanelOpen } = useTradingStore();
  
  const currentSentiment: SentimentData | undefined = sentiment[symbol];

  const formatTime = (timestamp: number): string => {
    const date = new Date(timestamp);
    return date.toLocaleTimeString('en-US', { 
      hour: '2-digit', 
      minute: '2-digit',
      hour12: true 
    });
  };

  const getSentimentColor = (score: number): string => {
    if (score >= 0.6) return '#00ff88';
    if (score >= 0.4) return '#ffe66d';
    if (score >= 0.2) return '#ffa500';
    return '#ff6b6b';
  };

  const getSentimentLabel = (score: number): string => {
    if (score >= 0.7) return 'Very Bullish';
    if (score >= 0.5) return 'Bullish';
    if (score >= 0.3) return 'Neutral';
    if (score >= 0.1) return 'Bearish';
    return 'Very Bearish';
  };

  if (!newsPanelOpen) {
    return (
      <div className="news-panel collapsed">
        <button 
          className="toggle-btn"
          onClick={() => setNewsPanelOpen(true)}
          title="Show News Panel"
        >
          💬 News & Sentiment
        </button>
      </div>
    );
  }

  return (
    <div className="news-panel">
      <div className="panel-header">
        <h3 className="panel-title">💬 News & Sentiment</h3>
        <button 
          className="close-btn"
          onClick={() => setNewsPanelOpen(false)}
        >
          ✕
        </button>
      </div>

      {currentSentiment && (
        <div className="sentiment-overview">
          <div className="sentiment-gauge">
            <div className="gauge-label">
              <span className="symbol">{symbol}</span>
              <span className="label-text">{getSentimentLabel(currentSentiment.score)}</span>
            </div>
            <div className="gauge-bar">
              <div 
                className="gauge-fill"
                style={{ 
                  width: `${currentSentiment.score * 100}%`,
                  backgroundColor: getSentimentColor(currentSentiment.score)
                }}
              />
            </div>
            <div className="gauge-values">
              <span className="score">{currentSentiment.score.toFixed(2)}</span>
              <span className="trend">
                {currentSentiment.trend === 'bullish' ? '📈' : 
                 currentSentiment.trend === 'bearish' ? '📉' : '➡️'}
              </span>
            </div>
          </div>

          <div className="sentiment-breakdown">
            <div className="breakdown-item positive">
              <span className="bar" style={{ width: `${currentSentiment.score * 100}%` }} />
              <span className="label">Positive</span>
              <span className="value">{(currentSentiment.headlines.filter(h => h.sentiment.score > 0.5).length / Math.max(1, currentSentiment.headlines.length) * 100).toFixed(0)}%</span>
            </div>
            <div className="breakdown-item neutral">
              <span className="bar" style={{ width: `${50}%` }} />
              <span className="label">Neutral</span>
              <span className="value">{(currentSentiment.headlines.filter(h => h.sentiment.score >= -0.5 && h.sentiment.score <= 0.5).length / Math.max(1, currentSentiment.headlines.length) * 100).toFixed(0)}%</span>
            </div>
            <div className="breakdown-item negative">
              <span className="bar" style={{ width: `${(1 - currentSentiment.score) * 50}%` }} />
              <span className="label">Negative</span>
              <span className="value">{(currentSentiment.headlines.filter(h => h.sentiment.score < -0.5).length / Math.max(1, currentSentiment.headlines.length) * 100).toFixed(0)}%</span>
            </div>
          </div>
        </div>
      )}

      <div className="headlines-list">
        <h4 className="section-title">Latest Headlines</h4>
        
        {currentSentiment?.headlines.length === 0 && (
          <div className="no-headlines">
            <span className="icon">📰</span>
            <p>No recent news for {symbol}</p>
            <span className="hint">News updates every 60 seconds</span>
          </div>
        )}

        {currentSentiment?.headlines.slice(0, 10).map((article: NewsArticle) => (
          <div 
            key={article.id}
            className={`headline-item ${expandedArticle === article.id ? 'expanded' : ''}`}
            onClick={() => setExpandedArticle(expandedArticle === article.id ? null : article.id)}
          >
            <div className="headline-header">
              <div 
                className="sentiment-indicator"
                style={{ 
                  backgroundColor: getSentimentColor(article.sentiment.score),
                  opacity: 0.3 + Math.abs(article.sentiment.score) * 0.7
                }}
              />
              <div className="headline-content">
                <span className="headline-title">{article.title}</span>
                <div className="headline-meta">
                  <span className="source">{article.source}</span>
                  <span className="time">{formatTime(new Date(article.publishedAt).getTime())}</span>
                </div>
              </div>
            </div>

            {expandedArticle === article.id && (
              <div className="headline-details">
                <div className="sentiment-scores">
                  <span className="score positive">+{article.sentiment.positive.toFixed(2)}</span>
                  <span className="score neutral">{article.sentiment.neutral.toFixed(2)}</span>
                  <span className="score negative">-{article.sentiment.negative.toFixed(2)}</span>
                </div>
                <a 
                  href={article.url} 
                  target="_blank" 
                  rel="noopener noreferrer"
                  className="read-more"
                  onClick={(e) => e.stopPropagation()}
                >
                  Read Full Article →
                </a>
              </div>
            )}
          </div>
        ))}
      </div>

      {currentSentiment && (
        <div className="panel-footer">
          <span className="last-updated">
            Last updated: {formatTime(currentSentiment.lastUpdated)}
          </span>
          <span className="update-info">Updates every 60 seconds</span>
        </div>
      )}
    </div>
  );
};
