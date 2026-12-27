"""Google Gemini through its REST 'interactions' endpoint."""
import base64
import json

import httpx

from .. import config

URL = "https://generativelanguage.googleapis.com/v1beta/interactions"


def _output_text(data):
    """The reply is a list of steps; collect the text of the model's output."""
    if data.get("output_text"):
        return data["output_text"]
    parts = []
    for step in data.get("steps", []):
        if step.get("type") in (None, "model_output"):
            parts += [c["text"] for c in step.get("content", []) if c.get("type") == "text"]
    return "".join(parts)


def _post(model, body):
    return httpx.post(
        URL,
        headers={"x-goog-api-key": config.GEMINI_API_KEY, "Api-Revision": "2026-05-20"},
        # store=False: do not keep candidate data on the provider's side
        json={"model": model, "store": False, **body},
        timeout=60,
    )


def _call(**body):
    """Try the main model; if it is busy or too slow, try the lighter one."""
    error = ""
    for model in (config.GEMINI_MODEL, config.GEMINI_FALLBACK_MODEL):
        try:
            response = _post(model, body)
        except httpx.TimeoutException:
            error = f"{model} timed out"
            continue
        if response.status_code == 200:
            return _output_text(response.json()), model
        error = f"{model} error {response.status_code}: {response.text[:300]}"
        if response.status_code not in (429, 500, 503, 504):
            break  # a bad key or bad request will not improve with another model
    raise RuntimeError(error)


def generate_json(system, prompt, schema):
    """Return (parsed JSON, name of the model that answered)."""
    text, model = _call(
        system_instruction=system,
        input=prompt,
        response_format={"type": "text", "mime_type": "application/json", "schema": schema},
    )
    return json.loads(text), model


def read_scanned_pdf(data):
    """OCR for resumes that are only images."""
    text, _ = _call(input=[
        {"type": "document", "data": base64.b64encode(data).decode(), "mime_type": "application/pdf"},
        {"type": "text", "text": "Transcribe all text in this resume. Output only the text."},
    ])
    return text
