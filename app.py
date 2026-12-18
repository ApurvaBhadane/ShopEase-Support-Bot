"""app.py - Flask web interface for the ShopEase support bot."""
import uuid
import threading
import webbrowser
from flask import Flask, jsonify, render_template, request, session as flask_session

from chatbot import SupportBot

app = Flask(__name__)
app.secret_key = "change-this-secret-in-production"

bot = SupportBot()
SESSIONS = {}  # session id -> conversation state (context + history)


def get_state():
    """Return the conversation state for the current browser session."""
    sid = flask_session.setdefault("sid", str(uuid.uuid4()))
    return SESSIONS.setdefault(sid, bot.new_session())


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/chat", methods=["POST"])
def chat():
    message = (request.get_json(silent=True) or {}).get("message", "")
    return jsonify(bot.respond(message, get_state()))


@app.route("/history")
def history():
    return jsonify(get_state()["history"])


@app.route("/reset", methods=["POST"])
def reset():
    flask_session.pop("sid", None)
    return jsonify({"status": "cleared"})




if __name__ == "__main__":
    # Open the chat page in the default browser 1 second after the server starts
    threading.Timer(1, lambda: webbrowser.open("http://127.0.0.1:5000")).start()
    # use_reloader=False stops the browser from opening twice
    app.run(debug=True, use_reloader=False)
