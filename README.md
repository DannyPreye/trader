# AI Trading Desktop

A professional desktop trading application with AI-powered pattern detection, technical analysis, and real-time market data visualization.

![AI Trading Desktop](docs/screenshot.png)

## Features

### 🔮 AI Pattern Detection
- Automatic detection of chart patterns:
  - Head & Shoulders / Inverse Head & Shoulders
  - Double Top / Double Bottom
  - Ascending / Descending Triangles
  - Trendlines and Channels
- Real-time pattern updates as new data arrives
- Pattern confidence scoring

### 📊 Custom AI Indicators
- Sentiment-based Moving Average
- Dynamic Support/Resistance levels
- Predictive RSI Divergence detection
- All rendered as native TradingView studies

### 📰 Live News & Sentiment
- Real-time financial news aggregation
- FinBERT-powered sentiment analysis
- Sentiment scores per symbol
- Rolling sentiment index with trend indicators

### 📈 Professional Charting
- TradingView-grade candlestick charts
- Real-time OHLCV data
- Volume analysis
- Multiple timeframes (1m to Monthly)

### 🔌 Real-Time Data
- Polygon.io WebSocket integration
- Fallback to yfinance for free data access
- Instant bar updates
- Multi-symbol watchlist

## Technology Stack

| Layer | Technology |
|-------|------------|
| Desktop Shell | Tauri 2.x (Rust) |
| Frontend | React 18 + TypeScript + Vite |
| Charting | TradingView Lightweight Charts |
| State | Zustand |
| AI/ML Engine | Python 3.11+ (FastAPI + PyTorch) |
| Data | Polygon.io, NewsAPI, yfinance |
| Sentiment | FinBERT (ProsusAI) |

## Project Structure

```
ai-trading-desktop/
├── src/                    # React frontend
│   ├── components/         # UI components
│   │   ├── Chart.tsx       # Main chart component
│   │   ├── Sidebar.tsx     # Watchlist sidebar
│   │   ├── NewsPanel.tsx   # News & sentiment panel
│   │   └── Settings.tsx    # Settings modal
│   ├── hooks/              # Custom React hooks
│   │   ├── useChart.ts     # Chart management
│   │   └── useWebSocket.ts # WebSocket connection
│   ├── store/              # Zustand state management
│   └── types/              # TypeScript type definitions
├── src-tauri/              # Tauri Rust backend
│   ├── src/
│   │   ├── main.rs         # Main entry point
│   │   └── lib.rs          # Library with commands
│   └── tauri.conf.json     # Tauri configuration
├── sidecar/                # Python AI backend
│   ├── server.py           # FastAPI WebSocket server
│   ├── requirements.txt    # Python dependencies
│   └── build.spec          # PyInstaller spec
├── public/                 # Static assets
├── package.json            # Frontend dependencies
└── setup.sh               # Setup script
```

## Quick Start

### Prerequisites

- Node.js 18+
- Python 3.11+
- Rust (for Tauri)
- Polygon.io API key (optional)
- NewsAPI key (optional)

### Installation

1. Clone the repository:
```bash
git clone https://github.com/your-repo/ai-trading-desktop.git
cd ai-trading-desktop
```

2. Run the setup script:
```bash
chmod +x setup.sh
./setup.sh
```

3. Configure API keys (optional):
```bash
# Edit sidecar/.env
POLYGON_API_KEY=your_polygon_api_key
NEWS_API_KEY=your_news_api_key
```

### Running the Application

**Development Mode:**

1. Start the Python sidecar:
```bash
cd sidecar
source venv/bin/activate
python -m uvicorn server:app --host 127.0.0.1 --port 8765 --reload
```

2. Start the frontend (new terminal):
```bash
npm run dev
```

3. Open http://localhost:1420 in your browser

**Desktop App (Tauri):**

```bash
npm run tauri dev
```

**Build for Production:**

```bash
# Build frontend
npm run build

# Build Tauri app
npm run tauri build
```

## WebSocket API

The Python sidecar exposes a WebSocket endpoint at `ws://127.0.0.1:8765/ws`.

### Subscribe to Symbols

```json
{
  "action": "subscribe",
  "symbols": ["AAPL", "GOOGL"],
  "types": ["bars", "patterns", "fib", "indicators", "sentiment"]
}
```

### Message Types

| Type | Description |
|------|-------------|
| `bar` | Real-time OHLCV bar update |
| `pattern` | Detected chart pattern |
| `fib` | Fibonacci retracement levels |
| `indicator` | Custom AI indicator data |
| `sentiment` | Sentiment analysis results |
| `history` | Historical bar data |
| `error` | Error message |

## Configuration

### Settings

| Setting | Default | Description |
|---------|---------|-------------|
| `ai_patterns_enabled` | true | Enable pattern detection |
| `ai_indicators_enabled` | true | Show AI indicators |
| `sentiment_enabled` | true | Show sentiment analysis |
| `selected_symbol` | AAPL | Default symbol |
| `selected_interval` | 1 | Default timeframe |

### Environment Variables

| Variable | Description |
|----------|-------------|
| `POLYGON_API_KEY` | Polygon.io for real-time data |
| `NEWS_API_KEY` | NewsAPI for financial news |
| `ALPHA_VANTAGE_API_KEY` | Alpha Vantage backup |

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     Desktop Shell (Tauri)                    │
│  ┌─────────────────────────────────────────────────────┐    │
│  │                   React Frontend                      │    │
│  │  ┌─────────────┐ ┌─────────────┐ ┌─────────────┐  │    │
│  │  │   Sidebar   │ │    Chart    │ │ News Panel  │  │    │
│  │  │ (Watchlist) │ │ (TradingView│ │ (Sentiment) │  │    │
│  │  └─────────────┘ └─────────────┘ └─────────────┘  │    │
│  └─────────────────────────────────────────────────────┘    │
│                          ↕ WebSocket                        │
└─────────────────────────────────────────────────────────────┘
                           ↕
┌─────────────────────────────────────────────────────────────┐
│                   Python Sidecar (AI/ML)                     │
│  ┌─────────────┐ ┌─────────────┐ ┌─────────────┐          │
│  │  Pattern    │ │ Sentiment   │ │   Market    │          │
│  │  Detector   │ │  Analyzer   │ │   Data      │          │
│  └─────────────┘ └─────────────┘ └─────────────┘          │
│                          ↕                                   │
│  ┌─────────────────────────────────────────────────────┐    │
│  │              Polygon.io / yfinance                   │    │
│  └─────────────────────────────────────────────────────┘    │
└─────────────────────────────────────────────────────────────┘
```

## Data Flow

1. **Market Data**: Polygon.io WebSocket → Python → WebSocket → Frontend
2. **Pattern Detection**: New bar → Swing detection → Pattern algorithms → Frontend drawing
3. **Sentiment**: NewsAPI → FinBERT → Aggregate → Frontend panel
4. **Indicators**: Bar updates → Indicator calculation → Frontend study

## Development

### Adding New Patterns

Edit `sidecar/server.py` and add detection methods to `PatternDetector`:

```python
def detect_your_pattern(self, swings: List[Dict]) -> Optional[Pattern]:
    # Your detection logic
    return Pattern(...)
```

### Adding New Indicators

Add calculation methods to `AIIndicatorEngine`:

```python
def calculate_your_indicator(self, bars: pd.DataFrame) -> List[Dict]:
    # Your indicator logic
    return [{'time': ..., 'value': ...}]
```

## Known Limitations

- TradingView Charting Library requires commercial license for production use
- Polygon.io requires paid subscription for real-time data
- FinBERT model is simulated for demo (load actual model for production)
- Some patterns may produce false positives; always verify manually

## Legal Disclaimer

⚠️ **IMPORTANT**: AI predictions are for informational purposes only and do not constitute financial advice. Always do your own research before making investment decisions. Past performance is not indicative of future results.

## License

MIT License - See LICENSE file for details.

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## Support

For issues and feature requests, please open a GitHub issue.
