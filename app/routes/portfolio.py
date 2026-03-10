"""Portfolio analysis API routes — /api/portfolio/*"""
import json
from flask import Blueprint, request, jsonify
from app.services.portfolio_service import PortfolioService
from app.services.dspy_service import DSPyService

portfolio_bp = Blueprint("api_portfolio", __name__)


@portfolio_bp.route("/analyze", methods=["POST"])
def analyze_portfolio():
    """
    POST /api/portfolio/analyze
    Body: {
        "tickers":  ["AAPL", "MSFT", "GOOGL"],
        "weights":  [0.4, 0.35, 0.25],   # optional — equal weights used if omitted
        "period":   "1y"                  # optional — defaults to 1y
    }
    Returns portfolio metrics, per-holding stats, correlation matrix,
    and a DSPy-generated AI insight.
    """
    data = request.get_json(silent=True) or {}
    tickers = data.get("tickers", [])
    period  = data.get("period", "1y")

    if not tickers:
        return jsonify({"success": False, "error": "No tickers provided."}), 400

    weights = data.get("weights") or [1 / len(tickers)] * len(tickers)

    if len(weights) != len(tickers):
        return jsonify({
            "success": False,
            "error": f"weights length ({len(weights)}) must match tickers length ({len(tickers)})."
        }), 400

    try:
        summary = PortfolioService.portfolio_summary(tickers, weights, period)

        if "error" in summary:
            return jsonify({"success": False, "error": summary["error"]}), 400

        ai_insight = DSPyService.analyze_portfolio(
            portfolio_data=json.dumps(summary, default=str)
        )

        return jsonify({
            "success":    True,
            "portfolio":  summary,
            "ai_insight": ai_insight,
        })
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 400


@portfolio_bp.route("/optimize", methods=["POST"])
def optimize_portfolio():
    """
    POST /api/portfolio/optimize
    Body: {
        "tickers":   ["AAPL", "MSFT", "NVDA"],
        "objective": "sharpe",   # sharpe | min_volatility | max_return
        "period":    "1y"
    }
    Returns optimal weights and resulting portfolio metrics.
    """
    data      = request.get_json(silent=True) or {}
    tickers   = data.get("tickers", [])
    objective = data.get("objective", "sharpe")
    period    = data.get("period", "1y")

    if not tickers:
        return jsonify({"success": False, "error": "No tickers provided."}), 400

    valid_objectives = {"sharpe", "min_volatility", "max_return"}
    if objective not in valid_objectives:
        return jsonify({
            "success": False,
            "error": f"Invalid objective '{objective}'. Choose from: {', '.join(valid_objectives)}."
        }), 400

    try:
        prices_df = PortfolioService.get_portfolio_data(tickers, period)
        if prices_df.empty:
            return jsonify({"success": False, "error": "Could not fetch portfolio data."}), 400

        returns_df = PortfolioService.compute_returns(prices_df)
        result     = PortfolioService.optimize_portfolio(returns_df, objective)

        return jsonify({"success": True, "optimization": result})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 400


@portfolio_bp.route("/frontier", methods=["POST"])
def efficient_frontier():
    """
    POST /api/portfolio/frontier
    Body: {
        "tickers": ["AAPL", "MSFT", "GOOGL"],
        "period":  "1y"
    }
    Returns Monte Carlo-simulated portfolio points (return, volatility, sharpe)
    suitable for plotting the efficient frontier.
    """
    data    = request.get_json(silent=True) or {}
    tickers = data.get("tickers", [])
    period  = data.get("period", "1y")

    if not tickers:
        return jsonify({"success": False, "error": "No tickers provided."}), 400

    try:
        prices_df  = PortfolioService.get_portfolio_data(tickers, period)
        if prices_df.empty:
            return jsonify({"success": False, "error": "Could not fetch portfolio data."}), 400

        returns_df = PortfolioService.compute_returns(prices_df)
        frontier   = PortfolioService.efficient_frontier(returns_df)

        return jsonify({"success": True, "frontier": frontier})
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 400
