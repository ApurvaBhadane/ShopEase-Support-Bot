"""Evaluation: 26 diverse inputs (incl. typos, gibberish, multi-turn).
Run from the project folder:  python tests/test_bot.py
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from chatbot import SupportBot  # noqa: E402

bot = SupportBot()

# (user input, expected intent)
SINGLE_TURN = [
    ("hello", "greeting"),
    ("good morning", "greeting"),
    ("bye bye", "goodbye"),
    ("thanks a lot", "thanks"),
    ("what is your return policy", "return_policy"),
    ("can I send back a shirt I bought", "return_policy"),
    ("when will my money be refunded", "refund"),
    ("how much is the delivery charge", "shipping_info"),
    ("do you take UPI", "payment_methods"),
    ("is COD available", "payment_methods"),
    ("any coupon codes right now", "discounts"),
    ("i forgot my password", "account_help"),
    ("is this product in stock", "product_availability"),
    ("your customer care number please", "contact_support"),
    ("i want to talk to a real person", "human_agent"),
    ("what can you do", "bot_identity"),
    ("wher is my ordr", "order_status"),          # typos
    ("cancel my order 556677", "cancel_order"),    # order id in same message
    ("asdfgh qwerty", "fallback"),                 # gibberish
    ("what is the capital of France", "fallback"),  # out of scope
    ("tell me a joke about cricket", "fallback"),
]

passed = 0
total = 0
for text, expected in SINGLE_TURN:
    got = bot.respond(text, bot.new_session())["intent"]
    ok = got == expected
    passed += ok
    total += 1
    print(f"[{'PASS' if ok else 'FAIL'}] {text!r:45} expected={expected:20} got={got}")

# Multi-turn context tests
s = bot.new_session()
checks = []
r = bot.respond("where is my order", s)
checks.append(("asks for order id", "order ID" in r["reply"]))
r = bot.respond("it is 889900", s)
checks.append(("remembers intent, fills slot", "889900" in r["reply"]))
r = bot.respond("what is your return policy", s)
checks.append(("asks follow-up", "steps to start a return" in r["reply"]))
r = bot.respond("yes", s)
checks.append(("handles yes follow-up", "My Orders" in r["reply"]))
r = bot.respond("cancel order", s)
checks.append(("asks id for cancel", "order ID" in r["reply"]))
for name, ok in checks:
    passed += ok
    total += 1
    print(f"[{'PASS' if ok else 'FAIL'}] multi-turn: {name}")

print(f"\nResult: {passed}/{total} passed ({100 * passed / total:.0f}%)")
