from __future__ import annotations

import json
import re
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SKILL_DIR = ROOT / "skills" / "grill-me"
SKILL_PATH = SKILL_DIR / "SKILL.md"
TEXT_SUFFIXES = {".json", ".md", ".py", ".txt", ".yaml", ".yml"}
TEXT_NAMES = {".editorconfig", ".gitattributes", ".gitignore", "LICENSE", "NOTICE", "VERSION"}


def require(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def read_utf8(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def text_files() -> list[Path]:
    return [
        path
        for path in ROOT.rglob("*")
        if path.is_file()
        and ".git" not in path.parts
        and "__pycache__" not in path.parts
        and (path.suffix in TEXT_SUFFIXES or path.name in TEXT_NAMES)
    ]


def test_repository_text_is_utf8() -> None:
    for path in text_files():
        read_utf8(path)


def test_skill_frontmatter() -> None:
    text = read_utf8(SKILL_PATH)
    match = re.match(r"\A---\n(.*?)\n---\n", text, re.DOTALL)
    require(match is not None, "SKILL.md must start with YAML frontmatter")
    keys = {
        line.split(":", 1)[0].strip()
        for line in match.group(1).splitlines()
        if ":" in line
    }
    require(keys == {"name", "description"}, "frontmatter must contain only name and description")
    require("name: grill-me" in match.group(1), "skill name must match its folder")


def test_behavioral_contract_is_explicit() -> None:
    text = read_utf8(SKILL_PATH)
    normalized = " ".join(text.split())
    required_fragments = [
        "Ask exactly one question per turn",
        "[Main Q2/7",
        "[Follow-up Q2.F1",
        "[Added main Q8",
        "two consecutive follow-ups",
        "deeper than two follow-up levels",
        "Every non-superseded main question has been asked",
        "Do not implement",
    ]
    for fragment in required_fragments:
        require(fragment in normalized, f"missing behavioral contract: {fragment}")


def test_agent_metadata() -> None:
    text = read_utf8(SKILL_DIR / "agents" / "openai.yaml")
    require('display_name: "Grill Me"' in text, "missing display name")
    require("$grill-me" in text, "default prompt must explicitly mention $grill-me")


def test_eval_cases() -> None:
    data = json.loads(read_utf8(ROOT / "evals" / "cases.json"))
    require(data["schema_version"] == 1, "unexpected eval schema")
    require(len(data["cases"]) >= 5, "expected at least five behavioral cases")
    ids = [case["id"] for case in data["cases"]]
    require(len(ids) == len(set(ids)), "eval case IDs must be unique")
    for case in data["cases"]:
        require(case["prompt"].strip(), f"{case['id']} needs a prompt")
        require(len(case["expected"]) >= 2, f"{case['id']} needs multiple expectations")


def test_no_placeholders() -> None:
    markers = ("{{", "}}", "TODO", "CHANGEME")
    for path in text_files():
        if path == Path(__file__):
            continue
        text = read_utf8(path)
        for marker in markers:
            require(marker not in text, f"placeholder {marker!r} found in {path.relative_to(ROOT)}")


def main() -> int:
    tests = [
        test_repository_text_is_utf8,
        test_skill_frontmatter,
        test_behavioral_contract_is_explicit,
        test_agent_metadata,
        test_eval_cases,
        test_no_placeholders,
    ]
    for test in tests:
        test()
        print(f"PASS {test.__name__}")
    print(f"{len(tests)} tests passed")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except AssertionError as error:
        print(f"FAIL {error}", file=sys.stderr)
        raise SystemExit(1)
