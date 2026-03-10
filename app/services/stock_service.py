"""
Stock Data Service
Fetches real-time and historical stock data using yfinance,
and computes technical indicators using the `ta` library.
"""

import yfinance as yf
import pandas as pd
import numpy as np
import ta
from datetime import datetime, timedelta


class StockService:

    @staticmethod
    def get_stock_info(ticker: str) -> dict:
        """Fetch basic stock info and current price."""
        stock = yf.Ticker(ticker)
        info = stock.info

        return {
            "ticker": ticker.upper(),
            "name": info.get("longName", "N/A"),
            "sector": info.get("sector", "N/A"),
            "industry": info.get("industry", "N/A"),
            "current_price": info.get("currentPrice") or info.get("regularMarketPrice", 0),
            "previous_close": info.get("previousClose", 0),
            "market_cap": info.get("marketCap", 0),
            "pe_ratio": info.get("trailingPE", None),
            "forward_pe": info.get("forwardPE", None),
            "eps": info.get("trailingEps", None),
            "dividend_yield": info.get("dividendYield", None),
            "beta": info.get("beta", None),
            "52_week_high": info.get("fiftyTwoWeekHigh", None),
            "52_week_low": info.get("fiftyTwoWeekLow", None),
            "avg_volume": info.get("averageVolume", None),
            "volume": info.get("volume", None),
            "description": info.get("longBusinessSummary", "")[:500] if info.get("longBusinessSummary") else "",
        }

    @staticmethod
    def get_historical_data(ticker: str, period: str = "1y") -> pd.DataFrame:
        """
        Fetch historical OHLCV data.
        period options: 1d, 5d, 1mo, 3mo, 6mo, 1y, 2y, 5y, 10y, ytd, max
        """
        stock = yf.Ticker(ticker)
        df = stock.history(period=period)
        if not df.empty and hasattr(df.index, 'tz') and df.index.tz is not None:
            df.index = df.index.tz_convert(None)
        return df

    @staticmethod
    def compute_indicators(df: pd.DataFrame) -> pd.DataFrame:
        """Add technical indicators to the historical DataFrame."""
        if len(df) < 20:
            return df

        # Trend Indicators
        df["SMA_20"] = ta.trend.sma_indicator(df["Close"], window=20)
        df["SMA_50"] = ta.trend.sma_indicator(df["Close"], window=50)
        df["EMA_12"] = ta.trend.ema_indicator(df["Close"], window=12)
        df["EMA_26"] = ta.trend.ema_indicator(df["Close"], window=26)

        # MACD
        macd = ta.trend.MACD(df["Close"])
        df["MACD"] = macd.macd()
        df["MACD_signal"] = macd.macd_signal()
        df["MACD_hist"] = macd.macd_diff()

        # Momentum
        df["RSI"] = ta.momentum.rsi(df["Close"], window=14)

        # Volatility - Bollinger Bands
        bb = ta.volatility.BollingerBands(df["Close"])
        df["BB_upper"] = bb.bollinger_hband()
        df["BB_middle"] = bb.bollinger_mavg()
        df["BB_lower"] = bb.bollinger_lband()

        # Volume
        df["Volume_SMA_20"] = df["Volume"].rolling(window=20).mean()

        return df

    @staticmethod
    def get_financial_ratios(ticker: str) -> dict:
        """Compute key financial ratios from yfinance data."""
        stock = yf.Ticker(ticker)
        info = stock.info

        # Safely extract values
        def safe_get(key, default=None):
            return info.get(key, default)

        price = safe_get("currentPrice") or safe_get("regularMarketPrice", 0)
        eps = safe_get("trailingEps")
        book_value = safe_get("bookValue")
        revenue = safe_get("totalRevenue")
        net_income = safe_get("netIncomeToCommon")
        total_debt = safe_get("totalDebt", 0)
        cash = safe_get("totalCash", 0)
        ebitda = safe_get("ebitda")
        shares_outstanding = safe_get("sharesOutstanding")

        ratios = {
            # Valuation
            "pe_ratio": safe_get("trailingPE"),
            "forward_pe": safe_get("forwardPE"),
            "peg_ratio": safe_get("pegRatio"),
            "price_to_book": safe_get("priceToBook"),
            "price_to_sales": safe_get("priceToSalesTrailing12Months"),
            "ev_to_ebitda": safe_get("enterpriseToEbitda"),

            # Profitability
            "profit_margin": safe_get("profitMargins"),
            "operating_margin": safe_get("operatingMargins"),
            "return_on_equity": safe_get("returnOnEquity"),
            "return_on_assets": safe_get("returnOnAssets"),
            "gross_margin": safe_get("grossMargins"),

            # Liquidity & Leverage
            "current_ratio": safe_get("currentRatio"),
            "quick_ratio": safe_get("quickRatio"),
            "debt_to_equity": safe_get("debtToEquity"),

            # Growth
            "revenue_growth": safe_get("revenueGrowth"),
            "earnings_growth": safe_get("earningsGrowth"),
            "earnings_quarterly_growth": safe_get("earningsQuarterlyGrowth"),

            # Dividends
            "dividend_yield": safe_get("dividendYield"),
            "payout_ratio": safe_get("payoutRatio"),
        }

        # Compute derived
        if net_income and revenue:
            ratios["net_profit_margin_calc"] = net_income / revenue

        return ratios

    @staticmethod
    def get_price_summary(df: pd.DataFrame) -> dict:
        """Compute summary statistics from historical price data."""
        if df.empty:
            return {}

        returns = df["Close"].pct_change().dropna()

        return {
            "start_price": round(float(df["Close"].iloc[0]), 2),
            "end_price": round(float(df["Close"].iloc[-1]), 2),
            "total_return_pct": round(float((df["Close"].iloc[-1] / df["Close"].iloc[0] - 1) * 100), 2),
            "max_price": round(float(df["Close"].max()), 2),
            "min_price": round(float(df["Close"].min()), 2),
            "avg_price": round(float(df["Close"].mean()), 2),
            "volatility_annualized": round(float(returns.std() * np.sqrt(252) * 100), 2),
            "sharpe_ratio": round(float((returns.mean() / returns.std()) * np.sqrt(252)), 3) if returns.std() != 0 else None,
            "max_drawdown": round(float(StockService._max_drawdown(df["Close"]) * 100), 2),
            "avg_daily_volume": int(df["Volume"].mean()),
            "data_points": len(df),
        }

    @staticmethod
    def _max_drawdown(prices: pd.Series) -> float:
        """Calculate maximum drawdown from a price series."""
        rolling_max = prices.expanding().max()
        drawdown = (prices - rolling_max) / rolling_max
        return float(drawdown.min())

    @staticmethod
    def _safe_list(series, decimals=2) -> list:
        """Convert a pandas Series to a JSON-safe list, replacing NaN with None."""
        return [None if pd.isna(v) else round(float(v), decimals) for v in series]

    @staticmethod
    def get_chart_data(ticker: str, period: str = "1y") -> dict:
        """Return OHLCV + indicators as JSON-serializable dict for charting."""
        df = StockService.get_historical_data(ticker, period)
        df = StockService.compute_indicators(df)
        df = df.dropna(subset=["Close"])

        dates = [str(d.date()) for d in df.index]
        sl = StockService._safe_list

        return {
            "dates": dates,
            "open": sl(df["Open"]),
            "high": sl(df["High"]),
            "low": sl(df["Low"]),
            "close": sl(df["Close"]),
            "volume": [int(v) for v in df["Volume"]],
            "sma_20": sl(df["SMA_20"]) if "SMA_20" in df else [],
            "sma_50": sl(df["SMA_50"]) if "SMA_50" in df else [],
            "rsi": sl(df["RSI"]) if "RSI" in df else [],
            "macd": sl(df["MACD"], 4) if "MACD" in df else [],
            "macd_signal": sl(df["MACD_signal"], 4) if "MACD_signal" in df else [],
            "bb_upper": sl(df["BB_upper"]) if "BB_upper" in df else [],
            "bb_lower": sl(df["BB_lower"]) if "BB_lower" in df else [],
        }
