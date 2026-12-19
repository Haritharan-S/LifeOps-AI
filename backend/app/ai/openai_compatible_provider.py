import json
import os

import requests

DEFAULT_CONNECT_TIMEOUT = 5
DEFAULT_READ_TIMEOUT = 60


def get_openai_compatible_config() -> tuple[str, str, str]:
    """Read and validate hosted OpenAI-compatible provider settings."""
    api_url = os.getenv("LLM_API_URL", "").strip()
    api_key = os.getenv("LLM_API_KEY", "").strip()
    model = os.getenv("LLM_MODEL", "").strip()

    missing = []
    if not api_url:
        missing.append("LLM_API_URL")
    if not api_key:
        missing.append("LLM_API_KEY")
    if not model:
        missing.append("LLM_MODEL")

    if missing:
        raise ValueError(
            f"Missing hosted LLM configuration: {', '.join(missing)}"
        )

    return api_url, api_key, model


def extract_with_openai_compatible(prompt: str) -> dict:
    """Call an OpenAI-compatible chat completions endpoint and parse JSON."""
    api_url, api_key, model = get_openai_compatible_config()

    payload = {
        "model": model,
        "messages": [
            {
                "role": "system",
                "content": (
                    "You are the LifeOps AI extraction engine. "
                    "Return ONLY valid JSON following the requested schema."
                ),
            },
            {
                "role": "user",
                "content": prompt,
            },
        ],
        "response_format": {"type": "json_object"},
        "temperature": 0,
    }

    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }

    try:
        response = requests.post(
            api_url,
            headers=headers,
            json=payload,
            timeout=(DEFAULT_CONNECT_TIMEOUT, DEFAULT_READ_TIMEOUT),
        )
    except requests.Timeout as exc:
        raise requests.Timeout("Hosted LLM request timed out.") from exc
    except requests.RequestException as exc:
        raise requests.RequestException(
            "Hosted LLM request failed."
        ) from exc

    if response.status_code >= 400:
        raise requests.HTTPError(
            f"Hosted LLM returned HTTP {response.status_code}."
        )

    try:
        data = response.json()
    except ValueError as exc:
        raise ValueError("Hosted LLM returned non-JSON HTTP response.") from exc

    if not isinstance(data, dict):
        raise ValueError("Hosted LLM response body must be a JSON object.")

    choices = data.get("choices")
    if not isinstance(choices, list) or not choices:
        raise ValueError("Hosted LLM response is missing choices.")

    first_choice = choices[0]
    if not isinstance(first_choice, dict):
        raise ValueError("Hosted LLM choice entry must be an object.")

    message = first_choice.get("message")
    if not isinstance(message, dict):
        raise ValueError("Hosted LLM response is missing message content.")

    content = message.get("content")
    if not isinstance(content, str) or not content.strip():
        raise ValueError("Hosted LLM message content is empty.")

    try:
        parsed_output = json.loads(content)
    except ValueError as exc:
        raise ValueError("Hosted LLM returned invalid JSON content.") from exc

    if not isinstance(parsed_output, dict):
        raise ValueError("Hosted LLM JSON content must be an object.")

    return parsed_output
