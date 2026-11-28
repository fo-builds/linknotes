# LinkNotes

Paste any article link, get study notes back: a summary, key terms, and exam-style questions with model answers. Built for competitive-exam learners (UPSC-style), where reading one long article fast matters.

## How it works
1. You paste a URL.
2. LinkNotes fetches and extracts the clean article text (readability-based, citation noise stripped).
3. It generates study notes via a free keyless AI endpoint, with a fully offline extractive fallback (sentence-ranked) when AI is unavailable.
4. The web app shows the notes and lets you download them.

## Run it
```
pip install -r requirements.txt
python app.py        # Flask app on :5000
```

## Stack
Python, Flask, requests, BeautifulSoup + readability, ffmpeg-free: no other services, no API keys, no accounts.

Built for the Global AI Builder's Challenge (Nov 2026).
