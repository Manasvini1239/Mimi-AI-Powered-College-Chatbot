import os
from flask import Flask, jsonify, render_template, request

import db
from chatbot import CollegeChatbot

app = Flask(__name__)
bot = CollegeChatbot()
db.init()


@app.get("/")
def home():
    return render_template("index.html")


@app.post("/chat")
def chat():
    body = request.get_json(silent=True) or {}
    message = str(body.get("message", "")).strip()[:500]
    session_id = str(body.get("session_id", ""))[:64]
    if not message or not session_id:
        return jsonify(error="Type a question first."), 400

    answer, source = bot.chat(message, db.history(session_id))
    db.save(session_id, message, answer, source)
    return jsonify(answer=answer)


if __name__ == "__main__":
    app.run(port=5000)
