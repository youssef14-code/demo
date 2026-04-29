from flask import Flask, request
from chatbot import AlFakhrAssistant
import requests

app = Flask(__name__)

# 🧠 إنشاء البوت
bot = AlFakhrAssistant()

# رموز التحقق والوصول
VERIFY_TOKEN = "you3030"
PAGE_ACCESS_TOKEN = "EAAK43IyC0tABPypgQOvGLsErNAU1iOWlZAeCgTmUxxHZClrt2ZC1VWAWkQ8Y3TxlCKt0gjDqhme2Ix1h5tQNyBxka1RLZCSGvHrl7sVZCHko1nHYG9JrTySPrxyAtNMZACkU86ULZAZAZAaES4jdOrl6ACdegemw405ZBwJjZC9tMQl8QsSott6FpkJSMxZCBkqZA5TXPHmoaKEPRiPnTpcSokPP09PYCZCwZDZD"

@app.route("/", methods=["GET"])
def verify():
    token = request.args.get("hub.verify_token")
    challenge = request.args.get("hub.challenge")
    if token == VERIFY_TOKEN:
        return challenge
    return "Verification failed"

@app.route("/", methods=["POST"])
def webhook():
    data = request.get_json()
    print(data)
    if "entry" in data:
        for entry in data["entry"]:
            for messaging in entry.get("messaging", []):
                if messaging.get("message"):
                    sender_id = messaging["sender"]["id"]
                    user_text = messaging["message"].get("text", "")
                    bot_reply = bot.reply(sender_id, user_text)
                    send_message(sender_id, bot_reply)
    return "ok", 200

def send_message(recipient_id, text):
    url = "https://graph.facebook.com/v18.0/me/messages"
    params = {"access_token": PAGE_ACCESS_TOKEN}
    data = {"recipient": {"id": recipient_id}, "message": {"text": text}}
    requests.post(url, params=params, json=data)

if __name__ == "__main__":
    app.run(port=5000, debug=True)
