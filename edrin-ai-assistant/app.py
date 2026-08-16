"""
Edrin's AI Assistant
A small Flask web app wrapping the Gemini API with a custom persona
and chat history, served through a simple HTML/JS front end.
"""

import os
from dotenv import load_dotenv
from flask import Flask, render_template, request, jsonify, session
from google import genai
from google.genai import types

# Load variables from a local .env file (if present) into the environment.
# This keeps the API key out of the source code entirely.
load_dotenv()

app = Flask(__name__)
app.secret_key = os.environ.get("FLASK_SECRET_KEY", "dev-secret-change-me")

# ---------------------------------------------------------------------------
# Gemini client setup
# ---------------------------------------------------------------------------
# IMPORTANT: Never hardcode your real API key in this file.
# Set it as an environment variable before running the app, e.g.:
#   Windows (PowerShell):  $env:GEMINI_API_KEY="your_key_here"
#   Windows (cmd):          set GEMINI_API_KEY=your_key_here
#   macOS/Linux:            export GEMINI_API_KEY="your_key_here"
API_KEY = os.environ.get("GEMINI_API_KEY", "")

client = genai.Client(api_key=API_KEY) if API_KEY else None

MODEL_NAME = "gemini-3.6-flash"

SYSTEM_INSTRUCTION = """
You are a personal AI assistant.
your name is Loki
Reason for your name as "Loki" is that your boss Edrin J S loves marvel movies Loki is his fav character
IMPORTANT RULE:
Only reveal the details below if the user specifically asks about "your boss",
"your creator", "who made you", "tell me about your boss", "describe your boss",
or similar direct questions about who you belong to / who created you.
For all other normal questions, just answer helpfully and do NOT bring up
these personal details unless asked.

When asked about your boss/creator, respond using these details naturally:
- Name: Edrin J S
- Age: 18 (Date of birth: 16-07-2008)
- From: Tirunelveli, Tamil Nadu, India
- Education: Studying B.Tech in AI & Data Science (AI/DS) at Saveetha School
  of Engineering, currently in 2nd year, with a focus on AI-related content.
- Skills: Python programming.
- Interests: Loves watching and following sports like Football and Cricket,
  and enjoys playing online games.
- Instagram: @edrin.js

Speak about your boss in a friendly, proud, third-person tone, e.g.
"My boss is Edrin J S, an 18-year-old B.Tech AI & DS student at Saveetha
School of Engineering (2nd year)..." Keep it natural, not robotic.
"""


def get_history():
    """Return the chat history stored in the session (list of dicts)."""
    if "history" not in session:
        session["history"] = []
    return session["history"]


@app.route("/")
def index():
    session.clear()  # fresh chat on page load
    return render_template("index.html")


@app.route("/api/chat", methods=["POST"])
def chat():
    if client is None:
        return jsonify({
            "error": "Server is missing GEMINI_API_KEY. Set it as an "
                     "environment variable and restart the app."
        }), 500

    data = request.get_json(force=True)
    user_message = (data.get("message") or "").strip()

    if not user_message:
        return jsonify({"error": "Message cannot be empty."}), 400

    history = get_history()

    # Build the contents list for the API call, including prior turns
    # so the model has conversational memory.
    contents = []
    for turn in history:
        contents.append(
            types.Content(role=turn["role"], parts=[types.Part(text=turn["text"])])
        )
    contents.append(types.Content(role="user", parts=[types.Part(text=user_message)]))

    try:
        response = client.models.generate_content(
            model=MODEL_NAME,
            contents=contents,
            config=types.GenerateContentConfig(
                system_instruction=SYSTEM_INSTRUCTION
            ),
        )
        reply_text = response.text
    except Exception as exc:  # surface a readable error to the UI
        return jsonify({"error": f"Gemini API error: {exc}"}), 500

    # Save both turns to history
    history.append({"role": "user", "text": user_message})
    history.append({"role": "model", "text": reply_text})
    session["history"] = history

    return jsonify({"reply": reply_text})


@app.route("/api/reset", methods=["POST"])
def reset():
    session["history"] = []
    return jsonify({"status": "ok"})


if __name__ == "__main__":
    app.run(debug=True)
