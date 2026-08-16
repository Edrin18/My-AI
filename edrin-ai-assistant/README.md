# Edrin's AI Assistant

A small web-based AI chatbot built with Flask and the Gemini API.
It has a custom persona, remembers the conversation within a session,
and answers questions about "your boss" with details about Edrin J S.

## Features
- Web chat UI (HTML/CSS/JS) — no terminal needed
- Chat history / conversational memory per session
- Custom persona via Gemini's `system_instruction`
- Basic error handling (missing API key, empty messages, API failures)

## Project structure
```
edrin-ai-assistant/
├── app.py                # Flask backend + Gemini API calls
├── templates/
│   └── index.html        # Chat UI (HTML/CSS/JS)
├── requirements.txt
└── README.md
```

## Setup

1. Install dependencies:
   ```
   pip install -r requirements.txt
   ```

2. Create your API key file:
   - Copy `.env.example` and rename the copy to `.env`
   - Open `.env` and replace the placeholder with your real key:
     ```
     GEMINI_API_KEY=your_actual_key_here
     ```
   - Get a key from https://aistudio.google.com/apikey. If a key was ever
     pasted into chat, code, or a screenshot, revoke it there first and
     generate a new one.
   - `.env` is listed in `.gitignore` so it will never be committed to
     GitHub as long as you push this folder as-is.

3. Run the app:
   ```
   python app.py
   ```

4. Open your browser to:
   ```
   http://127.0.0.1:5000
   ```

## Notes
- Never hardcode your API key in `app.py` or commit it to GitHub — always
  use the environment variable shown above.
- Chat history is stored per browser session (Flask session, server-side)
  and resets when the page is refreshed or "Clear chat" is clicked.
- Model used: `gemini-3.6-flash` — update `MODEL_NAME` in `app.py` if you
  want to switch models.
