# ShopEase Support Bot (AI Chatbot - Task 1)

An intent-based customer support chatbot for a fictional online store.
It understands user messages with TF-IDF + Logistic Regression, remembers context
across turns, falls back gracefully, and logs every conversation.

## Features (mapped to the handbook)
| Requirement | Where |
|---|---|
| 10+ intents (15 included) | `intents.json` |
| Natural language processing | `preprocess()` + TF-IDF word and character n-grams (handles typos) in `chatbot.py` |
| Multi-turn context | Order-ID slot filling and yes/no follow-ups (`_decide()` in `chatbot.py`) |
| Fallback response | Confidence below 0.30 gives a fallback; 0.30-0.45 asks "Did you mean...?" |
| Chat interface | Flask web UI (`app.py`, `templates/index.html`) and console mode |
| Conversation history | In-session history (`/history` route, `/history` console command) and `logs/chat_log.jsonl` |
| 20+ tests | `tests/test_bot.py` (26 checks) |

## Setup
```bash
python -m venv venv
venv\Scripts\activate        # Windows  (Mac/Linux: source venv/bin/activate)
pip install -r requirements.txt
```

## Run
Web UI: `python app.py` then open http://127.0.0.1:5000
Console: `python chatbot.py`
Tests: `python tests/test_bot.py`

## How it works
1. `intents.json` holds each intent's sample utterances (`patterns`) and `responses`.
2. At startup the bot lowercases and cleans the patterns, converts them to TF-IDF vectors
   (word 1-2 grams plus character 2-4 grams) and trains a Logistic Regression classifier.
3. For each message it predicts an intent with a probability.
4. Context rules run first: if the bot asked for an order ID, the next message fills it;
   if it asked a yes/no question, the next "yes"/"no" is answered.
5. Low confidence triggers a clarification question or the fallback reply.

## Adding a new intent
Add an object to `intents.json` with `tag`, `patterns` (6+ examples) and `responses`, then restart. No code changes needed.

## Project structure
```
chatbot.py      bot engine (training, prediction, context, logging)
app.py          Flask web server
intents.json    intent dataset
templates/      chat UI
tests/          evaluation script
logs/           conversation logs (created at runtime)
```
