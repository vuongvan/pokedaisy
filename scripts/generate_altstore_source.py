#!/usr/bin/env python3
"""Generate the AltStore Classic / SideStore source (source.json) for a release's PokeDaisy.ipa.

    python3 scripts/generate_altstore_source.py <PokeDaisy.ipa> <tag> [--previous <url or file>] > source.json

One source for every release, beta or not: its sourceURL is always https://pokedaisy.com/downloads/latest/source.json
(AltStore and SideStore tell sources apart by that address, so a per-release one made every release a new source).
It holds two apps: PokeDaisy (com.pokedaisy.app, the releases) and PokeDaisy Beta (com.pokedaisy.app.beta, the betas,
built under that id by ios_release.sh). A build replaces its own app and keeps the other from --previous, the live
source. The source is staged beside PokeDaisy.ipa; publish.sh (release-files.mjs) puts it in R2 under its tag and at
altstore/source.json, where /downloads/latest/source.json redirects.
"""

import argparse
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import plistlib
import subprocess
import sys
import urllib.error
import urllib.request
from zipfile import ZipFile

DEFAULT_SITE_ORIGIN = "https://pokedaisy.com"


def resolve_commit(explicit: str | None = None) -> str:
    if explicit:
        return explicit.strip()
    for var in ("CI_COMMIT_SHA", "GITHUB_SHA"):
        val = os.environ.get(var, "").strip()
        if val:
            return val
    try:
        return subprocess.check_output(
            ["git", "rev-parse", "HEAD"], text=True, stderr=subprocess.DEVNULL
        ).strip()
    except (OSError, subprocess.CalledProcessError):
        return ""


def build_source(
    ipa: Path,
    tag: str,
    *,
    site_origin: str = DEFAULT_SITE_ORIGIN,
    source_url: str | None = None,
    commit: str | None = None,
    now: datetime | None = None,
    previous: dict | None = None,
) -> dict:
    origin = site_origin.rstrip("/")
    resolved_commit = resolve_commit(commit)
    resolved_source_url = source_url or f"{origin}/downloads/latest/source.json"
    icon_url = f"{origin}/app-icon.png"

    with ZipFile(ipa) as archive:
        info = plistlib.loads(archive.read("Payload/PokeDaisy.app/Info.plist"))
        archive.getinfo(f'Payload/PokeDaisy.app/{info["CFBundleExecutable"]}')
        privacy = {
            key: value for key, value in info.items() if key.endswith("UsageDescription")
        }

    checksum = hashlib.sha256()
    with ipa.open("rb") as contents:
        for chunk in iter(lambda: contents.read(1024 * 1024), b""):
            checksum.update(chunk)

    timestamp = (now or datetime.now(timezone.utc)).strftime("%Y-%m-%dT%H:%M:%SZ")
    version_desc = (
        f"Release {tag} (commit {resolved_commit[:12]})."
        if resolved_commit
        else f"Release {tag}."
    )
    download_url = f"{origin}/dl/{tag}/{ipa.name}"
    size = ipa.stat().st_size
    version_entry = {
        "version": info["CFBundleShortVersionString"],
        "buildVersion": info["CFBundleVersion"],
        "minOSVersion": info["MinimumOSVersion"],
        "date": timestamp,
        "localizedDescription": version_desc,
        "downloadURL": download_url,
        "size": size,
        "sha256": checksum.hexdigest(),
    }

    source = {
        "name": "PokeDaisy Builds",
        "identifier": "com.pokedaisy.altstore",
        "subtitle": "PokeDaisy for iPhone and iPad.",
        "description": "Official PokeDaisy builds for iPhone and iPad.",
        "sourceURL": resolved_source_url,
        "iconURL": icon_url,
        "tintColor": "#3d6fe0",
        "apps": [{
            "name": info["CFBundleDisplayName"],
            "bundleIdentifier": info["CFBundleIdentifier"],
            "developerName": "PokeDaisy contributors",
            "subtitle": "Game Boy, GBA and DS emulator with a live companion.",
            "localizedDescription": (
                "PokeDaisy's beta builds: the next version before everyone gets it. Its own app, beside PokeDaisy."
                if info["CFBundleIdentifier"].endswith(".beta")
                else "PokeDaisy for iPhone and iPad, from the latest release."
            ),
            "iconURL": icon_url,
            "tintColor": "#3d6fe0",
            "category": "games",
            "screenshotURLs": [],
            # Top-level v1 fields alongside versions[] for SideStore and older AltStore parsers.
            "version": version_entry["version"],
            "versionDate": timestamp,
            "versionDescription": version_desc,
            "downloadURL": download_url,
            "size": size,
            "appPermissions": {"entitlements": [], "privacy": privacy},
            "versions": [version_entry],
        }],
        # Required top-level key in AltStore Classic and SideStore's Source decoder.
        "news": [],
    }
    # The other app (the releases' or the betas') as the live source has it; the releases' first.
    own = info["CFBundleIdentifier"]
    others = [app for app in (previous or {}).get("apps", []) if app.get("bundleIdentifier") != own]
    source["apps"] = sorted(others + source["apps"], key=lambda app: app["bundleIdentifier"].endswith(".beta"))
    return source


def load_previous(where: str) -> dict | None:
    """The live source (a URL) or a file; None only when there is none yet (404)."""
    if not where.startswith("https://"):
        return json.loads(Path(where).read_text())
    try:
        # Cloudflare turns away Python's own User-Agent (403).
        request = urllib.request.Request(where, headers={"User-Agent": "PokeDaisy-release"})
        with urllib.request.urlopen(request, timeout=30) as response:
            return json.load(response)
    except urllib.error.HTTPError as error:
        if error.code == 404:
            return None
        raise


def main(argv: list[str] | None = None):
    parser = argparse.ArgumentParser(description="Generate AltStore source.json for PokeDaisy.ipa")
    parser.add_argument("ipa", type=Path, help="Path to PokeDaisy.ipa")
    parser.add_argument("tag", help="Release tag (e.g. v1.7.0 or v1.7.0-beta.2)")
    parser.add_argument(
        "--site-origin",
        default=os.environ.get("POKEDAISY_SITE_ORIGIN", DEFAULT_SITE_ORIGIN),
        help=f"Website origin (default: {DEFAULT_SITE_ORIGIN})",
    )
    parser.add_argument("--source-url", default=None, help="Override sourceURL in output JSON")
    parser.add_argument("--commit", default=None, help="Override commit SHA in version description")
    parser.add_argument("--previous", default=None, help="The live source (URL or file): keeps its other app")
    args = parser.parse_args(argv)

    source = build_source(
        args.ipa,
        args.tag,
        site_origin=args.site_origin,
        source_url=args.source_url,
        commit=args.commit,
        previous=load_previous(args.previous) if args.previous else None,
    )
    json.dump(source, sys.stdout, indent=2)
    print()


if __name__ == "__main__":
    main()
