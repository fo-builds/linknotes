"""Extract clean article text and produce study notes.

Works in two modes:
 - LLM mode: calls an OpenRouter-compatible chat endpoint (free models) when
   OPENROUTER_API_KEY is set.
 - Offline mode: extractive fallback (frequency-scored sentences) so the app
   always produces working results, no key needed.
"""
import os, re, requests
from collections import Counter
from bs4 import BeautifulSoup
from readability import Document

UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) Fo/1.0"}

def fetch(url: str) -> str:
    r = requests.get(url, headers=UA, timeout=20)
    r.raise_for_status()
    doc = Document(r.text)
    title = doc.short_title()
    html = doc.summary(html_partial=True)
    soup = BeautifulSoup(html, "lxml")
    text = re.sub(r"\n{3,}", "\n\n", soup.get_text("\n", strip=True))
    return title, text

def _sentences(text: str):
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+", text) if len(s.strip()) > 40]

def extractive_summary(text: str, n: int = 5) -> list[str]:
    sents = _sentences(text)
    if not sents:
        return []
    stop = set("the a an and or of to in for on with is are was were be been this that it as at by from".split())
    freq = Counter(w.lower() for w in re.findall(r"[a-zA-Z]{3,}", text) if w.lower() not in stop)
    scored = []
    for i, s in enumerate(sents):
        ws = [w.lower() for w in re.findall(r"[a-zA-Z]{3,}", s)]
        score = sum(freq.get(w, 0) for w in ws) / (len(ws) or 1)
        scored.append((score, i, s))
    top = sorted(sorted(scored, reverse=True)[:n], key=lambda t: t[1])
    return [s for _, _, s in top]

def _llm(prompt: str) -> str | None:
    key = os.environ.get("OPENROUTER_API_KEY")
    if not key:
        return None
    model = os.environ.get("MODEL", "openai/gpt-oss-20b:free")
    try:
        r = requests.post(
            "https://openrouter.ai/api/v1/chat/completions",
            headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
            json={"model": model, "messages": [{"role": "user", "content": prompt}]},
            timeout=60,
        )
        r.raise_for_status()
        return r.json()["choices"][0]["message"]["content"]
    except Exception:
        return None

def study_notes(title: str, text: str) -> dict:
    prompt = (
        "You turn any article into concise study notes for a competitive-exam student.\n"
        f"Article title: {title}\n\n{text[:12000]}\n\n"
        "Return exactly this shape:\n"
        "SUMMARY: 5 bullet points\n"
        "KEY TERMS: 5 terms with one-line definitions\n"
        "EXAM QUESTIONS: 3 short-answer questions with model answers\n"
        "LESSON: one line on how a reader can apply this"
    )
    out = _llm(prompt)
    if out:
        return {"mode": "ai", "notes": out}
    bullets = extractive_summary(text)
    notes = "SUMMARY:\n" + "\n".join(f"- {b}" for b in bullets)
    notes += "\n\n(Offline extractive mode: no AI key configured, summaries are sentence-ranked.)"
    return {"mode": "offline", "notes": notes}
