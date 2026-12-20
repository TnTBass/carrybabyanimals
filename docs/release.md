# Carry Baby Animals release guide

## Local Linux build

Use JDK 25 and put its `bin` directory on `PATH`. Install Git and Python 3, then run `bash ./gradlew build` from the repository root. The Linux build uses `python3` and the Windows wrapper uses `python` for verification. Marketplace upload jobs use PowerShell.

Run the full build before committing so the changelog gate sees the patch. `checkChangelog` checks staged, unstaged, and untracked paths against the current working tree. Changes to sources, build configuration, workflows, scripts, and loader-specific notes require a simultaneous change to either changelog. A clean checkout checks that both files contain an Unreleased heading. The gate does not compare branches or detect entries missing from an already committed patch.

## Version and release preparation

Set `mod_version` in `gradle.properties` to `X.Y.Z+mc<Minecraft version>` using the exact `minecraft_version`. The tag is `v` followed by the full mod version. For example, `mod_version=0.4.0+mc26.3` uses `v0.4.0+mc26.3`. The published `v0.3.3` retains its historical tag and notes. The local `0.3.3+mc26.3` value migrates the version format only.

Move the player and server-admin notes for the candidate from Unreleased to a non-empty `## X.Y.Z+mc<Minecraft version>` section in `CHANGELOG.md`. Bracketed headings and date suffixes separated by a spaced dash also work, for example `## [0.4.0+mc26.3] — 2026-12-20`. Keep an Unreleased heading in both changelogs. Record maintainer-only changes in `INTERNAL_CHANGELOG.md`.

GitHub uses the common public section body. For marketplace notes, an optional non-empty `changelogs/<version>/fabric.md` or `changelogs/<version>/neoforge.md` replaces that loader's common body on both marketplaces. A common versioned section is required even when both loaders have overrides. Preview, release, and retry apply the public-note style rules to loader overrides.

## Verify the packaged jars

- Run `bash ./gradlew build`. It runs both loaders' automated tests, verifies the runtime jar filenames, embedded version and required contents, checks the loader-neutral source boundaries, and runs the release and changelog tests.
- Install the candidate runtime jars from `fabric/build/libs/carrybabyanimals-fabric-<version>.jar` and `neoforge/build/libs/carrybabyanimals-neoforge-<version>.jar`. For each loader, exercise the [manual test plan](manual-test-plan.md), including singleplayer, dedicated multiplayer with modded clients, and a compatible client without Carry Baby Animals. Verify pickup, safe set-down, petting, Nursery Mode, Parent Reunion, permissions, rendering and tracking, plus the vanilla passenger fallback and cleanup.
- In each packaged loader, confirm that Fabric Loader or NeoForge reports the full `+mc` version at runtime. Check ModStatus in ModMenu on Fabric and in the Mods screen on NeoForge. Verify that the public base version and separate build identifier give the expected matched and different-build statuses on a same-loader server.
- Record the candidate commit, jar filenames, environment, checks that actually ran, outcomes, and pending checks in the release handoff and internal changelog. Include loader and dependency versions, client mix, world seed, and permission setup for manual runs.

## Approve and publish the verified commit

- Run `bash ./gradlew -q showPublicReleaseNotes -PreleaseVersion=0.4.0+mc26.3` with the candidate version. Add `-PreleaseLoader=fabric` or `-PreleaseLoader=neoforge` to preview each marketplace body. The preview emits the same UTF-8 Markdown body used for publication.
- Give Tyler the exact common body and any loader-specific bodies. Wait for Tyler's approval before a release push, tag, or manual publication. A change to candidate notes or artifacts requires verification of the revised candidate and renewed approval.
- Publish the verified commit and push its matching release tag when approved. The tag-triggered Release workflow validates the full tag against `gradle.properties` before the build, creates the GitHub release with both runtime and both sources jars, and uploads the GitHub runtime jars to the marketplaces in separate loader/destination jobs.
- Verify both loaders independently on GitHub Releases, Modrinth, and CurseForge. On GitHub, check the tag, public notes and the four assets. On each marketplace, check the runtime filename, matching file contents, exact tested Minecraft version, loader, notes, and required dependencies. Check Modrinth's server-required and client-optional project settings. Record CurseForge file IDs and verify its project-side settings. When the CurseForge project description changes, copy the approved [marketplace description](marketplace-description.md) into the project page manually.

## Recover an individual marketplace upload

Use **Retry Marketplace Upload** on a branch containing the current workflow, with the exact published GitHub tag, one loader, and one destination. This is the replacement for **Retry CurseForge Upload** at the same workflow file path. The previous version and `both` inputs have been replaced by an exact tag and a single loader. Verify which listing failed before dispatching another upload. Manual Modrinth recovery leaves project description and environment settings alone. The separate **Sync Marketplace Metadata** workflow still handles listing updates.

The workflow reads version metadata and notes from the tagged source, downloads only the selected GitHub runtime jar, and uploads that file without rebuilding or replacing GitHub assets. Legacy tags such as `v0.3.3` use the tagged Minecraft target. Recovery also recognizes older loader-suffixed files and the original single Fabric jar naming from GitHub. Recovery requires the original runtime asset to exist on GitHub. If the GitHub release itself is incomplete, use the verified original artifacts and the approval process above to repair it before retrying a marketplace.
