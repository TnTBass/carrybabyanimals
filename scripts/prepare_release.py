"""Resolve release artifacts and render notes from a tagged source tree."""
import argparse
import json
import os
from pathlib import Path
import re
import sys

from release_notes import BASE_VERSION, LOADERS, MC_VERSION, ROOT, render


def release_versions(root, tag, *, historical=False):
    properties = dict(
        line.split("=", 1)
        for line in (root / "gradle.properties").read_text(encoding="utf-8").splitlines()
        if "=" in line and not line.lstrip().startswith("#")
    )
    version = properties.get("mod_version", "")
    minecraft = properties.get("minecraft_version", "")
    if not re.fullmatch(MC_VERSION, minecraft):
        raise ValueError(f"Invalid minecraft_version: {minecraft}")
    full = rf"{BASE_VERSION}\+mc{re.escape(minecraft)}"
    legacy = historical and re.fullmatch(BASE_VERSION, version)
    if tag != f"v{version}" or not (legacy or re.fullmatch(full, version)):
        raise ValueError(f"Tag {tag} must match mod_version ({version}) and Minecraft ({minecraft}).")
    return version, minecraft, f"{version}+mc{minecraft}" if legacy else version


def runtime_name(loader, artifact_version):
    return f"carrybabyanimals-{loader}-{artifact_version}.jar"


def published_asset(names, loader, version, artifact_version):
    candidates = [runtime_name(loader, artifact_version)]
    if version != artifact_version:
        candidates.append(f"carrybabyanimals-{version}-{loader}.jar")
        if loader == "fabric":
            candidates.append(f"carrybabyanimals-{version}.jar")
    for candidate in candidates:
        if candidate in names:
            return candidate
    raise ValueError(f"No published {loader} runtime jar found (expected {' or '.join(candidates)}).")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("tag")
    parser.add_argument("--repo-root", type=Path, default=ROOT)
    parser.add_argument("--retry-loader", choices=LOADERS, help="Read GitHub release asset JSON from stdin.")
    parser.add_argument("--notes-dir", type=Path, required=True)
    args = parser.parse_args()
    try:
        version, minecraft, artifact_version = release_versions(
            args.repo_root, args.tag, historical=bool(args.retry_loader)
        )
        args.notes_dir.mkdir(parents=True, exist_ok=True)
        outputs = {"version": version, "minecraft": minecraft}
        if args.retry_loader:
            names = {asset["name"] for asset in json.load(sys.stdin)["assets"]}
            outputs["asset"] = published_asset(names, args.retry_loader, version, artifact_version)
            (args.notes_dir / "release-notes.md").write_bytes(render(args.repo_root, version, args.retry_loader))
        else:
            (args.notes_dir / "release-notes.md").write_bytes(render(args.repo_root, version))
            for loader in LOADERS:
                # Validate both marketplace notes before creating the GitHub release.
                render(args.repo_root, version, loader)
        with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as output:
            for key, value in outputs.items():
                print(f"{key}={value}", file=output)
    except (KeyError, OSError, ValueError) as exc:
        parser.exit(1, f"{exc}\n")


if __name__ == "__main__":
    main()
