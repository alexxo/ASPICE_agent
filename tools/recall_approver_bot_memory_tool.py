"""Recall what the approver_bot needs for one decision: the linked records, then the similar ones.

The approver_bot decides as the person would, from what the person decided and
wrote, never from the author's reasoning. For one decision this tool hands it
the relevant records, each saying why it is there:

1. linked — traced from the files the pull request changes: a changed record
   itself; the detailed design of each component it touches; the requirements
   that component meets (architecture, `meets`); the decisions its design
   names; the answers to the requirements' questions. Linked records are certain,
   so they are never cut.
2. similar — with approver_bot_memory: links_and_rag, the passages of the other
   records most similar to the question, from the local index
   (tools/index_approver_bot_memory_tool.py, brought up to date first), best
   first, until the budget is full (D114 A). The least similar are left out,
   never the oldest.

When the linked records alone exceed the budget the tool hands the decision to
the person: it prints why and exits 3 (D113, D114). The intent brief and the
person's overrules are not repeated here: the session reads them once, when it
starts. Nothing here calls an LLM; the approver_bot alone decides (D102 A).

    python tools/recall_approver_bot_memory_tool.py --question TEXT \\
        [--files PATH ... | --pull-request N] [--budget CHARS] [--root PRODUCT]

For a choice of the orchestrator (D130 A), name the files the choice is about
with --files, or none: then only the similar passages answer.

Prints the records as JSON. Exit 0 recalled, 3 too much for one decision (ask
the person), 2 cannot run (what to install or start).
"""

from __future__ import annotations

import argparse
import json
import math
import re
import sys
from collections.abc import Callable
from pathlib import Path

if __package__ in (None, ""):  # run as a script: make the framework's packages importable
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from adapters.embed_approver_bot_memory_adapter import EmbedError, embed  # noqa: E402
from tools.index_approver_bot_memory_tool import records, stored, update  # noqa: E402
from tools.read_product_config_tool import (  # noqa: E402
    ConfigError,
    ProductConfig,
    read_approver_bot_config,
    read_product_config,
)

__all__ = ["BUDGET", "TooMuch", "linked", "recall", "similar"]

BUDGET = 60_000  # characters of records for one decision, about 15 000 tokens
MOST = 12  # similar passages at most


class TooMuch(Exception):
    """The linked records alone exceed the budget: the person decides."""


def _component(config: ProductConfig, path: str) -> str | None:
    """The component a changed file belongs to: its detailed design, or code under
    code_dir/<component>/."""
    design = config.relative(config.detailed_design_dir).rstrip("/") + "/"
    code = config.relative(config.code_dir).rstrip("/") + "/"
    if path.startswith(design):
        return Path(path).name.split(".")[0]
    if path.startswith(code) and "/" in path[len(code) :]:
        folder = path[len(code) :].split("/")[0]
        for name in (folder, folder.replace("_", "-")):  # a Python package names it with _
            if (config.detailed_design_dir / f"{name}.md").is_file():
                return name
    return None


def linked(config: ProductConfig, files) -> dict[str, str]:
    """The records traced from the changed files: path → why."""
    from tools.read_integration_tool import read_architecture
    from tools.read_requirements_tool import read_requirements

    root = config.root
    known = {p.relative_to(root).as_posix() for p in records(config)}
    found: dict[str, str] = {}
    met = False  # a requirement is linked: its questions' answers are too
    components = []
    for path in sorted(set(files)):
        if path in known:
            found[path] = "linked: the pull request changes it"
        component = _component(config, path)
        if component and component not in components:
            components.append(component)
    meets = read_architecture(config).meets
    requirements = read_requirements(config)
    decisions = sorted(config.decisions_dir.glob("*.md")) if config.decisions_dir.is_dir() else []
    for component in components:
        design = config.detailed_design_dir / f"{component}.md"
        if not design.is_file():
            continue
        found.setdefault(config.relative(design), f"linked: the design of {component}")
        uids = set(meets.get(component, []))
        for requirement in requirements:
            uid = requirement.text("uid")
            if uid in uids:
                met = True
                found.setdefault(requirement.file, f"linked: {uid}, which {component} meets")
        text = design.read_text(encoding="utf-8", errors="replace")
        for decision in decisions:
            if _cites(text, decision):
                why = f"linked: the design of {component} cites it"
                found.setdefault(config.relative(decision), why)
    questions = config.requirements_dir / "questions.yaml"
    if met and questions.is_file():
        why = "linked: the answers to the requirements' questions"
        found.setdefault(config.relative(questions), why)
    return found


def _cites(text: str, decision: Path) -> bool:
    """Whether a design names a decision record: by its file name, or as ADR-<number>."""
    if decision.stem in text:
        return True
    number = decision.name.split("-")[0]
    return number.isdigit() and re.search(rf"\bADR-0*{int(number)}\b", text) is not None


def _cosine(a, b) -> float:
    dot = sum(x * y for x, y in zip(a, b, strict=False))
    norm = math.sqrt(sum(x * x for x in a)) * math.sqrt(sum(y * y for y in b))
    return dot / norm if norm else 0.0


def similar(
    config: ProductConfig,
    question: str,
    leave_out: set[str],
    room: int,
    embedder: Callable[[list[str]], list[list[float]]] = embed,
) -> list[dict]:
    """The passages most similar to the question, best first, within room characters."""
    update(config, embedder)
    passages = [p for p in stored(config.root) if p[0] not in leave_out]
    if not passages or room <= 0:
        return []
    (query,) = embedder([question])
    ranked = sorted(passages, key=lambda p: _cosine(query, p[3]), reverse=True)
    found = []
    for file, line, text, vector in ranked[:MOST]:
        if len(text) > room:
            continue
        room -= len(text)
        score = _cosine(query, vector)
        found.append({"source": f"{file}:{line}", "why": f"similar: {score:.2f}", "text": text})
    return found


def recall(
    config: ProductConfig,
    question: str,
    files,
    budget: int = BUDGET,
    embedder: Callable[[list[str]], list[list[float]]] = embed,
) -> list[dict]:
    """The records for one decision: linked ones whole, then similar passages."""
    found = []
    for path, why in linked(config, files).items():
        text = (config.root / path).read_text(encoding="utf-8", errors="replace")
        found.append({"source": path, "why": why, "text": text})
    used = sum(len(r["text"]) for r in found)
    if used > budget:
        raise TooMuch(
            f"The records linked to this decision hold {used} characters, more than the "
            f"{budget} one decision may read: the person decides it. To let the approver_bot "
            "decide such changes, split them into smaller pull requests."
        )
    if read_approver_bot_config(config.root).memory == "links_and_rag":
        leave_out = {r["source"] for r in found}
        found += similar(config, question, leave_out, budget - used, embedder)
    return found


def _files(root: Path, number: int) -> list[str]:
    from tools.read_host_tool import read_host, repository

    pull = read_host().pull_request(repository(root), number)
    if pull is None:
        raise ValueError(f"No pull request {number}.")
    return list(pull.files)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--root", type=Path, default=Path.cwd())
    parser.add_argument("--question", required=True, help="what is to be decided, in words")
    which = parser.add_mutually_exclusive_group()
    which.add_argument("--files", nargs="+", help="the files the pull request changes")
    which.add_argument("--pull-request", type=int, help="read its files from the host")
    parser.add_argument("--budget", type=int, default=BUDGET, help="characters at most")
    args = parser.parse_args(argv)
    from tools.read_host_tool import HostError

    try:
        config = read_product_config(args.root)
        files = args.files or (_files(config.root, args.pull_request) if args.pull_request else [])
        found = recall(config, args.question, files, args.budget)
    except TooMuch as err:
        print(json.dumps({"ask_person": str(err), "records": []}, indent=2))
        return 3
    except ConfigError as err:
        print(err.message, file=sys.stderr)
        return 2
    except EmbedError as err:
        print(f"The approver_bot's memory cannot search: {err}", file=sys.stderr)
        return 2
    except (HostError, ValueError) as err:
        print(err, file=sys.stderr)
        return 2
    print(json.dumps({"ask_person": None, "records": found}, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
