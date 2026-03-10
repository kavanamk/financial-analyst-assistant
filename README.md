# FinSight — AI-Powered Financial Analyst Assistant

A full-stack Flask application that combines real-time stock data, portfolio optimization, and AI-driven insights using **DSPy** and **OpenAI**.

---

## 🚀 Quick Start (5 Minutes)

### 1. Clone & Setup

```bash
cd financial-analyst
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Configure API Keys

```bash
cp .env.example .env
# Edit .env and add your OpenAI API key:
# OPENAI_API_KEY=sk-your-key-here
```

> **Get your OpenAI API key:** https://platform.openai.com/api-keys
> The app works without an API key — AI features will be disabled, but stock data and charts still work.

### 3. Run the App

```bash
python run.py
```

Open http://localhost:5000 in your browser.

---

## 🏗️ Project Structure

```
financial-analyst/
├── run.py                          # Entry point
├── requirements.txt
├── .env.example
├── reports/                        # Generated PDF reports (auto-created)
└── app/
    ├── __init__.py                 # Flask app factory
    ├── routes/
    │   ├── main.py                 # HTML serving + report downloads
    │   ├── stock.py                # /api/stock/* endpoints
    │   ├── portfolio.py            # /api/portfolio/* endpoints
    │   ├── report.py               # /api/report/* endpoints
    │   └── chat.py                 # /api/chat/ endpoint
    ├── services/
    │   ├── stock_service.py        # yfinance + technical indicators (ta)
    │   ├── portfolio_service.py    # Portfolio math + scipy optimization
    │   ├── dspy_service.py         # DSPy modules + OpenAI integration
    │   └── report_service.py       # ReportLab PDF generation
    └── templates/
        └── index.html              # Full dashboard UI
```

---

## 📡 API Endpoints

### Stock
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/stock/info/<ticker>` | Basic stock info |
| GET | `/api/stock/chart/<ticker>?period=1y` | OHLCV + indicators for charting |
| GET | `/api/stock/ratios/<ticker>` | Financial ratios |
| GET | `/api/stock/analyze/<ticker>` | Full AI analysis |

### Portfolio
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/portfolio/analyze` | Portfolio metrics + AI insight |
| POST | `/api/portfolio/optimize` | Mean-variance optimization |
| POST | `/api/portfolio/frontier` | Efficient frontier data |

### Report
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/report/stock/<ticker>` | Generate + download PDF report |

### Chat
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/chat/` | AI financial Q&A |

---

## 🧠 DSPy Architecture

The `DSPyService` in `app/services/dspy_service.py` defines **5 DSPy Signatures** and corresponding **Modules**:

| Module | Signature | Purpose |
|--------|-----------|---------|
| `StockAnalyzer` | `StockAnalysisSignature` | Deep stock analysis with CoT |
| `PortfolioInsighter` | `PortfolioInsightSignature` | Portfolio optimization advice |
| `FinancialChatbot` | `FinancialChatSignature` | Conversational Q&A |
| `ReportNarrator` | `ReportNarrativeSignature` | Professional report text |
| `TrendDetector` | `TrendDetectionSignature` | Technical signal detection |

All modules use `dspy.ChainOfThought` for structured reasoning.

---

## 📊 Technical Indicators

The `StockService.compute_indicators()` method adds:
- **Trend:** SMA 20/50, EMA 12/26, MACD
- **Momentum:** RSI (14)
- **Volatility:** Bollinger Bands (upper/middle/lower)
- **Volume:** Volume SMA 20

---

## 📈 Portfolio Optimization

`PortfolioService.optimize_portfolio()` uses **scipy.optimize.minimize** (SLSQP) to solve:
- **Max Sharpe Ratio** — best risk-adjusted return
- **Min Volatility** — lowest risk portfolio
- **Max Return** — highest expected return

---

## 🔧 Configuration

All settings in `.env`:

```env
OPENAI_API_KEY=sk-...          # Required for AI features
FLASK_SECRET_KEY=...           # Required for production
DSPY_MODEL=gpt-4o-mini         # Change to gpt-4o for higher quality
REPORT_OUTPUT_DIR=reports/     # Where PDFs are saved
```

---

## 🧪 Testing the API

```bash
# Stock info
curl http://localhost:5000/api/stock/info/AAPL

# Full analysis (requires OpenAI key for AI parts)
curl http://localhost:5000/api/stock/analyze/MSFT

# Portfolio analysis
curl -X POST http://localhost:5000/api/portfolio/analyze \
  -H "Content-Type: application/json" \
  -d '{"tickers":["AAPL","MSFT","GOOGL"],"weights":[0.4,0.35,0.25]}'

# Chat
curl -X POST http://localhost:5000/api/chat/ \
  -H "Content-Type: application/json" \
  -d '{"question":"What is a good P/E ratio?"}'
```

---

## 🚀 Next Steps to Extend

1. **Add authentication** — Flask-Login or JWT
2. **Database persistence** — SQLAlchemy for saving analyses
3. **Backtesting** — Add a `backtest_service.py` using historical data
4. **More data sources** — Alpha Vantage, Polygon.io for alternative data
5. **DSPy optimization** — Use `dspy.teleprompt` optimizers to improve prompts
6. **Real-time updates** — WebSockets for live price streaming
7. **Alerts** — Email/webhook alerts on price or indicator thresholds

---

## ⚠️ Disclaimer

This application is for **educational purposes only**. It does not constitute financial advice. Always consult a qualified financial advisor before making investment decisions.
