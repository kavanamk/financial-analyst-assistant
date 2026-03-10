# FinSight — AI-Powered Financial Analyst Assistant

A full-stack Flask application that combines real-time stock data, portfolio optimization, and AI-driven insights using **DSPy** and **OpenAI**.



https://github.com/user-attachments/assets/64ed093b-9900-4e94-b63b-78973dfca71a



## 1. Technical Indicators

The `StockService.compute_indicators()` method adds:
- **Trend:** SMA 20/50, EMA 12/26, MACD
- **Momentum:** RSI (14)
- **Volatility:** Bollinger Bands (upper/middle/lower)
- **Volume:** Volume SMA 20

---

## 2. Portfolio Optimization

`PortfolioService.optimize_portfolio()` uses **scipy.optimize.minimize** (SLSQP) to solve:
- **Max Sharpe Ratio** — best risk-adjusted return
- **Min Volatility** — lowest risk portfolio
- **Max Return** — highest expected return

---

