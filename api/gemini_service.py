# api/gemini_service.py
"""
Thin wrapper around the Google Generative AI SDK.
Sends the full conversation history so Gemini has context.
"""
import google.generativeai as genai
from django.conf import settings


def get_gemini_response(conversation_history: list[dict], user_message: str) -> str:
    """
    Args:
        conversation_history: list of {"role": "user"|"model", "parts": [str]} dicts
                              representing previous turns (oldest first).
        user_message: the new user prompt.

    Returns:
        The model's reply as a plain string.
    """
    genai.configure(api_key=settings.GEMINI_API_KEY)

    model = genai.GenerativeModel(
        model_name=settings.GEMINI_MODEL,
        system_instruction=(
            "You are a helpful, friendly AI assistant. "
            "Answer clearly and concisely. "
            "Use markdown formatting where it aids readability."
        ),
    )

    # Build history for multi-turn chat
    chat = model.start_chat(history=conversation_history)
    response = chat.send_message(user_message)
    return response.text
