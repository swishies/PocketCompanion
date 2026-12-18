"""Read release notes offline or publish an exact, verified tag build to CurseForge."""

import argparse
import http.client
import json
import os
import re
import uuid

from package import GAME_VERSION, ROOT, VERSION, build, positive_id


def notes(tag):
    if not tag.startswith("v") or not VERSION.fullmatch(tag[1:]):
        raise ValueError("Invalid version tag")
    text = (ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
    parts = re.split(r"^##[ \t]+(.+?)\s*$", text, flags=re.MULTILINE)
    matches = [body.strip() for name, body in zip(parts[1::2], parts[2::2]) if name == tag[1:]]
    if len(matches) != 1 or not matches[0]:
        raise ValueError(f"Expected one nonempty CHANGELOG.md section headed ## {tag[1:]}")
    return matches[0]


def version_id(versions, configured=""):
    """Use the WoW version ID, never the client interface or version type ID."""
    if not isinstance(versions, list):
        raise ValueError("Unexpected response from CurseForge game versions")
    matches = {
        row["id"] for row in versions
        if isinstance(row, dict) and row.get("name") == GAME_VERSION
        and type(row.get("id")) is int and row["id"] > 0
    }
    if configured:
        matches &= {positive_id(configured, "CURSEFORGE_GAME_VERSION_ID")}
    if len(matches) != 1:
        raise ValueError(f"Could not identify a unique, matching WoW {GAME_VERSION} ID. "
                         "Check CURSEFORGE_GAME_VERSION_ID against /api/game/versions.")
    return matches.pop()


def multipart(metadata, filename, data):
    boundary = uuid.uuid4().hex
    marker = ("--" + boundary).encode("ascii")
    body = b"\r\n".join([
        marker,
        b'Content-Disposition: form-data; name="metadata"',
        b"Content-Type: application/json",
        b"",
        json.dumps(metadata, ensure_ascii=False).encode("utf-8"),
        marker,
        f'Content-Disposition: form-data; name="file"; filename="{filename}"'.encode("ascii"),
        b"Content-Type: application/zip",
        b"",
        data,
        marker + b"--",
        b"",
    ])
    return body, "multipart/form-data; boundary=" + boundary


def request(token, path, body=None, content_type=None):
    # A fixed HTTPS origin with no redirects or automatic POST retries.
    connection = http.client.HTTPSConnection("wow.curseforge.com", timeout=60)
    headers = {"X-Api-Token": token, "Accept": "application/json"}
    if content_type:
        headers["Content-Type"] = content_type
    method = "GET" if body is None else "POST"
    try:
        connection.request(method, path, body=body, headers=headers)
        response = connection.getresponse()
        if not 200 <= response.status < 300:
            raise SystemExit(f"CurseForge {method} failed with HTTP {response.status}")
        return json.loads(response.read())
    except (OSError, http.client.HTTPException, ValueError) as error:
        # Never print request headers, token values or a server response body.
        raise SystemExit(f"CurseForge {method} failed ({type(error).__name__})") from None
    finally:
        connection.close()


def publish():
    tag = os.getenv("GITHUB_REF_NAME", "")
    if (os.getenv("GITHUB_REPOSITORY") != "swishies/PocketCompanion"
            or os.getenv("GITHUB_EVENT_NAME") != "push"
            or os.getenv("GITHUB_REF") != "refs/tags/" + tag):
        raise ValueError("Publishing requires a pushed version tag in swishies/PocketCompanion")
    project = os.getenv("CURSEFORGE_PROJECT_ID", "")
    positive_id(project, "CURSEFORGE_PROJECT_ID")
    token = os.getenv("CURSEFORGE_API_TOKEN", "")
    if not token:
        raise ValueError("Missing CURSEFORGE_API_TOKEN. No upload attempted.")

    path, expected = build(tag, project)
    if path.read_bytes() != expected:
        raise ValueError("Release ZIP differs from this tagged build")
    changes = notes(tag)
    versions = request(token, "/api/game/versions")
    game_id = version_id(versions, os.getenv("CURSEFORGE_GAME_VERSION_ID", ""))
    print(f"Verified WoW {GAME_VERSION} game version ID {game_id}")
    metadata = {
        "displayName": f"Pocket Companion {tag[1:]}",
        "changelog": changes,
        "changelogType": "markdown",
        "releaseType": VERSION.fullmatch(tag[1:]).group(1) or "release",
        "gameVersions": [game_id],
    }
    body, content_type = multipart(metadata, path.name, expected)
    result = request(token, f"/api/projects/{project}/upload-file", body, content_type)
    if not isinstance(result, dict) or type(result.get("id")) is not int or result["id"] <= 0:
        raise ValueError("No CurseForge file ID returned. Inspect the project's Files before retrying.")
    print(f"CurseForge accepted file {result['id']} for project {project}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--notes", metavar="TAG", help="Print one changelog section without uploading")
    mode.add_argument("--publish", action="store_true", help="Submit the ZIP from GitHub Actions")
    args = parser.parse_args()
    try:
        if args.publish:
            publish()
        else:
            print(notes(args.notes))
    except (OSError, ValueError) as error:
        raise SystemExit(str(error)) from None
