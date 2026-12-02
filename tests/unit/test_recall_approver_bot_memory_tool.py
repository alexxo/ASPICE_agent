"""tools/recall_approver_bot_memory_tool.py and the memory's index: the records of one decision."""

import hashlib

import pytest
from product_builder import build_python_product

from adapters.embed_approver_bot_memory_adapter import EmbedError, embed
from tools.index_approver_bot_memory_tool import BRIEF, INDEX, passages, update
from tools.read_product_config_tool import (
    ConfigError,
    read_approver_bot_config,
    read_product_config,
)
from tools.recall_approver_bot_memory_tool import TooMuch, linked, recall

LOCKOUT = "src/auth_service/lockout.py"


def words(texts):
    """A stand-in for the local model: one dimension per hashed word."""
    vectors = []
    for text in texts:
        vector = [0.0] * 64
        for word in text.lower().split():
            vector[int(hashlib.md5(word.encode()).hexdigest(), 16) % 64] += 1.0
        vectors.append(vector)
    return vectors


class Counting:
    def __init__(self):
        self.texts = 0

    def __call__(self, texts):
        self.texts += len(texts)
        return words(texts)


@pytest.fixture
def product(tmp_path):
    return build_python_product(tmp_path / "product")


def _memory(root, memory):
    (root / "approver_bot_config.yaml").write_text(
        "product_class: standard\napprover_bot_allowed_modes: [person_decides]\n"
        f"approver_bot_memory: {memory}\n"
    )
    (root / BRIEF).write_text(
        "```yaml approver_bot_intent_brief\npurpose: Sign in safely.\n"
        "priorities: [Lock out attackers, not typos.]\nred_lines: []\nask_me: []\n```\n"
    )
    return read_product_config(root)


def test_a_changed_unit_links_its_design_its_requirements_and_their_answers(product):
    found = linked(read_product_config(product), [LOCKOUT])
    assert found["docs/design/auth-service.md"] == "linked: the design of auth-service"
    assert found["docs/requirements/login.md"].startswith("linked: REQ-00")
    assert found["docs/requirements/questions.yaml"] == (
        "linked: the answers to the requirements' questions"
    )
    assert "docs/design/web-app.md" not in found


def test_a_changed_record_links_itself(product):
    found = linked(read_product_config(product), ["docs/wishes.md"])
    assert found == {"docs/wishes.md": "linked: the pull request changes it"}


def test_too_many_linked_records_go_to_the_person(product):
    with pytest.raises(TooMuch, match="the person decides it"):
        recall(_memory(product, "links_only"), "Is 5 the limit?", [LOCKOUT], budget=100)


def test_links_only_recalls_no_similar_passage(product):
    found = recall(_memory(product, "links_only"), "Is 5 the limit?", [LOCKOUT], embedder=None)
    assert found and all(r["why"].startswith("linked:") for r in found)


def test_links_and_rag_adds_the_most_similar_passages_best_first(product):
    config = _memory(product, "links_and_rag")
    found = recall(config, "Lock out attackers, not typos", [LOCKOUT], embedder=words)
    similar = [r for r in found if r["why"].startswith("similar:")]
    assert similar and similar[0]["source"].startswith(BRIEF.as_posix())
    scores = [float(r["why"].split()[-1]) for r in similar]
    assert scores == sorted(scores, reverse=True)
    linked_files = {r["source"] for r in found if r["why"].startswith("linked:")}
    assert not any(r["source"].split(":")[0] in linked_files for r in similar)


def test_the_index_embeds_only_what_changed(product):
    config = _memory(product, "links_and_rag")
    first, second = Counting(), Counting()
    update(config, first)
    update(config, second)
    assert first.texts > 0 and second.texts == 0
    (product / BRIEF).write_text((product / BRIEF).read_text() + "\nA new line.\n")
    third = Counting()
    done = update(config, third)
    assert third.texts == len(passages("b", (product / BRIEF).read_text()))
    assert done["files_changed"] == 1 and (product / INDEX).is_file()


def test_passages_keep_their_first_line():
    text = "\n".join(["a" * 700, "", "b" * 700, "", "c"])
    assert [(p.line, p.text[0]) for p in passages("f.md", text)] == [(1, "a"), (5, "c")]


def test_without_ollama_the_person_is_told_what_to_install(monkeypatch):
    monkeypatch.setenv("QF_OLLAMA_URL", "http://127.0.0.1:9")
    with pytest.raises(EmbedError, match="brew install ollama"):
        embed(["x"])


def test_a_missing_model_is_named(monkeypatch):
    import urllib.error
    import urllib.request

    def refuse(request, timeout):
        raise urllib.error.HTTPError(request.full_url, 404, "not found", {}, None)

    monkeypatch.setattr(urllib.request, "urlopen", refuse)
    with pytest.raises(EmbedError, match="ollama pull nomic-embed-text"):
        embed(["x"])


# ── the approver_bot's configuration ───────────────────────────────────────


def test_without_a_configuration_the_person_decides(product):
    bot = read_approver_bot_config(product)
    assert not bot.present and bot.allows("person_decides")
    assert not bot.allows("bot_proposes_person_decides")


def test_a_critical_product_allows_no_mode_but_the_persons(product):
    (product / "approver_bot_config.yaml").write_text(
        "product_class: critical\napprover_bot_allowed_modes: [person_decides, bot_decides_all]\n"
        "approver_bot_memory: links_only\n"
    )
    bot = read_approver_bot_config(product)
    assert bot.critical and not bot.allows("bot_decides_all")


def test_a_configuration_breaking_its_contract_is_an_error(product):
    (product / "approver_bot_config.yaml").write_text("product_class: standard\n")
    with pytest.raises(ConfigError) as err:
        read_approver_bot_config(product)
    assert err.value.rule == "INVALID_APPROVER_BOT_CONFIG"
