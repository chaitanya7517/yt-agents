"""Voice agent tools: Sarvam AI text-to-speech for long Hindi/Marathi scripts.

Key: SARVAM_API_KEY. Voice settings come from channels/<channel>/voice.yaml.
The script is split on paragraphs (never mid-sentence), each piece is spoken,
and all pieces are joined into one WAV with a short pause between them.
"""
import base64
import io
import time
import wave

import requests

from .config import secret

API_URL = "https://api.sarvam.ai/text-to-speech"


def split_text(text, max_chars=1800):
    paragraphs = [p.strip() for p in text.split("\n") if p.strip()]
    pieces, cur = [], ""

    def sentences(p):
        out, buf = [], ""
        for ch in p:
            buf += ch
            if ch in "।?!":
                out.append(buf.strip())
                buf = ""
        if buf.strip():
            out.append(buf.strip())
        return out

    for para in paragraphs:
        for unit in ([para] if len(para) <= max_chars else sentences(para)):
            cand = (cur + "\n" + unit).strip() if cur else unit
            if len(cand) <= max_chars:
                cur = cand
            else:
                if cur:
                    pieces.append(cur)
                cur = unit
    if cur:
        pieces.append(cur)
    return pieces


def speak(text, voice):
    body = {"text": text,
            "target_language_code": voice.get("language", "hi-IN"),
            "model": voice.get("model", "bulbul:v3"),
            "speaker": voice.get("speaker", "aditya"),
            "pace": voice.get("pace", 0.9),
            "speech_sample_rate": voice.get("sample_rate", 24000)}
    for k in ("pitch", "loudness", "temperature"):
        if k in voice:
            body[k] = voice[k]
    headers = {"api-subscription-key": secret("SARVAM_API_KEY"), "Content-Type": "application/json"}
    for attempt in range(4):
        r = requests.post(API_URL, json=body, headers=headers, timeout=180)
        if r.status_code == 200:
            return b"".join(base64.b64decode(a) for a in r.json().get("audios") or [])
        if r.status_code in (400, 422) and "pitch" in r.text and "pitch" in body:
            body.pop("pitch")  # some models do not support pitch
            continue
        if r.status_code == 429 or r.status_code >= 500:
            time.sleep(4 * (attempt + 1))
            continue
        raise SystemExit(f"Sarvam error {r.status_code}: {r.text[:400]}")
    raise SystemExit("Sarvam kept failing - check internet and credits.")


def join_wavs(blobs, out_path, pause=0.6):
    params, frames = None, []
    for b in blobs:
        with wave.open(io.BytesIO(b), "rb") as w:
            params = params or w.getparams()
            frames.append(w.readframes(w.getnframes()))
    gap = b"\x00" * int(params.framerate * pause) * params.sampwidth * params.nchannels
    with wave.open(str(out_path), "wb") as o:
        o.setparams(params)
        for i, f in enumerate(frames):
            if i:
                o.writeframes(gap)
            o.writeframes(f)
    return sum(len(f) for f in frames) / (params.framerate * params.sampwidth * params.nchannels)


def make_voice(script_text, voice, out_path):
    pieces = split_text(script_text, voice.get("max_chars", 1800))
    blobs = []
    for i, p in enumerate(pieces, 1):
        print(f"  voice piece {i}/{len(pieces)} ({len(p)} chars)", flush=True)
        blobs.append(speak(p, voice))
    secs = join_wavs(blobs, out_path, voice.get("pause", 0.6))
    print(f"  saved {out_path} ({secs/60:.1f} min)")
    return secs
