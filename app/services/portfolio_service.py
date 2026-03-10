"""
Portfolio Analysis Service
Handles multi-asset portfolio construction, return computation,
correlation analysis, and basic mean-variance optimization.
"""

import numpy as np
import pandas as pd
from scipy.optimize import minimize
from app.services.stock_service import StockService


class PortfolioService:

    @staticmethod
    def get_portfolio_data(tickers: list, period: str = "1y") -> pd.DataFrame:
        """Fetch closing prices for all tickers and return aligned DataFrame."""
        prices = {}
        for ticker in tickers:
            try:
                df = StockService.get_historical_data(ticker, period)
                if not df.empty:
                    prices[ticker] = df["Close"]
            except Exception as e:
                print(f"[Portfolio] Could not fetch {ticker}: {e}")

        if not prices:
            return pd.DataFrame()

        portfolio_df = pd.DataFrame(prices).dropna()
        return portfolio_df

    @staticmethod
    def compute_returns(prices_df: pd.DataFrame) -> pd.DataFrame:
        """Compute daily log returns."""
        return np.log(prices_df / prices_df.shift(1)).dropna()

    @staticmethod
    def compute_portfolio_metrics(returns_df: pd.DataFrame, weights: np.ndarray) -> dict:
        """Given daily log returns and weights, compute portfolio performance metrics."""
        weights = np.array(weights)
        weights = weights / weights.sum()  # Normalize

        portfolio_return = np.sum(returns_df.mean() * weights) * 252
        portfolio_vol = np.sqrt(np.dot(weights.T, np.dot(returns_df.cov() * 252, weights)))
        sharpe = portfolio_return / portfolio_vol if portfolio_vol != 0 else 0

        return {
            "annual_return": round(float(portfolio_return * 100), 2),
            "annual_volatility": round(float(portfolio_vol * 100), 2),
            "sharpe_ratio": round(float(sharpe), 3),
        }

    @staticmethod
    def correlation_matrix(returns_df: pd.DataFrame) -> dict:
        """Compute correlation matrix between assets."""
        corr = returns_df.corr().round(3)
        return {
            "tickers": list(corr.columns),
            "matrix": corr.values.tolist(),
        }

    @staticmethod
    def optimize_portfolio(returns_df: pd.DataFrame, objective: str = "sharpe") -> dict:
        """
        Mean-variance portfolio optimization.
        objective: 'sharpe' | 'min_volatility' | 'max_return'
        Returns optimal weights and metrics.
        """
        n = len(returns_df.columns)
        tickers = list(returns_df.columns)
        mean_returns = returns_df.mean() * 252
        cov_matrix = returns_df.cov() * 252

        def neg_sharpe(weights):
            p_ret = np.sum(mean_returns * weights)
            p_vol = np.sqrt(np.dot(weights.T, np.dot(cov_matrix, weights)))
            return -p_ret / p_vol if p_vol != 0 else 0

        def portfolio_vol(weights):
            return np.sqrt(np.dot(weights.T, np.dot(cov_matrix, weights)))

        def neg_return(weights):
            return -np.sum(mean_returns * weights)

        objective_fn = {
            "sharpe": neg_sharpe,
            "min_volatility": portfolio_vol,
            "max_return": neg_return,
        }.get(objective, neg_sharpe)

        constraints = [{"type": "eq", "fun": lambda x: np.sum(x) - 1}]
        bounds = tuple((0.0, 1.0) for _ in range(n))
        x0 = np.array([1.0 / n] * n)

        result = minimize(
            objective_fn,
            x0,
            method="SLSQP",
            bounds=bounds,
            constraints=constraints,
        )

        if not result.success:
            # Fall back to equal weights
            optimal_weights = x0
        else:
            optimal_weights = result.x

        metrics = PortfolioService.compute_portfolio_metrics(returns_df, optimal_weights)

        return {
            "tickers": tickers,
            "weights": {t: round(float(w), 4) for t, w in zip(tickers, optimal_weights)},
            "weights_pct": {t: round(float(w * 100), 2) for t, w in zip(tickers, optimal_weights)},
            "metrics": metrics,
            "objective": objective,
        }

    @staticmethod
    def efficient_frontier(returns_df: pd.DataFrame, n_points: int = 50) -> dict:
        """
        Compute the efficient frontier by sampling random portfolios.
        Returns lists of returns, volatilities, and sharpe ratios for plotting.
        """
        n = len(returns_df.columns)
        mean_returns = returns_df.mean() * 252
        cov_matrix = returns_df.cov() * 252

        results = {"returns": [], "volatilities": [], "sharpe_ratios": [], "weights": []}

        for _ in range(max(n_points * 20, 1000)):
            w = np.random.random(n)
            w /= w.sum()

            p_ret = float(np.sum(mean_returns * w) * 100)
            p_vol = float(np.sqrt(np.dot(w.T, np.dot(cov_matrix, w))) * 100)
            sharpe = p_ret / p_vol if p_vol != 0 else 0

            results["returns"].append(round(p_ret, 2))
            results["volatilities"].append(round(p_vol, 2))
            results["sharpe_ratios"].append(round(sharpe, 3))
            results["weights"].append(w.tolist())

        return results

    @staticmethod
    def portfolio_summary(tickers: list, weights: list, period: str = "1y") -> dict:
        """Full portfolio summary: metrics, correlation, individual performance."""
        prices_df = PortfolioService.get_portfolio_data(tickers, period)
        if prices_df.empty:
            return {"error": "Could not fetch data for portfolio tickers."}

        # Align tickers to what was actually fetched
        available = list(prices_df.columns)
        weights_map = dict(zip(tickers, weights))
        aligned_weights = np.array([weights_map.get(t, 0) for t in available])
        aligned_weights = aligned_weights / aligned_weights.sum()

        returns_df = PortfolioService.compute_returns(prices_df)
        metrics = PortfolioService.compute_portfolio_metrics(returns_df, aligned_weights)
        correlation = PortfolioService.correlation_matrix(returns_df)

        # Individual stock performance
        individual = {}
        for ticker in available:
            stock_returns = returns_df[ticker]
            total_return = float((prices_df[ticker].iloc[-1] / prices_df[ticker].iloc[0] - 1) * 100)
            individual[ticker] = {
                "total_return_pct": round(total_return, 2),
                "annual_vol": round(float(stock_returns.std() * np.sqrt(252) * 100), 2),
                "weight_pct": round(float(weights_map.get(ticker, 0) * 100), 2),
            }

        return {
            "tickers": available,
            "weights": {t: round(float(w), 4) for t, w in zip(available, aligned_weights)},
            "portfolio_metrics": metrics,
            "individual_stocks": individual,
            "correlation": correlation,
            "period": period,
        }
