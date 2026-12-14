import logging
import os

import requests
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

MODEL = os.getenv("GEMINI_MODEL", "gemini-3.8-flash")
URL = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL}:generateContent"
UNKNOWN = "I don't have that information yet. Please contact admissions@college.edu."

SYSTEM = """You are a friendly college help desk assistant.
Chat naturally and handle greetings and follow-up questions.
For facts about the college, use ONLY the information below.
If it is not there, reply exactly: {unknown}

{data}"""


class CollegeChatbot:
    def __init__(self, path="college_data.txt"):
        with open(path, encoding="utf-8") as f:
            self.data = f.read()
        self.docs = [d.strip() for d in self.data.split("\n\n") if d.strip()]
        # Character n-grams also match "fee"/"fees" and small typos
        self.vectorizer = TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5))
        self.vectors = self.vectorizer.fit_transform(self.docs)

    def chat(self, query, history):
        """Return (answer, source). history is a list of (question, answer)."""
        key = os.getenv("GEMINI_API_KEY")
        if key:
            try:
                answer = self._ask_llm(key, query, history)
                return answer, "unknown" if UNKNOWN in answer else "llm"
            except (requests.RequestException, KeyError, IndexError) as e:
                logging.warning("Gemini failed: %s", e)
        return self._search(query)

    def _ask_llm(self, key, query, history):
        contents = []
        for question, answer in history:
            contents.append({"role": "user", "parts": [{"text": question}]})
            contents.append({"role": "model", "parts": [{"text": answer}]})
        contents.append({"role": "user", "parts": [{"text": query}]})
        system = SYSTEM.format(unknown=UNKNOWN, data=self.data)
        r = requests.post(
            URL,
            headers={"x-goog-api-key": key},
            json={"system_instruction": {"parts": [{"text": system}]}, "contents": contents},
            timeout=30,
        )
        r.raise_for_status()
        parts = r.json()["candidates"][0]["content"]["parts"]
        return "".join(p.get("text", "") for p in parts).strip()

    def _search(self, query):
        """Backup when there is no API key or the API is down."""
        scores = cosine_similarity(self.vectorizer.transform([query]), self.vectors)[0]
        best = scores.argmax()
        if scores[best] < 0.1:
            return UNKNOWN, "unknown"
        return self.docs[best], "search"
