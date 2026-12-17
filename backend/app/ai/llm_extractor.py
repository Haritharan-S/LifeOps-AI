import json
import logging
from datetime import date

import requests
from pydantic import ValidationError

from app.ai.extractor import extract_actions
from app.ai.schemas import ExtractionResult


logger = logging.getLogger(__name__)

OLLAMA_URL = "http://127.0.0.1:11434/api/generate"
MODEL = "llama3.2:3b"


def extract_actions_with_llm(text: str) -> ExtractionResult:
    """
    Extract actionable information using Ollama.

    If Ollama fails or returns invalid data,
    use the deterministic extraction engine.
    """

    prompt = f"""
You are the LifeOps AI extraction engine.

Current date: {date.today().isoformat()}

Extract actionable information from the user's message.

Return ONLY valid JSON.
Do not include markdown.
Do not include explanations.

The JSON must follow this structure:

{{
  "items": [
    {{
      "type": "task | event | payment | reminder",
      "title": "short actionable title",
      "description": "optional description",
      "deadline": "YYYY-MM-DD or null",
      "start_time": "ISO datetime or null",
      "end_time": "ISO datetime or null",
      "amount": number or null,
      "currency": "INR or null",
      "priority": "low | medium | high",
      "confidence": 0.0,
      "source_text": "relevant original text"
    }}
  ]
}}

User message:
{text}
"""

    try:
        response = requests.post(
            OLLAMA_URL,
            json={
                "model": MODEL,
                "prompt": prompt,
                "stream": False,
                "format": "json",
            },
            timeout=(5, 120),
        )

        response.raise_for_status()

        data = response.json()
        raw_output = data["response"]

        parsed_output = json.loads(raw_output)

        return ExtractionResult.model_validate(parsed_output)

    except (
        requests.RequestException,
        ValueError,
        KeyError,
        TypeError,
        ValidationError,
    ):
        logger.exception(
            "LLM extraction failed. Using deterministic fallback."
        )

        return extract_actions(text)