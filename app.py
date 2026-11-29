from flask import Flask, request, render_template, jsonify
from summarizer import fetch, study_notes

app = Flask(__name__)

@app.get("/")
def home():
    return render_template("index.html")

@app.post("/notes")
def notes():
    url = (request.form.get("url") or "").strip()
    if not url.startswith(("http://", "https://")):
        return jsonify(error="Send an http(s) link."), 400
    # BYOK: an optional user-supplied key for the Gemma (OpenRouter) path.
    # Used for one request only, never stored or logged.
    api_key = (request.form.get("api_key") or "").strip() or None
    try:
        title, text = fetch(url)
    except Exception as e:
        return jsonify(error=f"Could not read that link: {e}"), 502
    result = study_notes(title, text, api_key=api_key)
    return jsonify(title=title, words=len(text.split()), **result)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080)
