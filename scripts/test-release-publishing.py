"""Check release preparation and the marketplace publishing source contracts."""
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
import unittest

from prepare_release import published_asset, release_versions
from release_notes import ROOT, render


def read(name):
    return (ROOT / name).read_text(encoding="utf-8")


def current_requirements_row():
    properties = dict(line.split("=", 1) for line in read("gradle.properties").splitlines() if "=" in line)
    columns = (
        properties["mod_version"].split("+", 1)[0],
        properties["minecraft_version"],
        properties["loader_version"],
        properties["fabric_version"],
        properties["neoforge_version"],
    )
    return "| " + " | ".join(columns) + " |"


class PublishingSourcesTest(unittest.TestCase):
    def test_metadata_sync(self):
        workflow = read('.github/workflows/sync-marketplace-metadata.yml')
        self.assertIn('workflow_dispatch', workflow)
        self.assertIn('-SyncDescriptionOnly', workflow)
        self.assertIn('docs/marketplace-description.md', workflow)
        self.assertIn('CurseForge upload API does not expose project-page description updates', workflow)

    def test_modrinth(self):
        script = read('scripts/upload-modrinth.ps1')
        self.assertIn('[string] $Slug = "carrybabyanimals"', script)
        self.assertIn('[string] $DescriptionPath = "docs/marketplace-description.md"', script)
        self.assertIn('[switch] $SyncDescriptionOnly', script)
        self.assertIn('$projectPatch.body', script)
        self.assertIn('DescriptionSynced', script)
        self.assertIn('server_only_client_optional', script)
        self.assertIn('client_side = "optional"', script)
        self.assertIn('server_side = "required"', script)
        self.assertIn('[ValidateSet("fabric", "neoforge")]', script)
        self.assertIn('[string] $Loader = "fabric"', script)
        self.assertIn('$artifactVersion = "$baseVersion+mc$MinecraftVersion"', script)
        self.assertIn('$modrinthVersionNumber = $artifactVersion', script)
        self.assertIn('name = "Carry Baby Animals $baseVersion for Minecraft $MinecraftVersion"', script)
        self.assertNotIn('$modrinthVersionNumber = "$Version-$Loader"', script)
        self.assertNotIn('$loaderDisplayName = if ($Loader -eq "neoforge") { "NeoForge" } else { "Fabric" }', script)
        self.assertNotIn('name = $modrinthVersionNumber', script)
        self.assertIn('version_number = $modrinthVersionNumber', script)
        self.assertIn('if ($Loader -eq "fabric")', script)
        self.assertIn('P7dR8mSH', script)
        self.assertIn('dependency_type = "required"', script)
        self.assertNotIn('lzVo0Dll', script)
        self.assertIn('$matchingVersions = foreach ($projectVersion in $projectVersions)', script)
        self.assertIn('($versionNumbers -contains $projectVersion.version_number) -and ($projectVersion.loaders -contains $Loader)', script)
        self.assertIn('loaders = @($Loader)', script)
        self.assertIn('file_parts = @("mod")', script)
        self.assertIn('primary_file = "mod"', script)
        self.assertNotIn('SourcesJarPath', script)
        self.assertNotIn('FabricSourcesJarPath', script)
        self.assertNotIn('NeoForgeSourcesJarPath', script)
        self.assertNotIn('fabric-sources', script)
        self.assertNotIn('neoforge-sources', script)
        self.assertNotIn('loaders = @("fabric", "neoforge")', script)
        self.assertIn('PSObject.Properties.Name -contains "error"', script)
        self.assertIn('data=<', script)
        self.assertIn('curl', script)
        self.assertIn('EnvironmentSynced', script)

    def test_curseforge(self):
        script = read('scripts/upload-curseforge.ps1')
        self.assertIn('[string] $DescriptionPath = "docs/marketplace-description.md"', script)
        self.assertIn('[ValidateSet("fabric", "neoforge")]', script)
        self.assertIn('[string] $Loader = "fabric"', script)
        self.assertIn('CurseForge upload API does not expose project-page description updates', script)
        self.assertIn('CurseForge upload API does not expose Modrinth-style client/server side fields', script)
        self.assertIn('Get-CurseForgeGameVersionId', script)
        self.assertIn('metadata=<', script)
        self.assertIn('slug = "fabric-api"', script)
        self.assertIn('$relations = @()', script)
        self.assertIn('if ($relations.Count -gt 0)', script)
        self.assertIn('Get-CurseForgeGameVersionId -GameVersions $gameVersions -Name "NeoForge"', script)
        self.assertIn('type = "requiredDependency"', script)
        self.assertNotIn('slug = "fabric-permissions-api"', script)
        self.assertIn('errorCode', script)
        self.assertIn('CurseForgeFileId', script)
        self.assertIn('$curseForgeFile.id', script)

    def test_style_gate(self):
        build = read('build.gradle')
        self.assertIn('tasks.register("checkReleaseNotesStyle"', build)
        self.assertIn('scripts/check-changelog-style.py', build)
        self.assertIn('dependsOn tasks.named("checkReleaseNotesStyle")', build)

    def test_build_metadata(self):
        build = read('build.gradle')
        self.assertNotIn('.dirty.', build)
        self.assertNotIn('git status --porcelain', build)

    def test_metadata_floors(self):
        modrinthUpload = read('scripts/upload-modrinth.ps1')
        curseForgeUpload = read('scripts/upload-curseforge.ps1')
        fabricBuild = read('fabric/build.gradle')
        neoForgeToml = read('src/neoforge/resources/META-INF/neoforge.mods.toml')
        self.assertIn('inputs.property "minecraftVersion", rootProject.minecraft_version', fabricBuild)
        self.assertIn('inputs.property "fabricVersion", rootProject.fabric_version', fabricBuild)
        self.assertIn('versionRange="[${minecraftVersion},)"', neoForgeToml)
        self.assertIn('$MinecraftVersion = Get-GradleProperty "minecraft_version"', modrinthUpload)
        self.assertIn('game_versions = @($MinecraftVersion)', modrinthUpload)
        self.assertIn('$MinecraftVersion = Get-GradleProperty "minecraft_version"', curseForgeUpload)
        metadata = json.loads(read("src/fabric/resources/fabric.mod.json"))
        self.assertEqual(metadata["depends"]["minecraft"], ">=${minecraftVersion}")
        self.assertEqual(metadata["depends"]["fabric-api"], ">=${fabricVersion}")
        for key in ("depends", "suggests"):
            self.assertNotIn("fabric-permissions-api-v0", metadata.get(key, {}))

    def test_marketplace_description(self):
        description = read('docs/marketplace-description.md')
        self.assertIn('Carry Baby Animals', description)
        self.assertIn('father-daughter project by Tyler and Jasmine', description)
        self.assertIn('server', description)
        self.assertIn('client', description)
        self.assertIn('server-required and the client mod is highly recommended', description)
        self.assertIn('Marketplace environment metadata may list the client as optional', description)
        self.assertIn("NeoForge servers use NeoForge's built-in permission API", description)
        self.assertIn(current_requirements_row(), description)

    def test_readme(self):
        readme = read('README.md')
        self.assertIn('Carry Baby Animals', readme)
        self.assertIn('father-daughter project by Tyler and Jasmine', readme)
        self.assertIn('server-required and the client mod is highly recommended', readme)
        self.assertIn('Marketplace environment metadata may list the client as optional', readme)
        self.assertIn('Players without the mod can still connect to a modded server', readme)
        self.assertIn('allowedAnimals', readme)
        self.assertIn('blockedAnimals', readme)
        self.assertIn('allowCarryingOtherPlayersTamedAnimals', readme)
        self.assertIn('pettingCooldownTicks', readme)
        self.assertIn('Supported animal names:', readme)
        self.assertIn("NeoForge servers use NeoForge's built-in permission API", readme)
        self.assertIn('If no loader permission provider is active', readme)
        self.assertIn("Players cannot carry another player's tamed baby animals.", readme)
        self.assertIn(current_requirements_row(), readme)

    def test_release_and_retry_wiring(self):
        release = read(".github/workflows/release.yml")
        retry = read(".github/workflows/retry-curseforge-upload.yml")
        self.assertIn('"v*"', release)
        self.assertLess(release.index("scripts/prepare_release.py"), release.index("bash ./gradlew build"))
        self.assertIn('for loader in fabric neoforge', release)
        self.assertIn('for suffix in .jar -sources.jar', release)
        self.assertIn('$loader/build/libs/carrybabyanimals-$loader-$RELEASE_VERSION$suffix', release)
        self.assertIn('--notes-file build/release-notes.md', release)
        self.assertIn('gh release create "$GITHUB_REF_NAME" --verify-tag', release)
        self.assertIn("loader: [fabric, neoforge]", release)
        self.assertIn("destination: [modrinth, curseforge]", release)
        self.assertIn("fail-fast: false", release)
        self.assertIn("needs: release", release)
        self.assertIn("uses: ./.github/workflows/retry-curseforge-upload.yml", release)
        self.assertIn("workflow_dispatch:", retry)
        self.assertIn("workflow_call:", retry)
        self.assertIn("ref: refs/tags/${{ inputs.tag }}", retry)
        self.assertIn('--repo-root release-source', retry)
        self.assertIn('--retry-loader "$LOADER"', retry)
        self.assertIn('gh release download "$RELEASE_TAG" --pattern "$RELEASE_ASSET"', retry)
        for destination in ("modrinth", "curseforge"):
            self.assertIn(f"if: inputs.destination == '{destination}'", retry)
            self.assertIn(f"./scripts/upload-{destination}.ps1 -Version $env:RELEASE_VERSION "
                          "-MinecraftVersion $env:MINECRAFT_VERSION", retry)
        self.assertEqual(retry.count('-JarPath "build/marketplace/$env:RELEASE_ASSET"'), 2)
        self.assertEqual(retry.count('-ChangelogPath "build/marketplace/release-notes.md"'), 2)
        for token in ("gradlew", "release create", "release upload", "--clobber", "inputs.version"):
            self.assertNotIn(token, retry)
        self.assertNotIn("INTERNAL_CHANGELOG.md", release + retry)
        build = read("build.gradle")
        self.assertIn('dependsOn tasks.named("checkReleasePublishingSources")', build)
        self.assertIn("scripts/test-release-publishing.py", build)
        self.assertIn("scripts/release_notes.py", build)
        self.assertNotIn("pwsh", build)

    def test_manual_modrinth_retry_skips_listing_sync(self):
        retry = read(".github/workflows/retry-curseforge-upload.yml")
        dispatch, reusable = retry.split("  workflow_call:", 1)
        self.assertNotIn("sync_listing", dispatch)
        self.assertIn("sync_listing:\n        type: boolean\n        default: false", reusable)
        self.assertIn('-SkipListingSync:($env:SYNC_LISTING -ne "true")', reusable)
        self.assertIn("sync_listing: true", read(".github/workflows/release.yml"))
        self.assertIn("if ($SyncDescriptionOnly -or -not $SkipListingSync) {",
                      read("scripts/upload-modrinth.ps1"))

    def test_uploaders_use_rendered_body_and_tagged_minecraft(self):
        for destination in ("modrinth", "curseforge"):
            with self.subTest(destination=destination):
                script = read(f"scripts/upload-{destination}.ps1")
                self.assertIn('[string] $MinecraftVersion', script)
                self.assertIn('$artifactVersion = "$baseVersion+mc$MinecraftVersion"', script)
                self.assertIn('$Matches[2] -ne $MinecraftVersion', script)
                self.assertIn('return Get-Content -Raw -LiteralPath $resolvedPath -Encoding UTF8', script)
                self.assertIn('changelog = Read-PublicChangelog $ChangelogPath', script)
                self.assertIn('INTERNAL_CHANGELOG.md is maintainer-only', script)
        self.assertIn('Get-CurseForgeGameVersionId -GameVersions $gameVersions -Name "Client"', script)
        self.assertIn('Get-CurseForgeGameVersionId -GameVersions $gameVersions -Name "Server"', script)


class ReleasePreparationTest(unittest.TestCase):
    version = "0.4.0+mc26.3"

    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.repo = Path(directory.name)
        self.notes = self.repo / "output"
        self.outputs = self.repo / "github-output"
        self.fixture(self.version, "26.3")

    def fixture(self, version, minecraft):
        (self.repo / "gradle.properties").write_text(
            f"mod_version={version}\nminecraft_version={minecraft}\n", encoding="utf-8")
        (self.repo / "CHANGELOG.md").write_bytes(
            f"## Unreleased\r\n\r\n## [{version}]\r\n\r\n- Café  \r\n### Details\r\n\r\n## Older\r\n".encode())
        (self.repo / "INTERNAL_CHANGELOG.md").write_text("Internal secret", encoding="utf-8")

    def prepare(self, version, *args, assets=()):
        return subprocess.run(
            [sys.executable, "-B", str(ROOT / "scripts/prepare_release.py"), f"v{version}",
             "--repo-root", str(self.repo), "--notes-dir", str(self.notes), *args],
            env={**os.environ, "GITHUB_OUTPUT": str(self.outputs)},
            input=json.dumps({"assets": [{"name": name} for name in assets]}),
            capture_output=True, text=True,
        )

    def assert_notes(self, expected):
        self.assertEqual((self.notes / "release-notes.md").read_bytes(), expected)

    def test_preview_release_and_loader_override_bytes(self):
        common = "- Café  \n### Details\n".encode()
        override = self.repo / "changelogs" / self.version / "fabric.md"
        override.parent.mkdir(parents=True)
        override.write_bytes("- Fabric only ☃\r\n".encode())
        asset = f"carrybabyanimals-fabric-{self.version}.jar"
        result = self.prepare(self.version)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assert_notes(common)
        self.assertEqual(render(self.repo, self.version, "neoforge"), common)
        self.assertEqual(render(self.repo, self.version, "fabric"), "- Fabric only ☃\n".encode())
        result = self.prepare(self.version, "--retry-loader", "fabric", assets=[asset])
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assert_notes(render(self.repo, self.version, "fabric"))
        self.assertIn(f"asset={asset}\n", self.outputs.read_text())

    def test_current_and_historical_notes_and_retry(self):
        actual = render(ROOT, "0.3.3")
        self.assertIn(b"Minecraft 26.3", actual)
        self.assertTrue(actual.startswith(b"- "))
        self.fixture("0.3.1", "26.2")
        asset = "carrybabyanimals-neoforge-0.3.1+mc26.2.jar"
        result = self.prepare("0.3.1", "--retry-loader", "neoforge", assets=[asset])
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assert_notes(render(self.repo, "0.3.1"))
        self.assertEqual(self.outputs.read_text(), f"version=0.3.1\nminecraft=26.2\nasset={asset}\n")
        self.assertEqual(self.prepare("0.3.1").returncode, 1)

    def test_refuses_mismatch_empty_or_missing_notes_and_missing_jar(self):
        self.assertEqual(self.prepare("0.4.0+mc26.4").returncode, 1)
        self.assertEqual(self.prepare(self.version, "--retry-loader", "fabric").returncode, 1)
        changelog = self.repo / "CHANGELOG.md"
        for content in (f"## {self.version}\n\n## Unreleased\n", "## Unreleased\n"):
            changelog.write_text(content, encoding="utf-8")
            result = self.prepare(self.version)
            self.assertEqual(result.returncode, 1)
            self.assertIn("CHANGELOG.md", result.stderr)
        (self.repo / "gradle.properties").write_text(
            f"mod_version={self.version}\nminecraft_version=26.4\n", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "must match"):
            release_versions(self.repo, f"v{self.version}", historical=True)

    def test_old_asset_layouts_only_match_the_requested_loader(self):
        self.assertEqual(published_asset(["carrybabyanimals-0.3.0-neoforge.jar"], "neoforge",
                                        "0.3.0", "0.3.0+mc26.1.2"),
                         "carrybabyanimals-0.3.0-neoforge.jar")
        names = ["carrybabyanimals-0.2.0.jar", "carrybabyanimals-0.2.0-sources.jar"]
        self.assertEqual(published_asset(names, "fabric", "0.2.0", "0.2.0+mc26.1.2"), names[0])
        with self.assertRaisesRegex(ValueError, "No published neoforge runtime"):
            published_asset(names, "neoforge", "0.2.0", "0.2.0+mc26.1.2")

    def test_public_notes_style_still_rejects_development_log(self):
        changelog = self.repo / "CHANGELOG.md"
        command = [sys.executable, "-B", str(ROOT / "scripts/check-changelog-style.py"),
                   "--changelog", str(changelog), "--section", self.version]
        result = subprocess.run(command, capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        changelog.write_text(f"## [{self.version}]\n\n- Fixed CarryStateMixin TAIL inject.\n", encoding="utf-8")
        result = subprocess.run(command, capture_output=True, text=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("players/server admins", result.stdout + result.stderr)
        self.assertIn("mixin implementation detail", result.stdout + result.stderr)


if __name__ == "__main__":
    unittest.main(verbosity=2)
