# Agent Notes

## AIForge

Build and inspect JARs on AIForge. Never start a Minecraft server on AIForge, including development servers and test servers. Use the existing test server for runtime verification.

## Build and verify

From the repository root, use JDK 25 and make Git and Python 3 available on `PATH` (`python3` on Linux, `python` on Windows). Run the full build before committing so the changelog gate can see your staged, unstaged, and untracked changes.

| Task | Bash | Windows PowerShell |
| --- | --- | --- |
| Build and verify both loaders | `bash ./gradlew build` | `./gradlew.bat build` |
| Run the changelog gate by itself | `bash ./gradlew checkChangelog` | `./gradlew.bat checkChangelog` |
| Print public notes for approval | `bash ./gradlew showPublicReleaseNotes -PreleaseVersion=0.3.4+mc26.4.1` | `./gradlew.bat showPublicReleaseNotes -PreleaseVersion=0.3.4+mc26.4.1` |

Replace `0.3.4+mc26.4.1` with the release candidate version. The full build runs both loaders' tests, checks the packaged jars and loader-neutral source boundaries, and runs the changelog and publishing checks. Follow the [release guide](docs/release.md) and use the [manual test plan](docs/manual-test-plan.md) for gameplay and release-candidate verification.

## Changelog Policy

Choose public vs internal changelog entries deliberately.

- `CHANGELOG.md` is for public player and server-admin release notes. These notes may be published to GitHub Releases, Modrinth, CurseForge, and other marketplace pages.
- `INTERNAL_CHANGELOG.md` is for maintainer-only repo, build, workflow, release-process, and other internal notes. These notes must not be published to GitHub Releases, Modrinth, CurseForge, or marketplace pages.
- Releasable changes must update either `CHANGELOG.md` for public behavior/admin impact or `INTERNAL_CHANGELOG.md` for maintainer-only changes.
- Before a release push, tag, or manual publish, show Tyler the exact common and any loader-specific public Markdown bodies and wait for approval.

`checkChangelog` checks the working tree. A clean checkout verifies that both changelogs have an Unreleased section. Detecting a missing entry for your patch requires running the gate with the patch still in the working tree.

## Source layout

Fabric and NeoForge ship separate jars from the same repository. Keep shared gameplay, payload semantics, and client logic loader-neutral. Read the scoped agent notes for each source root you edit.

| Code | Main | Client |
| --- | --- | --- |
| Shared behavior and data | [src/common](src/common/AGENTS.md) | [src/commonClient](src/commonClient/AGENTS.md) |
| Fabric adapter | [src/fabric](src/fabric/AGENTS.md) | [src/fabricClient](src/fabricClient/AGENTS.md) |
| NeoForge adapter | [src/neoforge](src/neoforge/AGENTS.md) | [src/neoforgeClient](src/neoforgeClient/AGENTS.md) |

Both loader builds use `src/test/java`. Put loader-specific tests in the corresponding `fabric` or `neoforge` package. The [multiloader migration packet](docs/multiloader/README.md) records the original migration and its handoff.
