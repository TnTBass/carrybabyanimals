"""Require a changelog change alongside releasable working-tree changes."""
import argparse
import os
import re
import subprocess

from release_notes import ROOT, section_name

CHANGELOGS = {"CHANGELOG.md", "INTERNAL_CHANGELOG.md"}
RELEASABLE = re.compile(
    r"^(?:src/|gradle/|scripts/|\.github/workflows/|changelogs/|"
    r"(?:(?:fabric|neoforge)/)?(?:build\.gradle|gradle\.properties)$|"
    r"gradlew(?:\.bat)?$|settings\.gradle$|fabric\.mod\.json$|AGENTS\.md$|CLAUDE\.md$)"
)


def changed_paths(root):
    status = subprocess.check_output(
        ["git", "status", "--porcelain=v1", "-z", "--untracked-files=all", "--no-renames"],
        cwd=root,
    )
    return {os.fsdecode(entry[3:]) for entry in status.split(b"\0") if entry}


def check(root):
    for name in sorted(CHANGELOGS):
        content = (root / name).read_text(encoding="utf-8-sig")
        if not any(section_name(line) == "Unreleased" for line in content.splitlines()):
            raise ValueError(f"{name} must contain a '## Unreleased' section.")
    paths = changed_paths(root)
    relevant = sorted(path for path in paths if RELEASABLE.match(path))
    if relevant and not paths & CHANGELOGS:
        raise ValueError(
            "Releasable changes require CHANGELOG.md or INTERNAL_CHANGELOG.md to change. "
            f"Relevant files: {', '.join(relevant)}"
        )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo-root", type=type(ROOT), default=ROOT)
    args = parser.parse_args()
    try:
        check(args.repo_root)
    except (OSError, ValueError, subprocess.CalledProcessError) as exc:
        parser.exit(1, f"{exc}\n")
    print("Changelog gate passed.")
