"""
chatbot.py - Core engine of the ShopEase support chatbot.

Pipeline:
  user text -> preprocess -> TF-IDF vectors -> Logistic Regression -> intent
  -> context handling (order-id slot, yes/no follow-ups) -> response

Run in console mode:  python chatbot.py
"""
import json
import random
import re
import os
from datetime import datetime

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import FeatureUnion, Pipeline

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
INTENTS_PATH = os.path.join(BASE_DIR, "intents.json")
LOG_PATH = os.path.join(BASE_DIR, "logs", "chat_log.jsonl")

# Below this probability the bot uses the fallback reply.
CONFIDENCE_THRESHOLD = 0.30
# Between CONFIDENCE_THRESHOLD and this value the bot asks "Did you mean ...?"
CLARIFY_THRESHOLD = 0.45

ORDER_ID_REGEX = re.compile(r"\b(?:ord)?[-#]?(\d{5,})\b", re.IGNORECASE)
YES_WORDS = {"yes", "yeah", "yep", "sure", "ok", "okay", "please", "yup", "y"}
NO_WORDS = {"no", "nope", "nah", "not now", "n"}


def preprocess(text: str) -> str:
                                                # Lowercase, remove punctuation and collapse whitespace.
    text = text.lower()
    text = re.sub(r"[^a-z0-9\s]", " ", text)
    return re.sub(r"\s+", " ", text).strip()


class SupportBot:
    def __init__(self, intents_path: str = INTENTS_PATH):
        with open(intents_path, encoding="utf-8") as f:
            data = json.load(f)
        self.intents = {i["tag"]: i for i in data["intents"]}
        self.fallbacks = data["fallback_responses"]
        self.model = self._train()

    # ---------- training ----------
    def _train(self) -> Pipeline:
        """Train an intent classifier from the patterns in intents.json."""
        texts, labels = [], []
        for intent in self.intents.values():
            for pattern in intent["patterns"]:
                texts.append(preprocess(pattern))
                labels.append(intent["tag"])
        # Word n-grams capture meaning; character n-grams tolerate typos.
        features = FeatureUnion([
            ("word", TfidfVectorizer(ngram_range=(1, 2))),
            ("char", TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 4))),
        ])
        model = Pipeline([
            ("features", features),
            ("clf", LogisticRegression(C=20, max_iter=1000)),
        ])
        model.fit(texts, labels)
        return model

    def predict(self, text: str):
        """Return (best_tag, confidence, ranked list of (tag, prob))."""
        probs = self.model.predict_proba([preprocess(text)])[0]
        ranked = sorted(zip(self.model.classes_, probs), key=lambda x: -x[1])
        return ranked[0][0], float(ranked[0][1]), ranked

    # ---------- conversation ----------
    @staticmethod
    def new_session() -> dict:
        """Per-user conversation state (context) plus the history."""
        return {"history": [], "pending_slot_intent": None,
                "pending_followup": None, "last_intent": None}

    def respond(self, text: str, session: dict) -> dict:
        """Generate a reply and update session context and history."""
        text = text.strip()
        if not text:
            reply, tag, conf = "Please type a message so I can help.", "empty", 1.0
        else:
            reply, tag, conf = self._decide(text, session)
        session["history"].append({
            "time": datetime.now().isoformat(timespec="seconds"),
            "user": text, "bot": reply, "intent": tag,
            "confidence": round(conf, 3)})
        self._log(session["history"][-1])
        return {"reply": reply, "intent": tag, "confidence": round(conf, 3)}

    def _decide(self, text, session):
        words = preprocess(text)
        order_match = ORDER_ID_REGEX.search(text)

        # 1) Slot filling: we asked for an order ID and the user supplied it.
        if session["pending_slot_intent"] and order_match:
            
            tag = session["pending_slot_intent"]
            session["pending_slot_intent"] = None
            return self._fill(tag, order_match.group(1)), tag, 1.0

        # 2) Yes/No answer to our last follow-up question.
        if session["pending_followup"]:
            follow = session["pending_followup"]
            if words in YES_WORDS:
                session["pending_followup"] = None
                return follow["yes"], "followup_yes", 1.0
            if words in NO_WORDS:
                session["pending_followup"] = None
                return follow["no"], "followup_no", 1.0
            session["pending_followup"] = None  # user moved on

        # 3) Normal intent recognition.
        tag, conf, ranked = self.predict(text)
        if conf < CONFIDENCE_THRESHOLD:
            session["pending_slot_intent"] = None
            return random.choice(self.fallbacks), "fallback", conf
        if conf < CLARIFY_THRESHOLD:
            return (f"I'm not fully sure. Did you mean "
                    f"'{tag.replace('_', ' ')}'? Please rephrase or give more detail."), "clarify", conf

        intent = self.intents[tag]
        session["last_intent"] = tag

        if intent.get("needs_order_id"):
            if order_match:
                return self._fill(tag, order_match.group(1)), tag, conf
            session["pending_slot_intent"] = tag
            return "Sure, I can help with that. Please share your order ID (e.g. 123456).", tag, conf

        reply = random.choice(intent["responses"])
        if "followup" in intent:
            reply += " " + intent["followup"]["question"]
            session["pending_followup"] = intent["followup"]
        return reply, tag, conf

    def _fill(self, tag, order_id):
        return random.choice(self.intents[tag]["responses"]).format(order_id=order_id)

    @staticmethod
    def _log(entry: dict):
        """Append each turn to a JSON-lines log file."""
        os.makedirs(os.path.dirname(LOG_PATH), exist_ok=True)
        with open(LOG_PATH, "a", encoding="utf-8") as f:
            f.write(json.dumps(entry) + "\n")


def run_console():
    bot = SupportBot()
    session = bot.new_session()
    print("ShopEase Support Bot (type 'quit' to exit, '/history' for the chat log)")
    while True:
        text = input("You: ")
        if text.lower() in {"quit", "exit"}:
            print("Bot: Goodbye!")
            break
        if text.strip() == "/history":
            for h in session["history"]:
                print(f"  [{h['time']}] You: {h['user']} | Bot: {h['bot']}")
            continue
        print("Bot:", bot.respond(text, session)["reply"])


if __name__ == "__main__":
    run_console()
