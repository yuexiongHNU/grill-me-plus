from __future__ import annotations

import hashlib
from pathlib import Path
from zipfile import ZipFile


ROOT = Path(__file__).resolve().parents[1]


def main() -> int:
    version = (ROOT / "VERSION").read_text(encoding="utf-8").strip()
    archive = ROOT / "dist" / f"grill-me-plus-{version}.zip"
    checksum = archive.with_suffix(".zip.sha256")
    expected_digest, expected_name = checksum.read_text(encoding="utf-8").split()

    assert expected_name == archive.name
    assert hashlib.sha256(archive.read_bytes()).hexdigest() == expected_digest

    with ZipFile(archive) as bundle:
        names = set(bundle.namelist())
        assert "grill-me-plus/SKILL.md" in names
        assert "grill-me-plus/agents/openai.yaml" in names
        assert len(names) == 2
        assert all(not name.startswith("/") and ".." not in Path(name).parts for name in names)

    print("PASS release archive contents and checksum")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
