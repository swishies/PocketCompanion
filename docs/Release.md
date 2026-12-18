# Releasing Pocket Companion

The installable file is `PocketCompanion-<version>.zip`. It contains the `PocketCompanion/` folder, its TOC, four Lua modules and the bundled artwork. GitHub's automatic source archives also include development files. Choose the named ZIP under **Assets** for manual installation.

## Check a build offline

From the repository root, run the [Lua 5.1 checks](../README.md#development) before packaging. The Python tools use the standard library.

```sh
python3 tools/package.py
python3 tools/package.py --check --tag v0.2.0
python3 tools/upload.py --notes v0.2.0
```

The first command reads the TOC version and writes `dist/PocketCompanion-0.2.0.zip` for version 0.2.0. It needs no credentials. The second checks the matching tag and validates the archive in memory. The third previews the matching [changelog](../CHANGELOG.md) entry. None of these commands contacts GitHub or CurseForge.

## Connect CurseForge once

The [Pocket Companion project](https://authors.curseforge.com/#/projects/1885235/files) targets **World of Warcraft Forever 1.60.1**. Its CurseForge ID is `1885235`. Use **Settings → Secrets and variables → Actions** in `swishies/PocketCompanion`.

| Repository setting | Kind | Value |
| --- | --- | --- |
| `CURSEFORGE_API_TOKEN` | Secret | A dedicated upload token from the CurseForge author account with access to Pocket Companion |
| `CURSEFORGE_PROJECT_ID` | Variable | The positive numeric ID from Pocket Companion's project overview. Setting it enables the CurseForge job. |
| `CURSEFORGE_GAME_VERSION_ID` | Optional variable | The numeric `id` of the exact WoW `1.60.1` entry if the API returns multiple matches |

Set the secret first and the project ID last. Leave the variable empty for GitHub-only releases. With a project ID configured, the build verifies that it matches the packaged TOC. A missing token then stops submission before any CurseForge request.

The [CurseForge Upload API](https://support.curseforge.com/support/solutions/articles/9000197321) lists versions at `GET https://wow.curseforge.com/api/game/versions` using the `X-Api-Token` header. The uploader selects a single matching `name` of `1.60.1` and checks any configured ID against the response. The TOC interface `16001` and the API's `gameVersionTypeID` serve different purposes. Leave the optional variable empty unless you have verified the version ID. For a new game patch, review compatibility and update both the TOC and the constants in [package.py](../tools/package.py).

## Publish a version

1. Update `## Version` in [PocketCompanion.toc](../PocketCompanion/PocketCompanion.toc) and add one matching heading such as `## 0.2.0` to the changelog. Run the offline checks and commit the reviewed changes.
2. Once configuration is ready, push a **new** matching tag such as `v0.2.0`. Reserve release tags for trusted maintainers. Branch pushes and edits to existing tags do not publish.
3. The [release workflow](../.github/workflows/release.yml) runs the core, trail, game, reload and upgrade tests. It verifies the tag, packages the addon and attaches the ZIP and changelog entry to a GitHub release.
4. With a project ID set, a separate job downloads the exact release asset, verifies it against a fresh build, resolves the Forever version and submits the file. Check the returned file ID under **Files** in the author dashboard. Approval can take time.

Tags like `v0.2.1-alpha.1` and `v0.2.1-beta.1` create GitHub prereleases and use the corresponding CurseForge channel. A plain tag like `v0.2.1` publishes to the release channel.

If an upload times out, check the project's files for an existing submission before retrying. When the file is absent and the original ZIP is correct, use **Re-run failed jobs** to retry only the CurseForge job. For changed code, an incorrect project ID in the ZIP, or a previous GitHub-only release, prepare a new version and tag.
