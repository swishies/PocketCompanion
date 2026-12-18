"""Build and verify the installable Pocket Companion ZIP, entirely offline."""

import argparse
import hashlib
import io
import os
from pathlib import Path
import re
import struct
from zipfile import ZIP_DEFLATED, ZipFile, ZipInfo


ROOT = Path(__file__).resolve().parents[1]
ADDON = ROOT / "PocketCompanion"
TOC = "PocketCompanion.toc"
INTERFACE = "16001"
GAME_VERSION = "1.60.1"
MODULES = ["Core.lua", "Trail.lua", "Scenery.lua", "Companion.lua"]
NUMBER = r"(?:0|[1-9][0-9]*)"
VERSION = re.compile(rf"{NUMBER}\.{NUMBER}\.{NUMBER}(?:-(alpha|beta)\.{NUMBER})?")


def artwork():
    sizes = {name: (512, 256) for name in ("Vale", "Aurora", "Sunset")}
    sizes.update({name: (32, 32) for name in ("Berry", "Heart")})
    sizes.update({name: (64, 64) for name in ("Icon", "Star", "Crystal", "Wing0", "Wing1")})
    for stage in range(1, 4):
        sizes[f"Trail{stage}"] = (128, 32)
        sizes[f"Ribbon{stage}"] = (128, 128)
        for prefix, count in (("Fox", 4), ("Scarf", 2)):
            for pose in range(count):
                sizes[f"{prefix}{stage}{pose}"] = (128, 128)
    sizes.update({f"Run{i}": (128, 128) for i in range(5)})
    return {f"Art/{name}.tga": size for name, size in sizes.items()}


def check_art(name, data, size):
    width, height = size
    header = struct.pack("<BBBHHBHHHHBB", 0, 0, 2, 0, 0, 0, 0, 0, width, height, 32, 8)
    if not data.startswith(header) or len(data) != 18 + 4 * width * height:
        raise ValueError(f"Expected a {width}x{height} uncompressed BGRA texture in {name}")
    pixels = data[18:]
    if not any(pixels[3::4]):
        raise ValueError(f"Fully transparent texture in {name}")
    if size == (512, 256):
        if min(pixels[3::4]) != 255 or len(set(struct.iter_unpack("<I", pixels))) < 80:
            raise ValueError(f"Missing or transparent scenery in {name}")


def positive_id(value, setting):
    if not re.fullmatch(r"[1-9][0-9]*", value):
        raise ValueError(f"{setting} must be a positive decimal ID")
    return int(value)


def manifest(text, tag, project_id):
    fields = {}
    modules = []
    for line in text.splitlines():
        if line.startswith("## "):
            name, _, value = line[3:].partition(":")
            if name in fields:
                raise ValueError(f"Duplicate TOC field {name}")
            fields[name] = value.strip()
        elif line.strip() and not line.startswith("#"):
            modules.append(line.strip())
    if fields.get("Interface") != INTERFACE or modules != MODULES:
        raise ValueError(f"Expected Forever interface {INTERFACE} and module order {MODULES}")
    if fields.get("SavedVariablesPerCharacter") != "PocketCompanionDB":
        raise ValueError("Missing per-character PocketCompanionDB")
    version = fields.get("Version", "")
    if not VERSION.fullmatch(version):
        raise ValueError("Set the TOC version to x.y.z, x.y.z-alpha.N or x.y.z-beta.N")
    if tag is not None and tag != f"v{version}":
        raise ValueError(f"Release tag must match the TOC exactly: v{version}")

    existing = fields.get("X-Curse-Project-ID")
    if existing is not None:
        positive_id(existing, "X-Curse-Project-ID")
    if project_id:
        positive_id(project_id, "CURSEFORGE_PROJECT_ID")
        if existing and existing != project_id:
            raise ValueError("TOC and configured CurseForge projects disagree")
        if not existing:
            text = f"## X-Curse-Project-ID: {project_id}\n" + text
    return version, text.encode("utf-8")


def build(tag=None, project_id=""):
    """Return the verified release path and bytes without changing the source tree."""
    art = artwork()
    expected = {TOC, *MODULES, *art}
    if ADDON.is_symlink() or any(path.is_symlink() for path in ADDON.rglob("*")):
        raise ValueError("Symlinks are not allowed inside the addon")
    files = {p.relative_to(ADDON).as_posix() for p in ADDON.rglob("*") if p.is_file()}
    if files != expected:
        raise ValueError(f"Missing or unexpected addon files: {sorted(files ^ expected)}")
    version, toc = manifest((ADDON / TOC).read_text(encoding="utf-8-sig"), tag, project_id)
    contents = {TOC: toc}
    for name in MODULES:
        text = (ADDON / name).read_text(encoding="utf-8")
        if not text.strip() or any(word in text for word in (
            "https://", "C:\\Users", "SetBinding(", "SendChatMessage(", "RunMacroText(",
            "loadstring(", "CreateMacro(",
        )):
            raise ValueError(f"Empty module or unexpected code in {name}")
        contents[name] = text.encode("utf-8")
    for name, size in art.items():
        contents[name] = (ADDON / name).read_bytes()
        check_art(name, contents[name], size)

    # ZipInfo uses a fixed timestamp. Never embed local paths, timestamps or user IDs.
    entries = {f"PocketCompanion/{name}": contents[name] for name in sorted(contents)}
    stream = io.BytesIO()
    with ZipFile(stream, "w") as archive:
        for name, data in entries.items():
            info = ZipInfo(name)
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            archive.writestr(info, data, compress_type=ZIP_DEFLATED, compresslevel=9)
    with ZipFile(stream) as archive:
        if archive.namelist() != list(entries) or any(
            archive.read(name) != data for name, data in entries.items()
        ):
            raise ValueError("ZIP contents differ from the verified addon")
    return ROOT / "dist" / f"PocketCompanion-{version}.zip", stream.getvalue()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tag", help="Require a release tag matching the TOC, e.g. v0.2.0")
    parser.add_argument("--check", action="store_true", help="Validate the ZIP in memory only")
    args = parser.parse_args()
    path, data = build(args.tag, os.environ.get("CURSEFORGE_PROJECT_ID", ""))
    if not args.check:
        path.parent.mkdir(exist_ok=True)
        path.write_bytes(data)
    print(f"{path.name}  {len(data)} bytes  SHA256 {hashlib.sha256(data).hexdigest()}")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError) as error:
        raise SystemExit(str(error)) from None
