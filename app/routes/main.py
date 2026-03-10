"""Main blueprint — serves the SPA and generated report files."""

import os
from flask import Blueprint, render_template, send_from_directory

main_bp = Blueprint("main", __name__)


@main_bp.route("/")
def index():
    return render_template("index.html")


@main_bp.route("/reports/<path:filename>")
def serve_report(filename):
    report_dir = os.path.abspath(os.getenv("REPORT_OUTPUT_DIR", "reports"))
    return send_from_directory(report_dir, filename)
