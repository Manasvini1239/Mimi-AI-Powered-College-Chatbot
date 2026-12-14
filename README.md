# College Help Desk Chatbot

A Flask chatbot that answers college questions using Gemini and `college_data.txt`,
remembers the conversation, and logs every question to a database.
Without an API key (or if the API fails) it falls back to TF-IDF search.

## Run locally
    pip install -r requirements.txt
    export GEMINI_API_KEY=your_key      # Windows PowerShell: $env:GEMINI_API_KEY="your_key"
    python app.py
Open http://localhost:5000

## Deploy (Render + Neon)
1. Get an API key from Google AI Studio.
2. Create a free Postgres database on Neon and copy its connection string.
3. Push this code to GitHub.
4. On Render choose New > Blueprint and pick the repo.
5. Enter `GEMINI_API_KEY` and `DATABASE_URL` when asked.

## Find questions the bot could not answer
    SELECT question FROM messages WHERE source = 'unknown';
