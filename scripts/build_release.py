from __future__ import annotations

import argparse
import hashlib
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile


ROOT = Path(__file__).resolve().parents[1]
SKILL_DIR = ROOT / "skills" / "grill-me-plus"


def build(output_dir: Path) -> tuple[Path, Path]:
    version = (ROOT / "VERSION").read_text(encoding="utf-8").strip()
    if not version:
        raise ValueError("VERSION must not be empty")

    output_dir.mkdir(parents=True, exist_ok=True)
    archive = output_dir / f"grill-me-plus-{version}.zip"

    files = sorted(path for path in SKILL_DIR.rglob("*") if path.is_file())
    if not files:
        raise ValueError("skill folder contains no files")

    with ZipFile(archive, "w", compression=ZIP_DEFLATED) as bundle:
        for path in files:
            relative = Path("grill-me-plus") / path.relative_to(SKILL_DIR)
            bundle.write(path, relative.as_posix())

    digest = hashlib.sha256(archive.read_bytes()).hexdigest()
    checksum = archive.with_suffix(".zip.sha256")
    checksum.write_text(f"{digest}  {archive.name}\n", encoding="utf-8", newline="\n")
    print(archive)
    print(checksum)
    return archive, checksum


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Build a deterministic Grill Me Plus skill archive"
    )
    parser.add_argument("--output", type=Path, default=ROOT / "dist")
    args = parser.parse_args()
    build(args.output.resolve())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
