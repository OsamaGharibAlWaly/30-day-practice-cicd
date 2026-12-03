"""Path-guarded helper for practising code injection inside one project.

Only projects/1, projects/2, and projects/3 are writable. The helper refuses
absolute paths, parent traversal, .git, and root files such as workflow YAML.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
ALLOWED_ROOTS = [(ROOT / "projects" / n).resolve() for n in ("1", "2", "3")]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--target", required=True, help="path under projects/1|2|3")
    parser.add_argument("--text", help="literal content to write")
    parser.add_argument("--content-file", help="read content from this file")
    parser.add_argument("--append", action="store_true", help="append instead of overwrite")
    return parser.parse_args()


def validate_target(raw: str) -> Path:
    target = Path(raw)
    if target.is_absolute() or any(part in {"..", ".git"} for part in target.parts):
        raise SystemExit("refused: target must be relative and cannot contain '..' or '.git'")

    resolved = (ROOT / target).resolve()
    if not any(resolved == base or base in resolved.parents for base in ALLOWED_ROOTS):
        raise SystemExit("refused: target must be inside projects/1, projects/2, or projects/3")
    return resolved


def read_content(args: argparse.Namespace) -> str:
    if args.text is not None:
        return args.text
    if args.content_file is not None:
        return Path(args.content_file).read_text(encoding="utf-8")
    if sys.stdin.isatty():
        raise SystemExit("provide --text, --content-file, or piped stdin")
    return sys.stdin.read()


def main() -> None:
    args = parse_args()
    target = validate_target(args.target)
    content = read_content(args)
    target.parent.mkdir(parents=True, exist_ok=True)
    mode = "a" if args.append else "w"
    with target.open(mode, encoding="utf-8") as handle:
        handle.write(content)
    print(f"wrote {len(content)} chars to {target.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
