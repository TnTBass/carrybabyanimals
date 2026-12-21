"""Exercise the changelog gate with disposable Git repositories."""
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

from release_notes import ROOT


class ChangelogPolicyTest(unittest.TestCase):
    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.repo = Path(directory.name)
        self.git("init", "-q")
        self.write("CHANGELOG.md", "# Public\n\n## Unreleased\n")
        self.write("INTERNAL_CHANGELOG.md", "# Internal\n\n## Unreleased\n")
        self.git("add", ".")
        self.git("-c", "user.name=Test", "-c", "user.email=test@example.invalid",
                 "-c", "commit.gpgsign=false", "-c", "core.hooksPath=.", "commit", "-qm", "fixture")

    def git(self, *args):
        subprocess.run(["git", *args], cwd=self.repo, check=True)

    def write(self, name, content):
        path = self.repo / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")

    def gate(self):
        return subprocess.run(
            [sys.executable, "-B", str(ROOT / "scripts/check-changelogs.py"), "--repo-root", str(self.repo)],
            capture_output=True, text=True,
        )

    def test_untracked_and_staged_source_requires_public_or_internal_note(self):
        path = "src/é -> fixture.java"
        self.write(path, "class Fixture {}")
        for staged in (False, True):
            with self.subTest(staged=staged):
                if staged:
                    self.git("add", path)
                result = self.gate()
                self.assertEqual(result.returncode, 1)
                self.assertIn(path, result.stderr)
        self.write("CHANGELOG.md", "## Unreleased\n\n- Player change.\n")
        self.assertEqual(self.gate().returncode, 0)

    def test_build_workflow_and_loader_notes_require_changelog(self):
        for path in (
            "build.gradle", "fabric/build.gradle", "neoforge/build.gradle", "fabric/gradle.properties",
            "neoforge/gradle.properties", "gradlew", "gradlew.bat", ".github/workflows/release.yml",
            "changelogs/0.4.0+mc26.3/fabric.md",
        ):
            with self.subTest(path=path):
                self.write(path, "fixture")
                result = self.gate()
                self.assertEqual(result.returncode, 1)
                self.assertIn(path, result.stderr)
                self.write("INTERNAL_CHANGELOG.md", "## Unreleased\n\n- Maintainer change.\n")
                self.assertEqual(self.gate().returncode, 0)
                self.git("restore", "INTERNAL_CHANGELOG.md")
                (self.repo / path).unlink()

    def test_clean_docs_and_missing_sections(self):
        self.assertEqual(self.gate().returncode, 0)
        self.write("docs/superpowers/plan.md", "# Draft")
        self.assertEqual(self.gate().returncode, 0)
        for name in ("CHANGELOG.md", "INTERNAL_CHANGELOG.md"):
            with self.subTest(name=name):
                self.write(name, "# Missing Unreleased\n")
                self.assertIn("must contain", self.gate().stderr)
                self.git("restore", name)


if __name__ == "__main__":
    unittest.main(verbosity=2)
