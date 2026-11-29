"""Core logic for the plain-English rewriter.

Rewrites text to a target US school reading grade using an OpenAI-compatible
chat endpoint (default Ollama at http://localhost:11434/v1). No API key is
required for Ollama. Results are saved locally as timestamped files.

Education only: this tool never gives medical or legal advice, and rewritten
output must not be presented as medical or legal guidance.
"""

from __future__ import annotations

import json
import urllib.error
import urllib.request
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path

DEFAULT_BASE_URL = "http://localhost:11434/v1"
DEFAULT_MODEL = "llama3.2"
DEFAULT_GRADE = 8
DEFAULT_OUTPUT_DIR = "rewrites"


class RewriterError(Exception):
    """Raised when a rewrite cannot be completed."""


@dataclass(frozen=True)
class RewriteResult:
    original: str
    rewritten: str
    grade: int
    model: str
    output_path: Path


SYSTEM_PROMPT = """You are a helpful writing assistant that rewrites text to a specific reading grade level using plain English.

Rules:
- Rewrite the user's text so it reads at approximately grade {grade} (US school level).
- Use short sentences, common words, and a warm, plain-English tone ("like a friend would").
- Keep the meaning and any instructions or facts intact.
- Output only the rewritten text. Do not explain your changes, do not add a greeting, and do not add a disclaimer.
- Education only: never give medical or legal advice, and do not present rewritten content as medical or legal guidance.
"""

USER_TEMPLATE = """Target reading grade: {grade}

Text to rewrite:
{text}"""


def build_messages(text: str, grade: int) -> list[dict[str, str]]:
    """Build the chat messages for a rewrite request."""
    return [
        {"role": "system", "content": SYSTEM_PROMPT.format(grade=grade)},
        {"role": "user", "content": USER_TEMPLATE.format(grade=grade, text=text)},
    ]


def call_endpoint(
    base_url: str,
    model: str,
    messages: list[dict[str, str]],
    timeout: float = 60.0,
) -> str:
    """POST messages to an OpenAI-compatible /chat/completions endpoint.

    Returns the assistant message content. Raises RewriterError on any
    transport, HTTP, JSON, or response-shape problem.
    """
    payload = {"model": model, "messages": messages, "temperature": 0.4}
    data = json.dumps(payload).encode("utf-8")
    url = base_url.rstrip("/") + "/chat/completions"
    req = urllib.request.Request(
        url,
        data=data,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            body = resp.read().decode("utf-8")
    except urllib.error.URLError as exc:
        raise RewriterError(f"endpoint request failed: {exc}") from exc
    try:
        parsed = json.loads(body)
    except json.JSONDecodeError as exc:
        raise RewriterError(f"invalid JSON from endpoint: {exc}") from exc
    try:
        return parsed["choices"][0]["message"]["content"]
    except (KeyError, IndexError, TypeError) as exc:
        raise RewriterError(f"unexpected response shape: {exc}") from exc


def _output_filename(input_name: str, grade: int) -> str:
    stem = Path(input_name).stem or "input"
    stamp = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S")
    return f"{stem}.grade-{grade}.{stamp}.txt"


def save_result(
    rewritten: str,
    output_dir: str | Path,
    input_name: str,
    grade: int,
) -> Path:
    """Save rewritten text to a timestamped file in output_dir."""
    out_dir = Path(output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / _output_filename(input_name, grade)
    out_path.write_text(rewritten, encoding="utf-8")
    return out_path


def rewrite_text(
    text: str,
    grade: int,
    base_url: str,
    model: str,
    output_dir: str | Path,
    input_name: str = "stdin",
) -> RewriteResult:
    """Rewrite text and save the result locally. Returns a RewriteResult."""
    messages = build_messages(text, grade)
    rewritten = call_endpoint(base_url, model, messages)
    output_path = save_result(rewritten, output_dir, input_name, grade)
    return RewriteResult(
        original=text,
        rewritten=rewritten,
        grade=grade,
        model=model,
        output_path=output_path,
    )
