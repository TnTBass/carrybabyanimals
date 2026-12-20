#!/usr/bin/env python3
"""Require public release notes to be written for players and server admins."""
from __future__ import annotations

import argparse
import os
import sys
from dataclasses import dataclass
from pathlib import Path

from release_notes import section_name
from release_notes_style import style_error

DEFAULT_CHANGELOG = Path(__file__).resolve().parent.parent / "CHANGELOG.md"


@dataclass
class CheckResult:
    ok: bool
    message: str


def target_section_from_env() -> str:
    ref_name = os.environ.get("GITHUB_REF_NAME", "")
    if ref_name.startswith("v"):
        return ref_name[1:]
    return "Unreleased"


def read_section(changelog: Path, section: str) -> list[tuple[int, str]] | None:
    lines = changelog.read_text(encoding="utf-8-sig").splitlines()
    in_section = False
    section_lines: list[tuple[int, str]] = []

    for index, line in enumerate(lines, start=1):
        header = section_name(line)
        if header is not None:
            if in_section:
                break
            if header == section:
                in_section = True
            continue

        if in_section:
            section_lines.append((index, line))

    return section_lines if in_section else None


def check_changelog(changelog: Path, section: str) -> CheckResult:
    section_lines = read_section(changelog, section)
    if section_lines is None:
        return CheckResult(False, f"Could not find changelog section '{section}' in {changelog}.")

    error = style_error(section_lines, f"CHANGELOG.md section '{section}'")
    if error:
        return CheckResult(False, error)
    return CheckResult(True, f"Changelog section '{section}' is written in release-note style.")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--changelog", type=Path, default=DEFAULT_CHANGELOG)
    parser.add_argument("--section", default=target_section_from_env())
    args = parser.parse_args(argv)

    result = check_changelog(args.changelog, args.section)
    print(result.message, file=sys.stderr if not result.ok else sys.stdout)
    return 0 if result.ok else 1


if __name__ == "__main__":
    sys.exit(main())
