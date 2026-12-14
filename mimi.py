import re
import sqlite3
import requests
from flask import Flask, request

KEY = input("Paste your Gemini key (or just press Enter): ").strip()
URL = "https://generativelanguage.googleapis.com/v1beta/models/gemini-3.5-flash-lite:generateContent"
DATA = open("college_data.txt", encoding="utf-8").read()

db = sqlite3.connect("mimi.db", check_same_thread=False)
db.execute("CREATE TABLE IF NOT EXISTS chats (question TEXT, answer TEXT)")

PAGE = """<!doctype html><meta charset="utf-8"><title>Mimi</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<style>
*{box-sizing:border-box}
body{font-family:'Comic Sans MS',system-ui;color:#5a3560;margin:0;min-height:100vh;background:linear-gradient(135deg,#ffd6e8,#e8dcff,#d4f0ff)}
.box{max-width:430px;margin:14px auto;background:#fff7fb;border:5px solid #ff9ec4;border-radius:40px;overflow:hidden;box-shadow:0 14px 35px #d66a9a66}
header{padding:12px;text-align:center;color:#fff;background:linear-gradient(90deg,#ff8fb8,#c9a7ff);border-bottom:6px dotted #fff}
.face{font-size:40px;background:#fff;width:68px;height:68px;line-height:68px;border-radius:50%;margin:auto;animation:bounce 2s infinite}
h2{margin:4px 0 0;font-size:28px}
header small{font-size:14px}
#log{height:46vh;overflow-y:auto;padding:14px;display:flex;flex-direction:column;gap:14px;background-image:radial-gradient(#ffc2d9 3px,transparent 4px),radial-gradient(#d8c2ff 3px,transparent 4px);background-size:44px 44px;background-position:0 0,22px 22px}
p{margin:0;padding:11px 16px;background:#f1e8ff;border:2px solid #d8c2ff;border-radius:22px 22px 22px 4px;box-shadow:0 4px 0 #e3d4ff;align-self:flex-start;max-width:82%;white-space:pre-wrap;animation:pop .3s}
p::before{content:"🐰 "}
p.me{background:#ffd1e3;border-color:#ff9ec4;border-radius:22px 22px 4px 22px;box-shadow:0 4px 0 #ffb0ce;align-self:flex-end}
p.me::before{content:"🌸 "}
#chips{display:flex;flex-wrap:wrap;justify-content:center;gap:8px;padding:10px;background:#ffe3ef;border-top:6px dotted #fff}
form{display:flex;gap:8px;padding:0 12px 14px;background:#ffe3ef}
input,button{font:inherit;color:inherit;background:#fff;border:3px solid #ff9ec4;border-radius:30px;padding:8px 14px}
input{flex:1;min-width:0}
button{cursor:pointer;transition:transform .2s}
button:hover{transform:rotate(-4deg) scale(1.08)}
form button{background:#ff8fb8;color:#fff}
.side{position:fixed;top:0;bottom:0;width:calc(50% - 230px);display:flex;flex-direction:column;justify-content:space-around;align-items:center;font-size:40px;pointer-events:none}
.left{left:0}
.right{right:0}
.side b{font-size:110px;animation:bounce 2s infinite}
.side span{animation:bounce 3s infinite}
.side em{font-size:18px;font-style:normal;background:#fff;border:3px solid #ff9ec4;border-radius:20px;padding:8px 14px}
@keyframes pop{from{transform:scale(.6);opacity:0}}
@keyframes bounce{50%{transform:translateY(-12px) rotate(6deg)}}
@media (max-width:800px){.side{display:none}}
</style>
<div class="side left"><span>🌸</span><em>Hi bestie! 💕</em><b>🐰</b><span>🍓</span><span>⭐</span></div>
<div class="side right"><span>🎀</span><b>🐰</b><em>Ask me anything ✨</em><span>🧁</span><span>🌈</span></div>
<div class="box">
<header><div class="face">🐰</div><h2>🎀 Mimi 🎀</h2><small>✨ your cute college buddy ✨</small></header>
<div id="log"><p>Hiii! I'm Mimi 🌷 Ask me about college.</p></div>
<div id="chips"><button>💰 Fees</button><button>🏠 Hostel</button><button>📚 Library</button><button>🍔 Cafeteria</button><button>🎓 Courses</button></div>
<form id="f"><input id="q" placeholder="Type something sweet..." autocomplete="off"><button>Send 💌</button></form>
</div>
<script>
const log = document.getElementById("log"), q = document.getElementById("q");
function add(text, cls) {
  const p = document.createElement("p");
  p.textContent = text;
  p.className = cls || "";
  log.append(p);
  p.scrollIntoView({block: "nearest"});
  return p;
}
async function ask(message) {
  if (!message) return;
  q.value = "";
  add(message, "me");
  const reply = add("Mimi is typing 💭");
  try {
    const res = await fetch("/chat", {method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify({message})});
    reply.textContent = (await res.json()).answer;
  } catch {
    reply.textContent = "Oh no, something went wrong 🥺";
  }
  reply.scrollIntoView({block: "nearest"});
}
document.getElementById("f").onsubmit = e => { e.preventDefault(); ask(q.value.trim()); };
document.getElementById("chips").onclick = e => {
  if (e.target.tagName === "BUTTON") ask(e.target.textContent.split(" ")[1]);
};
</script>"""


def words(text):
    skip = {"the", "are", "what", "there", "and", "for", "how", "about", "college"}
    return {w.rstrip("s") for w in re.findall(r"[a-z]+", text.lower()) if len(w) > 2 and w not in skip}


def simple_answer(question):
    if question.lower().strip(" !.") in ("hi", "hii", "hello", "hey"):
        return "Hello! Ask me about fees, hostel, library and more."
    blocks = [b.strip() for b in DATA.split("\n\n") if b.strip()]
    best = max(blocks, key=lambda b: len(words(question) & words(b)))
    return best if words(question) & words(best) else "Sorry, I don't know that yet."


def reply_to(question):
    if KEY:
        try:
            prompt = ("You are Mimi, a cute, friendly college helper. Keep replies short. "
                      "Use only this information for college facts:\n" + DATA + "\nStudent: " + question)
            r = requests.post(URL, headers={"x-goog-api-key": KEY},
                              json={"contents": [{"parts": [{"text": prompt}]}]}, timeout=30)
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


app.run(port=5000)