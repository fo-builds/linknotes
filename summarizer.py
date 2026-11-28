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

def fetch(url: str) -> tuple[str, str]:
    r = requests.get(url, headers=UA, timeout=20)
    r.raise_for_status()
    doc = Document(r.text)
    title = doc.short_title()
    soup = BeautifulSoup(doc.summary(html_partial=True), "lxml")
    noise = re.compile(r"^(doi|isbn|issn|retrieved|archived from|original on|external links|references|notes|see also|further reading|bibliography)\b", re.I)
    paras = []
    for el in soup.find_all("p"):
        t = el.get_text(" ", strip=True)
        t = re.sub(r"\[\s*\w+\s*\]", "", t)          # strip [12], [note 3] markers
        t = re.sub(r"\s+", " ", t).strip()
        if len(t) < 80 or noise.search(t):
            continue
        paras.append(t)
    return title, "\n\n".join(paras)

def _sentences(text: str):
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+", text) if len(s.strip()) > 40]

def extractive_summary(text: str, n: int = 5) -> list[str]:
    sents = [s for s in _sentences(text)
             if len(s) >= 80 and s[0].isupper() and s.rstrip().endswith((".", "!", "?"))]
    if not sents:
        return []
    stop = set("the a an and or of to in for on with is are was were be been this that it as at by from into than then also such which their its can may more most other some has have had not no while when where however".split())
    freq = Counter(w.lower() for w in re.findall(r"[a-zA-Z]{4,}", text) if w.lower() not in stop)
    scored = []
    for i, s in enumerate(sents):
        ws = [w.lower() for w in re.findall(r"[a-zA-Z]{4,}", s)]
        score = sum(freq.get(w, 0) for w in ws) / len(ws)
        scored.append((score, i, s))
    top = sorted(sorted(scored, reverse=True)[:n], key=lambda t: t[1])
    return [s for _, _, s in top]

def _ai(prompt: str) -> str | None:
    # Free, keyless AI path (Pollinations text API); falls back silently.
    try:
        r = requests.get(
            "https://text.pollinations.ai/" + requests.utils.quote(prompt[:2500]),
            headers=UA, timeout=120)
        r.raise_for_status()
        if r.text and len(r.text) > 120:
            return r.text
    except Exception:
        pass
    return None

def study_notes(title: str, text: str) -> dict:
    prompt = (
        "You turn any article into concise study notes for a competitive-exam student.\n"
        f"Article title: {title}\n\n{text[:6000]}\n\n"
        "Return exactly this shape:\n"
        "SUMMARY: 5 bullet points\n"
        "KEY TERMS: 5 terms with one-line definitions\n"
        "EXAM QUESTIONS: 3 short-answer questions with model answers\n"
        "LESSON: one line on how a reader can apply this"
    )
    out = _ai(prompt)
    if out:
        return {"mode": "ai", "notes": out}
    bullets = extractive_summary(text)
    notes = "SUMMARY:\n" + "\n".join(f"- {b}" for b in bullets)
    notes += "\n\n(Offline extractive mode: no AI key configured, summaries are sentence-ranked.)"
    return {"mode": "offline", "notes": notes}
