"""Conversational financial chatbot API route — /api/chat/*"""
from flask import Blueprint, request, jsonify
from app.services.dspy_service import DSPyService

chat_bp = Blueprint("api_chat", __name__)


@chat_bp.route("/", methods=["POST"])
def chat():
    """
    POST /api/chat/
    Body: {
        "question": "What is a P/E ratio?",
        "context":  "..."   # optional — pass stock/portfolio data to ground the answer
    }
    Forwards the question and optional context to the DSPy FinancialChatbot
    module (ChainOfThought over FinancialChatSignature) and returns the answer.
    """
    data     = request.get_json(silent=True) or {}
    question = data.get("question", "").strip()
    context  = data.get("context", "")

    if not question:
        return jsonify({"success": False, "error": "No question provided."}), 400

    try:
        answer = DSPyService.chat(question=question, context=context)
        return jsonify({
            "success":  True,
            "question": question,
            "answer":   answer,
        })
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 400
