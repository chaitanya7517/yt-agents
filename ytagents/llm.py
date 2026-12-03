"""Google Gemini API helpers: text (JSON or Markdown, optionally with Google Search) and images.

Key: GEMINI_API_KEY (free key from https://aistudio.google.com/apikey). Model names can be
changed without code edits through TEXT_MODELS / IMAGE_MODELS in .env.
"""
import base64
import json
import os
import time

import requests

from .config import secret

BASE = "https://generativelanguage.googleapis.com/v1beta/models"


def _models(var, default):
    return [m.strip() for m in os.environ.get(var, default).split(",") if m.strip()]


def text_models():
    return _models("TEXT_MODELS", "gemini-3.5-flash,gemini-flash-latest,gemini-flash-lite-latest")


def image_models():
    return _models("IMAGE_MODELS", "gemini-3-pro-image,gemini-2.5-flash-image")


def _post(model, body, tries=4):
    headers = {"x-goog-api-key": secret("GEMINI_API_KEY")}
    last = None
    for i in range(tries):
        r = requests.post(f"{BASE}/{model}:generateContent", json=body, headers=headers, timeout=600)
        if r.status_code == 200:
            return r.json()
        last = f"{model} {r.status_code}: {r.text[:400]}"
        if r.status_code in (429, 500, 502, 503, 504) and i < tries - 1:
            time.sleep(8 * (i + 1))
            continue
        break
    raise RuntimeError(last)


def _with_fallback(models, body):
    err = None
    for m in models:
        try:
            return _post(m, body, tries=2)
        except RuntimeError as e:
            err = e
            print(f"  {m} failed, trying next model")
    raise err


def _parts(resp):
    try:
        return resp["candidates"][0]["content"]["parts"]
    except (KeyError, IndexError):
        raise RuntimeError("No output from model: " + json.dumps(resp)[:400])


def _image_part(path):
    mime = "image/png" if str(path).lower().endswith(".png") else "image/jpeg"
    with open(path, "rb") as f:
        return {"inlineData": {"mimeType": mime, "data": base64.b64encode(f.read()).decode()}}


def text(system, prompt, search=False, images=()):
    """Plain text / Markdown answer. search=True lets the model use Google Search (for research)."""
    body = {"systemInstruction": {"parts": [{"text": system}]},
            "contents": [{"role": "user", "parts": [{"text": prompt}] + [_image_part(p) for p in images]}]}
    if search:
        body["tools"] = [{"google_search": {}}]
    resp = _with_fallback(text_models(), body)
    out = "".join(p.get("text", "") for p in _parts(resp))
    if search:
        meta = resp["candidates"][0].get("groundingMetadata", {})
        links = [c["web"]["uri"] for c in meta.get("groundingChunks", []) if "web" in c]
        if links:
            out += "\n\n## Sources\n" + "\n".join(f"- {u}" for u in dict.fromkeys(links))
    return out


def json_answer(system, prompt, images=()):
    """Run an agent prompt and parse its JSON answer."""
    body = {"systemInstruction": {"parts": [{"text": system}]},
            "contents": [{"role": "user", "parts": [{"text": prompt}] + [_image_part(p) for p in images]}],
            "generationConfig": {"responseMimeType": "application/json"}}
    resp = _with_fallback(text_models(), body)
    raw = "".join(p.get("text", "") for p in _parts(resp)).strip()
    if raw.startswith("```"):
        raw = raw.strip("`").split("\n", 1)[1]
    return json.loads(raw)


def image(prompt, out_path, refs=(), aspect="16:9"):
    """Generate one image and save it as PNG. refs = earlier images to keep characters/style consistent."""
    body = {"contents": [{"role": "user", "parts": [_image_part(p) for p in refs] + [{"text": prompt}]}],
            "generationConfig": {"responseModalities": ["IMAGE"], "imageConfig": {"aspectRatio": aspect}}}
    resp = _with_fallback(image_models(), body)
    for p in _parts(resp):
        if "inlineData" in p:
            with open(out_path, "wb") as f:
                f.write(base64.b64decode(p["inlineData"]["data"]))
            return out_path
    raise RuntimeError("Model returned no image (maybe blocked by safety filter). Rephrase the prompt.")
