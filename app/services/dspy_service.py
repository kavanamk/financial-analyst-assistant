"""
DSPy AI Service
Defines DSPy Signatures and Modules for AI-driven financial reasoning.
Wraps OpenAI via DSPy to provide structured chain-of-thought analysis.
"""

import os
import dspy
from dotenv import load_dotenv

load_dotenv()


# ─── DSPy Signatures ─────────────────────────────────────────────────────────

class StockAnalysisSignature(dspy.Signature):
    """
    You are a senior financial analyst. Given stock data and financial ratios,
    provide a structured, insightful analysis including trend assessment,
    valuation opinion, risk factors, and a concise recommendation.
    """
    ticker: str = dspy.InputField(desc="Stock ticker symbol")
    stock_info: str = dspy.InputField(desc="JSON-formatted stock information")
    ratios: str = dspy.InputField(desc="JSON-formatted financial ratios")
    price_summary: str = dspy.InputField(desc="Price performance summary")
    analysis: str = dspy.OutputField(desc="Comprehensive stock analysis with trend, valuation, risks, and recommendation")


class PortfolioInsightSignature(dspy.Signature):
    """
    You are a portfolio manager. Given portfolio metrics and individual stock data,
    identify diversification issues, optimize suggestions, and provide actionable insights.
    """
    portfolio_data: str = dspy.InputField(desc="JSON portfolio metrics including weights, returns, and correlation")
    insight: str = dspy.OutputField(desc="Portfolio analysis with diversification assessment, risk commentary, and rebalancing suggestions")


class FinancialChatSignature(dspy.Signature):
    """
    You are a knowledgeable financial assistant. Answer the user's financial question
    clearly, accurately, and helpfully. Reference the provided context if relevant.
    """
    question: str = dspy.InputField(desc="User's financial question")
    context: str = dspy.InputField(desc="Optional financial context (stock data, portfolio info, market data)")
    answer: str = dspy.OutputField(desc="Clear, accurate, helpful financial answer")


class ReportNarrativeSignature(dspy.Signature):
    """
    You are a financial report writer. Generate a professional executive summary
    narrative suitable for a PDF financial report based on the provided data.
    """
    report_data: str = dspy.InputField(desc="JSON-formatted comprehensive financial data")
    ticker: str = dspy.InputField(desc="Stock ticker or portfolio name")
    narrative: str = dspy.OutputField(desc="Professional executive summary narrative for the financial report (3-5 paragraphs)")


class TrendDetectionSignature(dspy.Signature):
    """
    Analyze price and indicator data to detect key technical trends and signals.
    """
    technical_data: str = dspy.InputField(desc="Recent price, RSI, MACD, and moving average data")
    signals: str = dspy.OutputField(desc="Key technical signals detected: trend direction, momentum, support/resistance levels, and trading signals")


# ─── DSPy Modules ─────────────────────────────────────────────────────────────

class StockAnalyzer(dspy.Module):
    def __init__(self):
        super().__init__()
        self.analyze = dspy.ChainOfThought(StockAnalysisSignature)

    def forward(self, ticker, stock_info, ratios, price_summary):
        return self.analyze(
            ticker=ticker,
            stock_info=stock_info,
            ratios=ratios,
            price_summary=price_summary,
        )


class PortfolioInsighter(dspy.Module):
    def __init__(self):
        super().__init__()
        self.insight = dspy.ChainOfThought(PortfolioInsightSignature)

    def forward(self, portfolio_data):
        return self.insight(portfolio_data=portfolio_data)


class FinancialChatbot(dspy.Module):
    def __init__(self):
        super().__init__()
        self.answer = dspy.ChainOfThought(FinancialChatSignature)

    def forward(self, question, context="No additional context provided."):
        return self.answer(question=question, context=context)


class ReportNarrator(dspy.Module):
    def __init__(self):
        super().__init__()
        self.narrate = dspy.ChainOfThought(ReportNarrativeSignature)

    def forward(self, report_data, ticker):
        return self.narrate(report_data=report_data, ticker=ticker)


class TrendDetector(dspy.Module):
    def __init__(self):
        super().__init__()
        self.detect = dspy.ChainOfThought(TrendDetectionSignature)

    def forward(self, technical_data):
        return self.detect(technical_data=technical_data)


# ─── DSPy Service (Singleton-like) ────────────────────────────────────────────

class DSPyService:
    _initialized = False
    _stock_analyzer = None
    _portfolio_insighter = None
    _chatbot = None
    _report_narrator = None
    _trend_detector = None

    @classmethod
    def initialize(cls):
        if cls._initialized:
            return

        api_key = os.getenv("OPENAI_API_KEY")
        model = os.getenv("DSPY_MODEL", "gpt-4o-mini")

        if not api_key:
            print("[DSPy] WARNING: OPENAI_API_KEY not set. AI features will be unavailable.")
            return

        lm = dspy.LM(model=f"openai/{model}", api_key=api_key, max_tokens=1500)
        dspy.configure(lm=lm)

        cls._stock_analyzer = StockAnalyzer()
        cls._portfolio_insighter = PortfolioInsighter()
        cls._chatbot = FinancialChatbot()
        cls._report_narrator = ReportNarrator()
        cls._trend_detector = TrendDetector()
        cls._initialized = True
        print(f"[DSPy] Initialized with model: {model}")

    @classmethod
    def analyze_stock(cls, ticker: str, stock_info: str, ratios: str, price_summary: str) -> str:
        cls.initialize()
        if not cls._stock_analyzer:
            return "AI analysis unavailable: OpenAI API key not configured."
        try:
            result = cls._stock_analyzer(ticker=ticker, stock_info=stock_info, ratios=ratios, price_summary=price_summary)
            return result.analysis
        except Exception as e:
            return f"Analysis error: {str(e)}"

    @classmethod
    def analyze_portfolio(cls, portfolio_data: str) -> str:
        cls.initialize()
        if not cls._portfolio_insighter:
            return "AI analysis unavailable: OpenAI API key not configured."
        try:
            result = cls._portfolio_insighter(portfolio_data=portfolio_data)
            return result.insight
        except Exception as e:
            return f"Portfolio insight error: {str(e)}"

    @classmethod
    def chat(cls, question: str, context: str = "") -> str:
        cls.initialize()
        if not cls._chatbot:
            return "AI chat unavailable: OpenAI API key not configured."
        try:
            result = cls._chatbot(question=question, context=context or "No additional context provided.")
            return result.answer
        except Exception as e:
            return f"Chat error: {str(e)}"

    @classmethod
    def generate_narrative(cls, report_data: str, ticker: str) -> str:
        cls.initialize()
        if not cls._report_narrator:
            return "AI narrative unavailable: OpenAI API key not configured."
        try:
            result = cls._report_narrator(report_data=report_data, ticker=ticker)
            return result.narrative
        except Exception as e:
            return f"Narrative error: {str(e)}"

    @classmethod
    def detect_trends(cls, technical_data: str) -> str:
        cls.initialize()
        if not cls._trend_detector:
            return "Trend detection unavailable: OpenAI API key not configured."
        try:
            result = cls._trend_detector(technical_data=technical_data)
            return result.signals
        except Exception as e:
            return f"Trend detection error: {str(e)}"
