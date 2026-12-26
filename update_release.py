#!/usr/bin/env python3
"""
Configure and validate the Goonfernus GitHub Pages + Deadlock Mod Manager static source.

Usage:
  python update_release.py --user YOUR_GITHUB_USER --repo goonfernus --tag v1.0.0
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DEFAULT_VPK = ROOT.parent / "goonfernus2" / "goonfernus2.vpk"
MAX_IMAGE_BYTES = 2 * 1024 * 1024  # 2 MiB DMM limit
MAX_ICON_BYTES = 128 * 1024        # 128 KiB DMM limit
IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".webp", ".gif"}


def sha256_and_size(path: Path) -> tuple[int, str]:
    h = hashlib.sha256()
    size = 0
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            size += len(chunk)
            h.update(chunk)
    return size, h.hexdigest()


def collect_media() -> list[str]:
    media_dir = ROOT / "media"
    if not media_dir.exists():
        return []
    files = sorted(
        p for p in media_dir.iterdir()
        if p.is_file() and p.suffix.lower() in IMAGE_EXTS and p.stem.lower() != "icon"
    )
    # Put cover.* first if present, then numbered shots, then others
    def sort_key(p: Path) -> tuple[int, str]:
        name = p.stem.lower()
        if name.startswith("cover"):
            return (0, name)
        if name.startswith("shot"):
            return (1, name)
        return (2, name)

    files.sort(key=sort_key)
    valid: list[str] = []
    for p in files:
        sz = p.stat().st_size
        if sz > MAX_IMAGE_BYTES:
            print(f"[WARN] {p.name} is {sz / 1024 / 1024:.2f} MiB (> 2 MiB DMM limit) — compress it!")
        valid.append(f"../media/{p.name}")
    return valid


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--user", required=True, help="GitHub username (e.g. myname)")
    parser.add_argument("--repo", required=True, help="GitHub repo name (e.g. goonfernus)")
    parser.add_argument("--tag", default="v1.0.0", help="GitHub Release tag (default: v1.0.0)")
    parser.add_argument("--version", default=None, help="Display version (default: tag without 'v')")
    parser.add_argument("--changelog", default=None, help="Release changelog text")
    parser.add_argument("--vpk", type=Path, default=DEFAULT_VPK, help="Path to goonfernus.vpk")
    args = parser.parse_args()

    user = args.user.strip()
    repo = args.repo.strip()
    tag = args.tag.strip()
    version = args.version or tag.lstrip("v")
    now_iso = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    today_slug = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d")

    pages_origin = f"https://{user}.github.io"
    pages_base = f"{pages_origin}/{repo}/"
    vpk_name = args.vpk.name.lower()
    vpk_url = f"https://github.com/{user}/{repo}/releases/download/{tag}/{vpk_name}"

    if not args.vpk.exists():
        raise SystemExit(f"VPK not found: {args.vpk}")

    size, digest = sha256_and_size(args.vpk)
    print(f"VPK: {args.vpk.name} | {size:,} bytes | sha256={digest}")

    # Check icon size
    icon_path = ROOT / "media" / "icon.png"
    if icon_path.exists() and icon_path.stat().st_size > MAX_ICON_BYTES:
        print(f"[WARN] media/icon.png is {icon_path.stat().st_size / 1024:.1f} KiB (> 128 KiB DMM limit)!")

    # 1. Update dmm-source.json
    src_path = ROOT / "dmm-source.json"
    src = json.loads(src_path.read_text(encoding="utf-8"))
    src["homepageUrl"] = pages_base
    src["networkOrigins"] = {
        "api": [pages_origin],
        "downloads": [
            pages_origin,
            "https://github.com",
            "https://objects.githubusercontent.com",
            "https://release-assets.githubusercontent.com",
        ],
        "media": [pages_origin],
    }
    src_path.write_text(json.dumps(src, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    # 2. Update catalog.json
    cat_path = ROOT / "catalog.json"
    cat = json.loads(cat_path.read_text(encoding="utf-8"))
    cat["snapshotId"] = f"goonfernus-{today_slug}-{version}"
    cat_path.write_text(json.dumps(cat, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    # 3. Update mods/goonfernus.json
    mod_path = ROOT / "mods" / "goonfernus.json"
    mod = json.loads(mod_path.read_text(encoding="utf-8"))
    mod["homepageUrl"] = pages_base
    mod["updatedAt"] = now_iso
    images = collect_media()
    if images:
        mod["images"] = images

    release_obj = {
        "id": f"release-{version}",
        "contentRevision": f"rev-{digest[:12]}",
        "version": version,
        "publishedAt": now_iso,
        "changelog": args.changelog or mod["release"].get("changelog", f"Release {version}"),
        "artifacts": [
            {
                "id": "goonfernus-vpk",
                "filename": vpk_name,
                "format": "vpk",
                "download": {"url": vpk_url},
                "size": size,
                "hashes": {"sha256": digest},
            }
        ],
        "installation": {"mode": "manual"},
    }
    mod["release"] = release_obj
    mod_path.write_text(json.dumps(mod, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    # 4. Update mods/goonfernus-history.json
    hist_path = ROOT / "mods" / "goonfernus-history.json"
    hist = json.loads(hist_path.read_text(encoding="utf-8"))
    items = [r for r in hist.get("items", []) if r.get("id") != release_obj["id"]]
    items.insert(0, release_obj)
    hist["items"] = items
    hist["nextCursor"] = None
    hist_path.write_text(json.dumps(hist, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    print("\nUpdated all files successfully!")
    print(f"Pages URL:      {pages_base}")
    print(f"Descriptor URL: {pages_base}dmm-source.json")
    print(f"Release VPK:    {vpk_url}")
    print(f"Images ({len(images)}):    {images[:4]} (DMM displays first 4)")


if __name__ == "__main__":
    main()
