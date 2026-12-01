"""
Simple WhatsApp chatbot (Meta WhatsApp Cloud API + Flask).
Edit the BUSINESS section below to match your business. No other changes needed.
"""
import os
import requests
from flask import Flask, request

app = Flask(__name__)

# ----- Settings (read from environment variables, see README) -----
VERIFY_TOKEN = os.environ.get("VERIFY_TOKEN", "change_me_verify_token")
ACCESS_TOKEN = os.environ.get("ACCESS_TOKEN", "")
PHONE_NUMBER_ID = os.environ.get("PHONE_NUMBER_ID", "")
API_VERSION = os.environ.get("API_VERSION", "v23.0")

# ----- EDIT THIS: your business details -----
BUSINESS = {
    "name": "My Business",
    "welcome": "Hi! 👋 Welcome to My Business. How can I help you today?",
    "prices": "Our prices:\n• Product A - ₹499\n• Product B - ₹999\n• Product C - ₹1,499",
    "hours": "We are open Monday to Saturday, 10 AM to 7 PM.",
    "address": "Our address: 123 Main Road, Chennai, Tamil Nadu.",
    "human": "Thanks! Our team will get back to you shortly during working hours. 🙏",
}

# Keywords that trigger an answer when the customer types free text
KEYWORDS = {
    "prices": ["price", "prices", "cost", "rate", "rates", "how much"],
    "hours": ["hours", "timing", "timings", "open", "close", "time"],
    "address": ["address", "location", "where", "map"],
    "human": ["human", "agent", "person", "call", "talk", "support", "help"],
}

API_URL = f"https://graph.facebook.com/{API_VERSION}/{PHONE_NUMBER_ID}/messages"
HEADERS = {
    "Authorization": f"Bearer {ACCESS_TOKEN}",
    "Content-Type": "application/json",
}


def send(payload):
    """Send a payload to the WhatsApp Cloud API and print errors if any."""
    r = requests.post(API_URL, headers=HEADERS, json=payload, timeout=15)
    if r.status_code >= 400:
        print("WhatsApp API error:", r.status_code, r.text)
    return r


def send_text(to, text):
    send({
        "messaging_product": "whatsapp",
        "to": to,
        "type": "text",
        "text": {"body": text},
    })


def send_menu(to):
    """Send the welcome message with 3 tappable buttons (WhatsApp allows max 3)."""
    send({
        "messaging_product": "whatsapp",
        "to": to,
        "type": "interactive",
        "interactive": {
            "type": "button",
            "body": {"text": BUSINESS["welcome"]},
            "action": {
                "buttons": [
                    {"type": "reply", "reply": {"id": "prices", "title": "Prices"}},
                    {"type": "reply", "reply": {"id": "hours", "title": "Opening hours"}},
                    {"type": "reply", "reply": {"id": "human", "title": "Talk to a person"}},
                ]
            },
        },
    })


def handle_choice(to, choice):
    """Reply based on the button tapped or the keyword found."""
    if choice in ("prices", "hours", "address", "human"):
        send_text(to, BUSINESS[choice])
        if choice == "human":
            # Shows in your server logs so you can follow up manually
            print(f"HANDOFF REQUESTED by {to}")
    else:
        send_menu(to)


def find_choice(text):
    text = text.lower()
    for choice, words in KEYWORDS.items():
        if any(w in text for w in words):
            return choice
    return None


@app.route("/", methods=["GET"])
def home():
    return "WhatsApp bot is running."


# Meta calls this once to verify your webhook
@app.route("/webhook", methods=["GET"])
def verify():
    mode = request.args.get("hub.mode")
    token = request.args.get("hub.verify_token")
    challenge = request.args.get("hub.challenge")
    if mode == "subscribe" and token == VERIFY_TOKEN:
        return challenge, 200
    return "Verification failed", 403


# Meta sends every incoming customer message here
@app.route("/webhook", methods=["POST"])
def receive():
    data = request.get_json(silent=True) or {}
    try:
        value = data["entry"][0]["changes"][0]["value"]
        messages = value.get("messages")
        if not messages:
            return "ok", 200  # status updates (delivered/read), nothing to do

        msg = messages[0]
        sender = msg["from"]
        msg_type = msg.get("type")

        if msg_type == "interactive":
            choice = msg["interactive"]["button_reply"]["id"]
            handle_choice(sender, choice)
        elif msg_type == "text":
            text = msg["text"]["body"]
            choice = find_choice(text)
            if choice:
                handle_choice(sender, choice)
            else:
                send_menu(sender)
        else:
            send_text(sender, "Sorry, I can only read text messages right now.")
            send_menu(sender)
    except Exception as e:
        print("Error handling webhook:", e)

    return "ok", 200  # always answer 200 so Meta doesn't keep retrying


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
