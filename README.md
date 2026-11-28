# LinkNotes

Paste any web link. Get clean article text plus AI study notes: a 5-point summary,
key terms with definitions, and exam-style questions with model answers.

Built for students who read a lot and retain little: it turns reading time into
revision material in one step.

## Why it exists
Competitive-exam students read hundreds of articles a month and lose most of it.
Copy-paste summarizers stop at a summary. LinkNotes reads the page, strips the
clutter, and returns structured notes in exam-answer shape, so every article
becomes reusable study material.

## How it works
- Article extraction: readability-based, works on most news/blog pages.
- Notes: LLM (OpenRouter-compatible free models) when a key is set; a fully
  offline extractive fallback otherwise, so the demo always works.
- One Flask app, no database, stateless by design.

## Run it
```
pip install -r requirements.txt
python app.py            # http://localhost:8080
```
Optional: `cp .env.example .env` and set OPENROUTER_API_KEY for AI notes.

## Roadmap
- Batch mode: paste multiple links, get one revision sheet.
- Recall mode: generate MCQs from the notes for spaced repetition.
