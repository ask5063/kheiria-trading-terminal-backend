# KHEIRIAITrades - FastAPI Backend

A sophisticated trading intelligence platform with three independent AI engines for signal generation.

## Features

### Three AI Engines
- **PathFinder™** - DTW pattern matching with 20+ years of historical data
- **PulseEngine™** - 7-source real-time confluence scoring
- **RegimeIQ™** - Macro regime and catalyst detection

### KHEIRIA Edge Score™
8-layer fusion scoring system combining:
- Momentum & RSI (25%)
- Volume Surge (20%)
- Relative Strength (20%)
- Volatility Squeeze (18%)
- News Sentiment via Finnhub (17%)

Confidence clamped between 50-95% with target of 75%+.

### TRIPLE LOCK 🔒
Fires signals only when all 3 engines agree at 90%+ confidence.

### Coverage
- 1000+ stocks, ETFs, and cryptocurrencies
- Real-time data from Alpaca, Finnhub, CCXT, Binance

### Paper Trading
- $300K base account via Alpaca paper trading API
- Full position management and risk controls
- Max 5 open positions, 30% sector exposure cap

## Installation

```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

## Running the Server

```bash
uvicorn main:app --host 0.0.0.0 --port 8080 --reload
```

Server will be available at `http://localhost:8080`

API docs: `http://localhost:8080/docs`

## Environment Variables

```
ALPACA_API_KEY=your_key
ALPACA_API_SECRET=your_secret
FINNHUB_API_KEY=your_key
TELEGRAM_BOT_TOKEN=your_token
TELEGRAM_CHAT_ID=your_chat_id
```

## API Endpoints

### Signals
- `GET /api/signals/latest` - Get latest signals
- `GET /api/signals/pathfinder` - PathFinder engine signals
- `GET /api/signals/pulseengine` - PulseEngine signals
- `GET /api/signals/regimeiq` - RegimeIQ signals
- `GET /api/signals/convergence` - TRIPLE LOCK signals

### Trading
- `GET /api/trading/portfolio` - Portfolio stats
- `POST /api/trading/order` - Place paper trade
- `GET /api/trading/positions` - Open positions
- `GET /api/trading/history` - Trade history

### Alerts
- `POST /api/alerts/telegram` - Send Telegram alert
- `GET /api/alerts/history` - Alert history

## Architecture

```
backend/
├── main.py              # FastAPI app entry point
├── models.py            # Database models
├── scoring_engine.py    # KHEIRIA Edge Score logic
├── routers/
│   ├── signals.py       # Signal generation endpoints
│   ├── trading.py       # Paper trading endpoints
│   ├── portfolio.py     # Portfolio management
│   └── alerts.py        # Alert system
└── requirements.txt     # Python dependencies
```

## Disclaimer

⚠️ **INFORMATIONAL ONLY** - Signals are for educational purposes only. Not financial advice. Past performance does not guarantee future results. Always verify signals before trading. Paper trading mode is the safe default.

## License

MIT
