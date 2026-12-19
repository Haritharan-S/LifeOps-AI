import json
import logging
from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

INDIA_TZ = ZoneInfo("Asia/Kolkata")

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

    tomorrow_iso = (datetime.now(INDIA_TZ).date() + timedelta(days=1)).isoformat()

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

TIMEZONE RULES:
- Interpret all dates and times in Asia/Kolkata (IST, UTC+05:30), unless the user explicitly specifies another timezone.
- Preserve the exact local time stated by the user.
- Return India-local datetimes with the +05:30 offset.
- Never use Z or UTC for an India-local time.

TASK vs REMINDER CLASSIFICATION:
- Extract ONLY from the user message at the end. Never copy text from the examples below.
- Assignments, activities, and ordinary actionable items are "task" unless the user uses explicit reminder wording such as "remind me", "reminder", "don't forget", or "do not forget".
- For a "task": put any stated date into deadline (YYYY-MM-DD), and keep start_time and end_time as null. Do not invent a deadline or clock time if none is stated.
- Only classify an item as "reminder" when explicit reminder wording is present, and extract the requested date and time into start_time.
- Payments/bills with money due are "payment" with amount and currency ("INR" for rupees/₹).
- Contrasting examples (for format only):
  1. Task input: "Finish reading chapter 4 tomorrow."
     output: type="task", title="Finish reading chapter 4", deadline="{tomorrow_iso}", start_time=null, end_time=null
  2. Reminder input: "Remind me tomorrow at 9:00 AM to call the dentist."
     output: type="reminder", title="Call the dentist", start_time="{tomorrow_iso}T09:00:00+05:30"
- Do not classify reminders as ordinary tasks, and do not classify ordinary tasks as reminders.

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
        for item in parsed_output.get("items", []):
            for field in ("start_time", "end_time"):
                value = item.get(field)

                if isinstance(value, str) and value.strip().lower() not in ("", "null"):
                    dt = datetime.fromisoformat(value.replace("Z", "+00:00"))

                    if dt.tzinfo is None:
                        dt = dt.replace(tzinfo=INDIA_TZ)
                    else:
                        dt = dt.astimezone(INDIA_TZ)

                    item[field] = dt.replace(tzinfo=None).isoformat()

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