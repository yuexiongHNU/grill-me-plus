from __future__ import annotations

import json
import re
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SKILL_DIR = ROOT / "skills" / "grill-me-plus"
SKILL_PATH = SKILL_DIR / "SKILL.md"
COMPATIBILITY_PATH = ROOT / "docs" / "compatibility.md"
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
    require(
        re.search(r"^name: grill-me-plus$", match.group(1), re.MULTILINE) is not None,
        "skill name must match its folder",
    )


def test_behavioral_contract_is_explicit() -> None:
    text = read_utf8(SKILL_PATH)
    normalized = " ".join(text.split())
    required_fragments = [
        "Ask exactly one question per turn",
        "[Main Q2/7",
        "[Follow-up Q2.F1",
        "[Added main Q8",
        "follow_up_cap",
        "ceiling, never a quota",
        "A branch may use any number from `0` to its configured cap",
        "Stop asking follow-ups as soon as",
        "per-branch overrides",
        "1/4",
        "Every non-superseded main question has been asked",
        "Do not implement",
        "sustained collaboration between a user and an Agent on large or evolving proposals",
        "/grill-me-plus in slash-command hosts",
        "@skill:grill-me-plus in WorkBuddy",
    ]
    for fragment in required_fragments:
        require(fragment in normalized, f"missing behavioral contract: {fragment}")
    require(
        "two consecutive follow-ups" not in normalized,
        "legacy fixed follow-up limit must not remain",
    )


def test_agent_metadata() -> None:
    text = read_utf8(SKILL_DIR / "agents" / "openai.yaml")
    require('display_name: "Grill Me Plus"' in text, "missing display name")
    require(
        "$grill-me-plus" in text,
        "default prompt must explicitly mention $grill-me-plus",
    )


def test_eval_cases() -> None:
    data = json.loads(read_utf8(ROOT / "evals" / "cases.json"))
    require(data["schema_version"] == 2, "unexpected eval schema")
    require(len(data["cases"]) >= 8, "expected at least eight behavioral cases")
    ids = [case["id"] for case in data["cases"]]
    require(len(ids) == len(set(ids)), "eval case IDs must be unique")
    for case in data["cases"]:
        require(case["prompt"].strip(), f"{case['id']} needs a prompt")
        require(len(case["expected"]) >= 2, f"{case['id']} needs multiple expectations")


def test_localized_readmes() -> None:
    readmes = [
        "README.md",
        "README.zh-CN.md",
        "README.ja.md",
        "README.fr.md",
    ]
    install_command = (
        "npx skills add yuexiongHNU/grill-me-plus --skill grill-me-plus -g"
    )
    best_fit_markers = {
        "README.md": "**Best fit:**",
        "README.zh-CN.md": "**更适合的场景：**",
        "README.ja.md": "**最適な利用場面：**",
        "README.fr.md": "**Cas d'usage privilégié :**",
    }
    for name in readmes:
        text = read_utf8(ROOT / name)
        for target in readmes:
            require(
                f"]({target})" in text,
                f"{name} must link to {target}",
            )
        require("```mermaid" in text, f"{name} must include the workflow diagram")
        require(install_command in text, f"{name} must include the install command")
        require("$grill-me-plus" in text, f"{name} must include an invocation example")
        require(
            "docs/compatibility.md" in text,
            f"{name} must link to the compatibility guide",
        )
        for host in ("Claude Code", "Cursor", "WorkBuddy", "Hermes Agent"):
            require(host in text, f"{name} must list compatibility for {host}")
        require("LICENSE](LICENSE)" in text, f"{name} must link to the license")
        require("NOTICE](NOTICE)" in text, f"{name} must link to the notice")
        require(
            best_fit_markers[name] in text,
            f"{name} must explain the best-fit collaboration scenario",
        )


def test_cross_agent_compatibility_contract() -> None:
    text = read_utf8(COMPATIBILITY_PATH)
    required_fragments = [
        "Contract-tested",
        "Format-compatible",
        "Runtime validation pending",
        "--agent codex",
        "--agent claude-code",
        "--agent cursor",
        "--agent hermes-agent",
        "$grill-me-plus",
        "/grill-me-plus",
        "@skill:grill-me-plus",
        "~/.workbuddy/skills/grill-me-plus/",
        "Claude** means Claude Code",
        "agents/openai.yaml",
    ]
    for fragment in required_fragments:
        require(fragment in text, f"compatibility guide is missing: {fragment}")


def test_no_legacy_product_references() -> None:
    forbidden = {
        r"yuexiongHNU/grill-me(?!-plus)": "legacy repository URL",
        r"\$grill-me(?!-plus)": "legacy skill invocation",
        r"skills/grill-me(?!-plus)": "legacy skill path",
    }
    for path in text_files():
        if path == Path(__file__):
            continue
        text = read_utf8(path)
        for pattern, label in forbidden.items():
            require(
                re.search(pattern, text) is None,
                f"{label} found in {path.relative_to(ROOT)}",
            )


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
        test_localized_readmes,
        test_cross_agent_compatibility_contract,
        test_no_legacy_product_references,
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
