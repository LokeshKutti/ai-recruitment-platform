"""Claude through the official Anthropic SDK, using structured (JSON) output."""
import json

import anthropic

from .. import config


def generate_json(system, prompt, schema):
    client = anthropic.Anthropic(api_key=config.ANTHROPIC_API_KEY, timeout=120)
    response = client.beta.messages.create(
        model=config.CLAUDE_MODEL,
        max_tokens=16000,
        system=system,
        messages=[{"role": "user", "content": prompt}],
        output_config={"effort": "medium", "format": {"type": "json_schema", "schema": schema}},
        # If a safety check declines the request, the API retries on another model.
        betas=["server-side-fallback-2026-07-01"],
        fallbacks="default",
    )
    if response.stop_reason != "end_turn":
        raise RuntimeError(f"Claude stopped early: {response.stop_reason}")
    text = next(block.text for block in response.content if block.type == "text")
    return json.loads(text), response.model
