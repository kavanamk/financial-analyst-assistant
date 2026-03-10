"""
app/routes/api
~~~~~~~~~~~~~~
API blueprint package.

All four route modules are imported here so the app factory only needs
to call `register_api_blueprints(app)` — one clean import instead of four.

URL layout registered by the factory:
    /api/stock/*        → stock_bp
    /api/portfolio/*    → portfolio_bp
    /api/report/*       → report_bp
    /api/chat/*         → chat_bp
"""

from app.routes.stock     import stock_bp
from app.routes.portfolio import portfolio_bp
from app.routes.report    import report_bp
from app.routes.chat      import chat_bp


def register_api_blueprints(app):
    """Register every API blueprint onto *app* with its URL prefix."""
    app.register_blueprint(stock_bp,     url_prefix="/api/stock")
    app.register_blueprint(portfolio_bp, url_prefix="/api/portfolio")
    app.register_blueprint(report_bp,    url_prefix="/api/report")
    app.register_blueprint(chat_bp,      url_prefix="/api/chat")
