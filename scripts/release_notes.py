"""Render the public notes shared by local review and release workflows."""
import argparse
from pathlib import Path
import re
import sys

from release_notes_style import style_error

ROOT = Path(__file__).resolve().parent.parent
LOADERS = ("fabric", "neoforge")
BASE_VERSION = r"[0-9]+\.[0-9]+\.[0-9]+"
MC_VERSION = r"[0-9]+(?:\.[0-9]+)+"
RELEASE_VERSION = rf"{BASE_VERSION}(?:\+mc{MC_VERSION})?"
HEADING = re.compile(r"^##[ \t]+(.+?)[ \t]*$")


def section_name(line):
    match = HEADING.fullmatch(line)
    if match:
        name = re.split(r"[ \t]+[—-][ \t]+", match[1], maxsplit=1)[0].strip()
        if name.startswith("[") and name.endswith("]"):
            return name[1:-1]
        return name
    return None


def render(root, version, loader=None):
    if not re.fullmatch(RELEASE_VERSION, version):
        raise ValueError(f"Invalid release version: {version}")
    lines = (root / "CHANGELOG.md").read_text(encoding="utf-8-sig").split("\n")
    start = next((i for i, line in enumerate(lines) if section_name(line) == version), None)
    if start is None:
        raise ValueError(f"CHANGELOG.md has no public section for {version}.")
    end = next((i for i in range(start + 1, len(lines)) if section_name(lines[i]) is not None), len(lines))
    body = "\n".join(lines[start + 1:end]).strip("\n")
    if not body.strip():
        raise ValueError(f"CHANGELOG.md section {version} is empty.")
    notes = f"{body}\n"
    if loader:
        extra_path = root / "changelogs" / version / f"{loader}.md"
        if extra_path.exists():
            content = extra_path.read_text(encoding="utf-8-sig")
            extra = content.strip("\n")
            if not extra.strip():
                raise ValueError(f"{extra_path} is empty.")
            error = style_error(enumerate(content.split("\n"), start=1), extra_path.relative_to(root))
            if error:
                raise ValueError(error)
            notes = f"{extra}\n"
    return notes.encode("utf-8")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("version")
    parser.add_argument("--loader", choices=LOADERS)
    parser.add_argument("--repo-root", type=Path, default=ROOT)
    args = parser.parse_args()
    try:
        sys.stdout.buffer.write(render(args.repo_root, args.version, args.loader))
    except (OSError, ValueError) as exc:
        parser.exit(1, f"{exc}\n")


if __name__ == "__main__":
    main()
