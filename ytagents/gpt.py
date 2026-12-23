"""OpenAI GPT on the owner's Azure AI Foundry endpoint (Responses API).

Key: OPENAI_API_KEY in .env (an Azure key: it works only with the endpoint below, not api.openai.com).
Endpoint and model can be changed in .env without code edits:
  GPT_ENDPOINT  (default https://loveisnew.services.ai.azure.com/openai/v1/responses)
  GPT_MODEL     (Azure deployment name, default gpt-6.2-astra)
"""
import json
import os
import time

import requests

from .config import load_env, secret

DEFAULT_ENDPOINT = "https://loveisnew.services.ai.azure.com/openai/v1/responses"
DEFAULT_MODEL = "gpt-6.2-astra"


def endpoint():
    load_env()
    return os.environ.get("GPT_ENDPOINT") or DEFAULT_ENDPOINT


def model():
    load_env()
    return os.environ.get("GPT_MODEL") or DEFAULT_MODEL


def _post(body, tries=4):
    headers = {"api-key": secret("OPENAI_API_KEY"), "Content-Type": "application/json"}
    body = {"model": model(), **body}
    last = None
    for i in range(tries):
        r = requests.post(endpoint(), json=body, headers=headers, timeout=600)
        if r.status_code == 200:
            return r.json()
        last = f"{body['model']} {r.status_code}: {r.text[:400]}"
        if r.status_code in (429, 500, 502, 503, 504) and i < tries - 1:
            time.sleep(8 * (i + 1))
            continue
        break
    raise RuntimeError(last)


def _out_text(resp):
    if resp.get("output_text"):
        return resp["output_text"]
    parts = [c.get("text", "") for o in resp.get("output", []) for c in (o.get("content") or [])]
    out = "".join(parts)
    if not out:
        raise RuntimeError("No output from model: " + json.dumps(resp)[:400])
    return out


def text(system, prompt):
    """Plain text / Markdown answer."""
    return _out_text(_post({"instructions": system, "input": prompt}))


def json_answer(system, prompt):
    """Run an agent prompt and parse its JSON answer."""
    if "json" not in prompt.lower():  # the API refuses JSON mode unless the input mentions JSON
        prompt += "\n\nAnswer in JSON."
    resp = _post({"instructions": system, "input": prompt, "text": {"format": {"type": "json_object"}}})
    raw = _out_text(resp).strip()
    if raw.startswith("```"):
        raw = raw.strip("`").split("\n", 1)[1]
    return json.loads(raw)


def check():
    resp = _post({"input": "Reply with one Hindi word meaning hello."})
    return resp.get("model"), _out_text(resp).strip(), resp.get("usage", {}).get("total_tokens")
