"""Keep the approver_bot's memory index: the product's records, cut into passages, embedded.

With approver_bot_memory: links_and_rag (approver_bot_config.yaml) the
approver_bot's memory also finds the records most similar to a decision, by
their embeddings (adapters/embed_approver_bot_memory_adapter.py, a local
model). This tool keeps them in a plain SQLite file in the product,
.qf/approver_bot_memory/index.sqlite — never committed, rebuilt from the
records in seconds (D118 A) — and embeds only the passages of files that
changed since the last run. No SQLite extension is needed: the search is plain
Python (D117 A).

The records are what the person decided and wrote, never code: the intent
brief, the wishes, the requirements and the answers to their questions, the
architecture and its decisions, the detailed designs, the verification plan,
and the approver_bot's own decisions with the person's overrules
(.qf/approver_bot_memory/decisions/).

    python tools/index_approver_bot_memory_tool.py [--root PRODUCT]

Prints what it did as JSON. Exit 0 done, 2 cannot run (what to install or start).
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sqlite3
import sys
from array import array
from collections.abc import Callable
from pathlib import Path
from typing import NamedTuple

if __package__ in (None, ""):  # run as a script: make the framework's packages importable
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from adapters.embed_approver_bot_memory_adapter import EmbedError, embed  # noqa: E402
from tools.read_product_config_tool import (  # noqa: E402
    ConfigError,
    ProductConfig,
    read_product_config,
)

__all__ = ["BRIEF", "DECISIONS", "INDEX", "Passage", "passages", "records", "update"]

MEMORY = Path(".qf") / "approver_bot_memory"
INDEX = MEMORY / "index.sqlite"
DECISIONS = MEMORY / "decisions"
BRIEF = Path("docs") / "approver_bot_intent-brief.md"
PASSAGE = 1200  # characters a passage grows to before a new one starts


def records(config: ProductConfig) -> list[Path]:
    """The product's records the memory holds, sorted; files that do not exist left out."""
    root = config.root
    found: set[Path] = {root / BRIEF, config.wishes_file, config.verification_plan_file}
    for folder, pattern in [
        (config.requirements_dir, "*.md"),
        (config.requirements_dir, "*.yaml"),
        (config.architecture_dir, "*.md"),
        (config.decisions_dir, "*.md"),
        (config.detailed_design_dir, "*.md"),
        (root / DECISIONS, "*.yaml"),
    ]:
        if folder.is_dir():
            found.update(folder.glob(pattern))
    return sorted(p for p in found if p.is_file())


class Passage(NamedTuple):
    file: str
    line: int  # the line it starts on
    text: str


def passages(file: str, text: str) -> list[Passage]:
    """The file cut at blank lines into passages of about PASSAGE characters, each
    with the line it starts on."""
    found: list[Passage] = []
    current: list[str] = []
    start = 1
    for number, line in enumerate(text.splitlines(), 1):
        if not current:
            start = number
        current.append(line)
        size = sum(len(x) + 1 for x in current)
        if (not line.strip() and size >= PASSAGE) or size >= 2 * PASSAGE:
            chunk = "\n".join(current).strip()
            if chunk:
                found.append(Passage(file, start, chunk))
            current = []
    chunk = "\n".join(current).strip()
    if chunk:
        found.append(Passage(file, start, chunk))
    return found


def _open(root: Path) -> sqlite3.Connection:
    path = root / INDEX
    path.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(path)
    db.execute("CREATE TABLE IF NOT EXISTS files (file TEXT PRIMARY KEY, digest TEXT)")
    db.execute(
        "CREATE TABLE IF NOT EXISTS passages (file TEXT, line INTEGER, text TEXT, vector BLOB)"
    )
    return db


def update(
    config: ProductConfig, embedder: Callable[[list[str]], list[list[float]]] = embed
) -> dict:
    """Bring the index up to the records on disk; what it did."""
    root = config.root
    db = _open(root)
    try:
        known = dict(db.execute("SELECT file, digest FROM files"))
        now = {}
        for path in records(config):
            text = path.read_text(encoding="utf-8", errors="replace")
            now[path.relative_to(root).as_posix()] = (
                text,
                hashlib.sha256(text.encode()).hexdigest(),
            )
        gone = [f for f in known if f not in now]
        changed = {f: v for f, v in now.items() if known.get(f) != v[1]}
        new = [p for f, (text, _d) in changed.items() for p in passages(f, text)]
        vectors = embedder([p.text for p in new]) if new else []
        for file in [*gone, *changed]:
            db.execute("DELETE FROM passages WHERE file = ?", (file,))
            db.execute("DELETE FROM files WHERE file = ?", (file,))
        db.executemany(
            "INSERT INTO passages VALUES (?, ?, ?, ?)",
            [
                (p.file, p.line, p.text, array("f", v).tobytes())
                for p, v in zip(new, vectors, strict=False)
            ],
        )
        db.executemany(
            "INSERT INTO files VALUES (?, ?)", [(f, digest) for f, (_t, digest) in changed.items()]
        )
        db.commit()
        total = db.execute("SELECT COUNT(*) FROM passages").fetchone()[0]
    finally:
        db.close()
    return {
        "embedded": len(new),
        "files_changed": len(changed),
        "removed": len(gone),
        "passages": total,
    }


def stored(root: Path) -> list[tuple[str, int, str, array]]:
    """Every passage of the index with its vector; none without an index."""
    if not (root / INDEX).is_file():
        return []
    db = _open(root)
    try:
        rows = db.execute("SELECT file, line, text, vector FROM passages").fetchall()
    finally:
        db.close()
    found = []
    for file, line, text, blob in rows:
        vector = array("f")
        vector.frombytes(blob)
        found.append((file, line, text, vector))
    return found


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--root", type=Path, default=Path.cwd())
    args = parser.parse_args(argv)
    try:
        done = update(read_product_config(args.root))
    except ConfigError as err:
        print(err.message, file=sys.stderr)
        return 2
    except EmbedError as err:
        print(f"The approver_bot's memory cannot be indexed: {err}", file=sys.stderr)
        return 2
    print(json.dumps(done, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
