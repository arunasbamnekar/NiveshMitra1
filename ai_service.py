
import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parent / ".env")
from openai import OpenAI


GROQ_BASE_URL = "https://api.groq.com/openai/v1"


def groq_is_configured():
    """Check whether the Groq API key is available."""
    return bool(os.environ.get("GROQ_API_KEY"))


def groq_chat(messages, tool_schemas):
    """Send a chat request to Groq using OpenAI-compatible API."""

    api_key = os.environ.get("GROQ_API_KEY")

    if not api_key:
        raise RuntimeError("GROQ_API_KEY is not configured.")

    client = OpenAI(
        api_key=api_key,
        base_url=GROQ_BASE_URL,
        timeout=30.0
    )

    tools = []

    for schema in tool_schemas:
        tools.append({
            "type": "function",
            "function": {
                "name": schema["name"],
                "description": schema.get("description", ""),
                "parameters": schema.get(
                    "input_schema",
                    {
                        "type": "object",
                        "properties": {}
                    }
                )
            }
        })

      
    request_args = {
        "model": os.environ.get(
            "GROQ_MODEL",
            "openai/gpt-oss-20b"
        ),
        "messages": messages,
        "max_completion_tokens": 1800,
        "temperature": 0.2
    }

    if tools:
        request_args["tools"] = tools
        request_args["tool_choice"] = "auto"

    response = client.chat.completions.create(**request_args)

    return response
# ---------- Ollama Offline Fallback ----------

import json
import urllib.request
import urllib.error


OLLAMA_URL = os.environ.get(
    "OLLAMA_URL",
    "http://127.0.0.1:11434"
)

OLLAMA_MODEL = os.environ.get(
    "OLLAMA_MODEL",
    "gemma3:1b"
)


def ollama_is_configured():
    """Check whether the local Ollama server and model are available."""
    try:
        req = urllib.request.Request(
            f"{OLLAMA_URL}/api/tags",
            method="GET"
        )
        with urllib.request.urlopen(req, timeout=3) as response:
            data = json.loads(response.read().decode("utf-8"))

        return any(
            model.get("name") == OLLAMA_MODEL
            for model in data.get("models", [])
        )
    except Exception:
        return False


def ollama_chat(messages):
    """Generate a text-only response using the local Ollama model."""
    prompt = []

    for message in messages:
        role = message.get("role", "user").upper()
        content = message.get("content", "")

        if isinstance(content, str) and content.strip():
            prompt.append(f"{role}:\n{content}")

    payload = {
        "model": OLLAMA_MODEL,
        "prompt": "\n\n".join(prompt) + "\n\nASSISTANT:",
        "stream": False
    }

    req = urllib.request.Request(
        f"{OLLAMA_URL}/api/generate",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"}
    )

    with urllib.request.urlopen(req, timeout=120) as response:
        result = json.loads(response.read().decode("utf-8"))

    answer = result.get("response", "").strip()

    if not answer:
        raise RuntimeError("Ollama returned an empty response.")

    return answer