"""
Flask Application Factory
"""

import os
from flask import Flask
from flask_cors import CORS
from dotenv import load_dotenv

load_dotenv()


def create_app():
    app = Flask(__name__, template_folder="template")
    app.secret_key = os.getenv("FLASK_SECRET_KEY", "dev-secret-change-in-prod")

    CORS(app)

    # Ensure report output directory exists
    os.makedirs(os.getenv("REPORT_OUTPUT_DIR", "reports"), exist_ok=True)

    # Register blueprints
    from app.routes.main import main_bp
    from app.routes import register_api_blueprints

    app.register_blueprint(main_bp)
    register_api_blueprints(app)

    return app
