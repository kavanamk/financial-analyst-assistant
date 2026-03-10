"""PDF report generation API route — /api/report/*"""
import os
import json
from flask import Blueprint, request, jsonify
from app.services.stock_service import StockService
from app.services.dspy_service import DSPyService
from app.services.report_service import ReportService

report_bp = Blueprint("api_report", __name__)


@report_bp.route("/stock/<ticker>", methods=["GET"])
def generate_stock_report(ticker):
    """
    GET /api/report/stock/<ticker>?period=1y
    Fetches stock data, generates a DSPy AI narrative, then builds and saves
    a styled PDF report via ReportLab.

    Returns JSON with the filename and a download_url the client can open.
    The file is served by the main blueprint at GET /reports/<filename>.
    """
    period = request.args.get("period", "1y")
    try:
        ticker = ticker.upper()

        # ── Gather all data ──────────────────────────────────────────────────
        stock_info    = StockService.get_stock_info(ticker)
        ratios        = StockService.get_financial_ratios(ticker)
        df            = StockService.get_historical_data(ticker, period)
        df            = StockService.compute_indicators(df)
        price_summary = StockService.get_price_summary(df)

        # ── AI narrative via DSPy ────────────────────────────────────────────
        ai_analysis = DSPyService.analyze_stock(
            ticker=ticker,
            stock_info=json.dumps(stock_info, default=str),
            ratios=json.dumps(ratios, default=str),
            price_summary=json.dumps(price_summary, default=str),
        )

        # ── Build PDF ────────────────────────────────────────────────────────
        output_dir = os.getenv("REPORT_OUTPUT_DIR", "reports")
        filepath   = ReportService.generate_stock_report(
            ticker=ticker,
            stock_info=stock_info,
            ratios=ratios,
            price_summary=price_summary,
            ai_analysis=ai_analysis,
            output_dir=output_dir,
        )

        filename = os.path.basename(filepath)
        return jsonify({
            "success":      True,
            "ticker":       ticker,
            "filename":     filename,
            "download_url": f"/reports/{filename}",
        })
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 400
