"""Stock data API routes — /api/stock/*"""
import json
from flask import Blueprint, request, jsonify
from app.services.stock_service import StockService
from app.services.dspy_service import DSPyService

stock_bp = Blueprint("api_stock", __name__)


@stock_bp.route("/info/<ticker>")
def stock_info(ticker):
    """
    GET /api/stock/info/<ticker>
    Returns basic stock information and current price.
    """
    try:
        info = StockService.get_stock_info(ticker.upper())
        return jsonify({"success": True, "data": info})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 400


@stock_bp.route("/chart/<ticker>")
def chart_data(ticker):
    """
    GET /api/stock/chart/<ticker>?period=1y
    Returns OHLCV data plus computed technical indicators for charting.
    period options: 1d, 5d, 1mo, 3mo, 6mo, 1y, 2y, 5y, 10y, ytd, max
    """
    period = request.args.get("period", "1y")
    try:
        data = StockService.get_chart_data(ticker.upper(), period)
        return jsonify({"success": True, "data": data})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 400


@stock_bp.route("/ratios/<ticker>")
def financial_ratios(ticker):
    """
    GET /api/stock/ratios/<ticker>
    Returns valuation, profitability, liquidity, and growth ratios.
    """
    try:
        ratios = StockService.get_financial_ratios(ticker.upper())
        return jsonify({"success": True, "data": ratios})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 400


@stock_bp.route("/analyze/<ticker>")
def analyze_stock(ticker):
    """
    GET /api/stock/analyze/<ticker>?period=1y
    Full AI-powered stock analysis: info, ratios, price summary,
    DSPy-generated narrative analysis, and technical trend signals.
    """
    period = request.args.get("period", "1y")
    try:
        ticker = ticker.upper()

        stock_info  = StockService.get_stock_info(ticker)
        ratios      = StockService.get_financial_ratios(ticker)
        df          = StockService.get_historical_data(ticker, period)
        df          = StockService.compute_indicators(df)
        price_summary = StockService.get_price_summary(df)

        # AI narrative via DSPy ChainOfThought
        ai_analysis = DSPyService.analyze_stock(
            ticker=ticker,
            stock_info=json.dumps(stock_info, default=str),
            ratios=json.dumps(ratios, default=str),
            price_summary=json.dumps(price_summary, default=str),
        )

        # Technical trend signal detection (last 10 candles)
        recent = df.tail(10)
        tech_data = {
            "close":  recent["Close"].round(2).tolist(),
            "rsi":    recent["RSI"].round(2).tolist()    if "RSI"   in recent.columns else [],
            "macd":   recent["MACD"].round(4).tolist()   if "MACD"  in recent.columns else [],
            "sma_20": recent["SMA_20"].round(2).tolist() if "SMA_20" in recent.columns else [],
            "sma_50": recent["SMA_50"].round(2).tolist() if "SMA_50" in recent.columns else [],
        }
        trend_signals = DSPyService.detect_trends(technical_data=json.dumps(tech_data))

        return jsonify({
            "success":       True,
            "ticker":        ticker,
            "stock_info":    stock_info,
            "ratios":        ratios,
            "price_summary": price_summary,
            "ai_analysis":   ai_analysis,
            "trend_signals": trend_signals,
        })
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 400
