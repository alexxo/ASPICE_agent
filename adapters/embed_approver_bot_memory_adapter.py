"""Embed text for the approver_bot's memory through a local Ollama server.

The approver_bot's memory finds the records most similar to a question by
their embeddings (approver_bot_memory: links_and_rag in approver_bot_config.yaml).
They come from a model on the person's own machine, never a cloud service:
Ollama's HTTP API at QF_OLLAMA_URL (default http://localhost:11434), model
QF_OLLAMA_EMBED_MODEL (default nomic-embed-text). Nothing is installed: when
the server does not answer or the model is missing, EmbedError says what the
person installs or starts (D104).

    python adapters/embed_approver_bot_memory_adapter.py --check
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.error
import urllib.request

__all__ = ["MODEL", "URL", "EmbedError", "check", "embed"]

URL = "http://localhost:11434"
MODEL = "nomic-embed-text"
BATCH = 32  # texts per request
INSTALL = (
    "install it once (macOS: brew install ollama; Linux and Windows: https://ollama.com/download), "
    f"start it (ollama serve) and fetch the model (ollama pull {MODEL})"
)


class EmbedError(Exception):
    """The embeddings cannot be made: what the person installs or starts."""


def _settings() -> tuple[str, str]:
    url = os.environ.get("QF_OLLAMA_URL", URL).rstrip("/")
    return url, os.environ.get("QF_OLLAMA_EMBED_MODEL", MODEL)


def embed(texts: list[str]) -> list[list[float]]:
    """One vector per text, in order."""
    url, model = _settings()
    vectors: list[list[float]] = []
    for start in range(0, len(texts), BATCH):
        batch = texts[start : start + BATCH]
        request = urllib.request.Request(
            f"{url}/api/embed",
            data=json.dumps({"model": model, "input": batch}).encode(),
            method="POST",
            headers={"Content-Type": "application/json"},
        )
        try:
            with urllib.request.urlopen(request, timeout=120) as response:
                found = json.loads(response.read())
        except urllib.error.HTTPError as err:
            if err.code == 404:
                raise EmbedError(
                    f"Ollama at {url} has no model {model}: fetch it (ollama pull {model})."
                ) from err
            raise EmbedError(f"Ollama at {url} refused the texts: HTTP {err.code}.") from err
        except (urllib.error.URLError, OSError) as err:
            raise EmbedError(f"Ollama does not answer at {url}: {INSTALL}.") from err
        got = found.get("embeddings") if isinstance(found, dict) else None
        if not isinstance(got, list) or len(got) != len(batch):
            raise EmbedError(f"Ollama at {url} answered without one embedding per text.")
        vectors += got
    return vectors


def check() -> str | None:
    """None when the memory can embed, else what to do."""
    try:
        embed(["ready"])
    except EmbedError as err:
        return str(err)
    return None


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--check", action="store_true", help="say whether embeddings work")
    parser.parse_args(argv)
    problem = check()
    print(problem or f"Embeddings work: {_settings()[1]} at {_settings()[0]}.")
    return 2 if problem else 0


if __name__ == "__main__":
    sys.exit(main())
