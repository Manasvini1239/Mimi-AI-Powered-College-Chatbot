import re
import sqlite3
import requests
from flask import Flask, request

KEY = input("Paste your Gemini key (or press Enter): ").strip()
URL = "https://generativelanguage.googleapis.com/v1beta/models/gemini-3.5-flash-lite:generateContent"

with open("college_data.txt", encoding="utf-8") as f:
    DATA = f.read()

db = sqlite3.connect("mimi.db", check_same_thread=False)
db.execute("CREATE TABLE IF NOT EXISTS chats (question TEXT, answer TEXT)")

PAGE = """
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Mimi | Your College Buddy</title>
<link href="https://fonts.googleapis.com/css2?family=Nunito:wght@400;600;800&display=swap" rel="stylesheet">
<style>
* { box-sizing:border-box; }
body {
    margin:0; height:100vh; overflow:hidden; color:#f4f3ff;
    font-family:Nunito,"Segoe UI",sans-serif;
    background:
        radial-gradient(ellipse at 15% 20%, #5b3fd1aa, transparent 45%),
        radial-gradient(ellipse at 85% 15%, #0fb5ae88, transparent 45%),
        radial-gradient(ellipse at 70% 95%, #e0559a77, transparent 50%),
        #0b0d24;
    display:flex; align-items:center; justify-content:center; gap:50px; padding:20px;
}
.star { position:fixed; width:3px; height:3px; border-radius:50%; background:white; animation:twinkle 3s infinite; z-index:-1; }
@keyframes twinkle { 50% { opacity:.15; } }

.buddy { width:240px; text-align:center; }
.bubble { background:white; color:#2a2352; padding:12px 16px; border-radius:18px; font-weight:800; margin-bottom:24px; }
.bot-body { animation:float 4s ease-in-out infinite; }
@keyframes float { 50% { transform:translateY(-12px); } }
.antenna { width:4px; height:24px; background:#b9adff; margin:auto; position:relative; }
.antenna::before { content:""; position:absolute; top:-12px; left:-6px; width:16px; height:16px; border-radius:50%; background:#5ff2df; box-shadow:0 0 18px #5ff2df; }
.head { width:170px; height:135px; margin:auto; border-radius:55px; background:linear-gradient(160deg,#ffffff,#c9c0ff); padding:20px 16px; box-shadow:0 0 40px #8d75ff88; }
.face { height:95px; border-radius:36px; background:#171538; position:relative; }
.eye { position:absolute; top:30px; width:18px; height:24px; border-radius:50%; background:#5ff2df; box-shadow:0 0 12px #5ff2df; animation:blink 4s infinite; }
.eye.l { left:32px; }
.eye.r { right:32px; }
@keyframes blink { 0%,92%,100% { transform:scaleY(1); } 96% { transform:scaleY(.1); } }
.mouth { position:absolute; left:58px; top:58px; width:22px; height:11px; border-radius:0 0 22px 22px; background:#ff8fc4; }
.talking .mouth { animation:talk .35s infinite alternate; }
@keyframes talk { to { height:20px; } }
.belly { width:105px; height:70px; margin:8px auto 0; border-radius:28px 28px 45px 45px; background:linear-gradient(160deg,#ffffff,#c9c0ff); font-size:30px; line-height:70px; color:#ff6fb1; }

.chat { width:100%; max-width:620px; height:min(92vh,720px); display:flex; flex-direction:column; background:#ffffff14; border:1px solid #ffffff33; border-radius:28px; backdrop-filter:blur(18px); overflow:hidden; }
header { padding:18px 24px; border-bottom:1px solid #ffffff22; }
header h1 { margin:0; font-size:24px; font-weight:800; }
header p { margin:2px 0 0; font-size:13px; color:#c7c3ee; }
#log { flex:1; overflow-y:auto; padding:20px; display:flex; flex-direction:column; gap:14px; }
.message { max-width:82%; padding:12px 17px; border-radius:20px; line-height:1.6; font-size:15px; white-space:pre-wrap; }
.bot { align-self:flex-start; background:#ffffff; color:#27224a; border-bottom-left-radius:6px; }
.me { align-self:flex-end; background:linear-gradient(135deg,#7c5cff,#e0559a); border-bottom-right-radius:6px; }
.chips { display:flex; flex-wrap:wrap; gap:8px; padding:0 20px 14px; }
.chips button { background:#ffffff18; border:1px solid #ffffff44; color:white; border-radius:20px; padding:7px 14px; font:inherit; font-size:13px; cursor:pointer; }
.chips button:hover { background:#ffffff33; }
form { display:flex; gap:10px; padding:0 20px 20px; }
input { flex:1; min-width:0; border:1px solid #ffffff44; background:#0b0d2499; color:white; border-radius:25px; padding:13px 20px; font:inherit; }
form button { border:0; border-radius:25px; padding:0 24px; background:#5ff2df; color:#11143a; font:inherit; font-weight:800; cursor:pointer; }
button:focus-visible, input:focus-visible { outline:2px solid #5ff2df; outline-offset:2px; }
@media (max-width:850px) { .buddy { display:none; } body { padding:10px; } }
@media (prefers-reduced-motion:reduce) { * { animation:none !important; } }
</style>
</head>
<body>

<div class="buddy" id="buddy">
    <div class="bubble" id="bubble" aria-live="polite">Hi, I'm Mimi! What's on your mind?</div>
    <div class="bot-body">
        <div class="antenna"></div>
        <div class="head"><div class="face">
            <div class="eye l"></div><div class="eye r"></div><div class="mouth"></div>
        </div></div>
        <div class="belly">&#9829;</div>
    </div>
</div>

<main class="chat">
    <header>
        <h1>Mimi</h1>
        <p>Your college buddy for quick answers</p>
    </header>
    <div id="log" aria-live="polite">
        <div class="message bot">Hey there! Ask me about fees, courses, hostel, library or campus life.</div>
    </div>
    <div class="chips">
        <button onclick="ask('What are the college fees?')">Fees</button>
        <button onclick="ask('Tell me about hostel facilities')">Hostel</button>
        <button onclick="ask('What are the library timings?')">Library</button>
        <button onclick="ask('Tell me about the cafeteria')">Cafeteria</button>
        <button onclick="ask('Tell me about courses')">Courses</button>
    </div>
    <form id="f">
        <input id="q" placeholder="Type your question" aria-label="Your question" autocomplete="off">
        <button>Send</button>
    </form>
</main>

<script>
for (let i = 0; i < 60; i++) {
    const s = document.createElement("span");
    s.className = "star";
    s.style.left = Math.random() * 100 + "vw";
    s.style.top = Math.random() * 100 + "vh";
    s.style.animationDelay = Math.random() * 3 + "s";
    document.body.appendChild(s);
}

const log = document.getElementById("log");
const q = document.getElementById("q");
const buddy = document.getElementById("buddy");
const bubble = document.getElementById("bubble");

function add(text, cls) {
    const div = document.createElement("div");
    div.className = "message " + cls;
    div.textContent = text;
    log.appendChild(div);
    log.scrollTop = log.scrollHeight;
    return div;
}

async function ask(message) {
    if (!message.trim()) return;
    q.value = "";
    add(message, "me");
    const reply = add("Typing...", "bot");
    buddy.classList.add("talking");
    bubble.textContent = "Let me check that...";
    try {
        const res = await fetch("/chat", {
            method: "POST",
            headers: {"Content-Type": "application/json"},
            body: JSON.stringify({message})
        });
        if (!res.ok) throw new Error("Request failed");
        reply.textContent = (await res.json()).answer;
        bubble.textContent = "There you go!";
    } catch (error) {
        reply.textContent = "I couldn't connect. Please try again.";
        bubble.textContent = "Something went wrong.";
    }
    log.scrollTop = log.scrollHeight;
    setTimeout(() => buddy.classList.remove("talking"), 1500);
}

document.getElementById("f").onsubmit = function (e) {
    e.preventDefault();
    ask(q.value.trim());
};
</script>
</body>
</html>
"""


def words(text):
    skip = {"the", "are", "what", "there", "and", "for",
            "how", "about", "college"}
    return {
        w.rstrip("s")
        for w in re.findall(r"[a-z]+", text.lower())
        if len(w) > 2 and w not in skip
    }


def simple_answer(question):
    if question.lower().strip(" !.") in ("hi", "hii", "hello", "hey"):
        return "Hey! What would you like to know about the college?"

    blocks = [b.strip() for b in DATA.split("\n\n") if b.strip()]
    best = max(blocks, key=lambda b: len(words(question) & words(b)), default="")

    if words(question) & words(best):
        return best
    return "Sorry, I don't have that information yet."


def reply_to(question):
    if KEY:
        try:
            prompt = (
                "You are Mimi, a warm and friendly college assistant for adult students. "
                "Reply clearly and concisely in plain text. "
                "Use only the following information for college facts:\n"
                + DATA + "\nStudent: " + question
            )
            r = requests.post(
                URL,
                headers={"x-goog-api-key": KEY},
                json={"contents": [{"parts": [{"text": prompt}]}]},
                timeout=30
            )
            r.raise_for_status()
            return r.json()["candidates"][0]["content"]["parts"][0]["text"]
        except Exception as e:
            print("Gemini problem:", e)

    return simple_answer(question)


app = Flask(__name__)


@app.get("/")
def home():
    return PAGE


@app.post("/chat")
def chat():
    question = request.get_json()["message"]
    answer = reply_to(question)
    db.execute("INSERT INTO chats VALUES (?, ?)", (question, answer))
    db.commit()
    return {"answer": answer}


if __name__ == "__main__":
    app.run(port=5001, debug=False)
