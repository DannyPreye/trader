import React from 'react';
import { useTradingStore } from '../store';
import './Settings.css';

interface SettingsProps {
  isOpen: boolean;
  onClose: () => void;
}

export const Settings: React.FC<SettingsProps> = ({ isOpen, onClose }) => {
  const { settings, updateSetting } = useTradingStore();

  if (!isOpen) return null;

  return (
    <div className="settings-overlay" onClick={onClose}>
      <div className="settings-modal" onClick={(e) => e.stopPropagation()}>
        <div className="settings-header">
          <h2>Settings</h2>
          <button className="close-btn" onClick={onClose}>✕</button>
        </div>

        <div className="settings-content">
          <section className="settings-section">
            <h3>🔮 AI Features</h3>
            
            <label className="setting-item">
              <div className="setting-info">
                <span className="setting-label">AI Pattern Detection</span>
                <span className="setting-description">
                  Automatically detect chart patterns (Head & Shoulders, Triangles, etc.)
                </span>
              </div>
              <input
                type="checkbox"
                checked={settings.ai_patterns_enabled}
                onChange={(e) => updateSetting('ai_patterns_enabled', e.target.checked)}
              />
            </label>

            <label className="setting-item">
              <div className="setting-info">
                <span className="setting-label">AI Custom Indicators</span>
                <span className="setting-description">
                  Display AI-generated indicators (Sentiment MA, Support/Resistance)
                </span>
              </div>
              <input
                type="checkbox"
                checked={settings.ai_indicators_enabled}
                onChange={(e) => updateSetting('ai_indicators_enabled', e.target.checked)}
              />
            </label>

            <label className="setting-item">
              <div className="setting-info">
                <span className="setting-label">News Sentiment Analysis</span>
                <span className="setting-description">
                  Real-time sentiment scores from financial news
                </span>
              </div>
              <input
                type="checkbox"
                checked={settings.sentiment_enabled}
                onChange={(e) => updateSetting('sentiment_enabled', e.target.checked)}
              />
            </label>
          </section>

          <section className="settings-section">
            <h3>📊 Chart Settings</h3>
            
            <div className="setting-item">
              <div className="setting-info">
                <span className="setting-label">Default Interval</span>
                <span className="setting-description">
                  Initial chart time interval on startup
                </span>
              </div>
              <select
                value={settings.selected_interval}
                onChange={(e) => updateSetting('selected_interval', e.target.value)}
              >
                <option value="1">1 Minute</option>
                <option value="5">5 Minutes</option>
                <option value="15">15 Minutes</option>
                <option value="30">30 Minutes</option>
                <option value="60">1 Hour</option>
                <option value="D">Daily</option>
                <option value="W">Weekly</option>
              </select>
            </div>
          </section>

          <section className="settings-section disclaimer">
            <h3>⚠️ Disclaimer</h3>
            <p>
              AI predictions are for informational purposes only and do not constitute 
              financial advice. Always do your own research before making investment decisions.
            </p>
          </section>
        </div>
      </div>
    </div>
  );
};
