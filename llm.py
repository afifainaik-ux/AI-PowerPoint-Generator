"""Talks to the Gemini API over plain HTTPS and returns validated Python objects."""
import os
import time

import requests
from pydantic import BaseModel, ValidationError

URL = "https://generativelanguage.googleapis.com/v1beta/models/{}:generateContent"


def ask(prompt: str, schema: type[BaseModel], retries: int = 4):
    """Send a prompt, force a JSON reply shaped like `schema`, return a schema object."""
    key = os.getenv("GEMINI_API_KEY")
    if not key:
        raise RuntimeError("GEMINI_API_KEY is missing. Put it in a .env file (see .env.example).")
    model = os.getenv("GEMINI_MODEL", "gemini-3.8-flash")
    body = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {
            "responseMimeType": "application/json",
            "responseJsonSchema": schema.model_json_schema(),
        },
    }
    error = "unknown error"
    for attempt in range(retries):
        try:
            r = requests.post(URL.format(model), json=body, timeout=120,
                              headers={"x-goog-api-key": key})
            if r.status_code == 200:
                parts = r.json()["candidates"][0]["content"]["parts"]
                text = "".join(p.get("text", "") for p in parts if not p.get("thought"))
                return schema.model_validate_json(text)
            error = f"HTTP {r.status_code}: {r.text[:300]}"
            if r.status_code not in (429, 500, 502, 503, 504):
                break  # bad key or model name: retrying will not help
        except (requests.RequestException, ValidationError, KeyError, IndexError, ValueError) as e:
            error = str(e)
        if attempt < retries - 1:
            time.sleep(5 * 2 ** attempt)  # exponential backoff: 5s, 10s, 20s
    raise RuntimeError(f"Gemini request failed ({model}). {error}")
