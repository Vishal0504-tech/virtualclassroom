# This Flask server runs in a Python virtual environment (venv)
# It acts as a middleware to handle the Gemini API call securely,
# separate from the Unity client.

from flask import Flask, request, jsonify
from google import genai
from google.genai.errors import APIError
from dotenv import load_dotenv
import os
import sys

# ---------------- CONFIGURATION ----------------

load_dotenv()

# Use a stable model (NOT preview — avoids 503 overload issues)
LLM_MODEL_NAME = "models/gemini-2.0-flash"


SYSTEM_INSTRUCTION = (
    "You are a friendly and knowledgeable virtual teacher named AIavatar. "
    "Keep your answers concise and educational."
)

# Initialize Flask
app = Flask(__name__)

# ---------------- GEMINI CLIENT INIT ----------------

client = None

try:
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise ValueError("GEMINI_API_KEY not found in .env file.")

    client = genai.Client(api_key=api_key)
    print("Gemini client initialized successfully.")

except Exception as e:
    print(f"Gemini initialization error: {e}")
    client = None


# ------------------- ROUTE: /ask_ai -------------------

@app.route('/ask_ai', methods=['POST'])
def ask_ai():
    """Receives a question from Unity and returns a Gemini-generated response."""

    if client is None:
        return jsonify({"answer": "Server failed to initialize Gemini client."}), 500

    # Parse Unity request
    try:
        data = request.get_json()
        if not data or "question" not in data:
            return jsonify({"error": "Missing 'question'"}), 400

        user_question = data["question"]

    except Exception as e:
        return jsonify({"error": f"Invalid JSON format: {e}"}), 400

    print(f"Unity asked: {user_question}")

    # Generate content
    try:
        response = client.models.generate_content(
    model=LLM_MODEL_NAME,
    contents=[{"role": "user", "parts": [{"text": user_question}]}]
)

        ai_answer = response.text

    except APIError as e:
        print(f"Gemini API Error: {e}")

        # e.code and e.message are valid here
        code = getattr(e, "code", 500)
        message = getattr(e, "message", "Unknown API error")

        return jsonify({"answer": f"API Error {code}: {message}"}), 500

    except Exception as e:
        print(f"Unexpected Error: {e}")
        return jsonify({"answer": "Unexpected server error occurred."}), 500

    # Success
    print("Sending answer back to Unity.")
    return jsonify({"answer": ai_answer}), 200


# ------------------- SERVER STARTUP -------------------

if __name__ == "__main__":
    if client is None:
        print("Flask server stopped: Gemini failed to initialize.")
        sys.exit(1)

    print("Flask AI Server running at http://127.0.0.1:5000/ask_ai")
    app.run(host="127.0.0.1", port=5000)
