#!/usr/bin/env python3
"""
meshtastic_latest_wismeshtag.py
Fetch the latest *alpha* (pre-release) Meshtastic firmware release (by default),
download the nRF52840 ZIP, and extract only:
  firmware-rak_wismeshtag-<version>.uf2
"""
import argparse
import io
import os
import re
import sys
import zipfile
from typing import Optional, Iterable

try:
    import requests
except ImportError:
    print("This script requires the 'requests' package. Install with: pip install requests", file=sys.stderr)
    sys.exit(2)

API_RELEASES = "https://api.github.com/repos/meshtastic/firmware/releases"
NRF_ARCH_PREFIX = "firmware-nrf52840-"
NRF_ARCH_SUFFIX = ".zip"
BOARD_PREFIX = "firmware-rak_wismeshtag-"
BOARD_SUFFIX = ".uf2"


def _http_get(url: str, token: Optional[str], accept: Optional[str] = None, timeout: int = 60):
    headers = {}
    if accept:
        headers["Accept"] = accept
    if token:
        headers["Authorization"] = f"Bearer {token}"
    r = requests.get(url, headers=headers, timeout=timeout)
    r.raise_for_status()
    return r


def list_releases(token: Optional[str], per_page: int = 20) -> Iterable[dict]:
    url = f"{API_RELEASES}?per_page={per_page}"
    r = _http_get(url, token, accept="application/vnd.github+json", timeout=30)
    return r.json()


def pick_release_by_channel(releases: Iterable[dict], channel: str, tag_override: Optional[str]) -> dict:
    if tag_override:
        for rel in releases:
            if rel.get("tag_name") == tag_override:
                return rel
        raise RuntimeError(f"Tag '{tag_override}' not found in the first {len(list(releases))} releases.")
    if channel == "alpha":
        for rel in releases:
            if rel.get("prerelease", False):
                return rel
        raise RuntimeError("No alpha (pre-release) releases found.")
    elif channel == "stable":
        for rel in releases:
            if not rel.get("prerelease", False):
                return rel
        raise RuntimeError("No stable releases found.")
    else:
        raise ValueError("channel must be 'alpha' or 'stable'")


def pick_nrf_zip_asset(release: dict) -> dict:
    for asset in release.get("assets", []):
        name = asset.get("name", "")
        if name.startswith(NRF_ARCH_PREFIX) and name.endswith(NRF_ARCH_SUFFIX):
            return asset
    raise RuntimeError("Could not find nRF52840 ZIP in selected release assets.")


def derive_version_from_zip_name(zip_name: str) -> str:
    # Example: firmware-nrf52840-2.7.12.45f15b8.zip -> 2.7.12.45f15b8
    m = re.match(rf"^{re.escape(NRF_ARCH_PREFIX)}(.+){re.escape(NRF_ARCH_SUFFIX)}$", zip_name)
    if not m:
        raise RuntimeError(f"Could not parse version from ZIP name: {zip_name}")
    return m.group(1)


def download_bytes(url: str, token: Optional[str]) -> bytes:
    r = _http_get(url, token, timeout=180)
    return r.content


def extract_wismeshtag_uf2_from_zip(zip_bytes: bytes, expected_version: str) -> bytes:
    target_name = f"{BOARD_PREFIX}{expected_version}{BOARD_SUFFIX}"
    with zipfile.ZipFile(io.BytesIO(zip_bytes)) as zf:
        names = zf.namelist()
        if target_name in names:
            with zf.open(target_name) as f:
                return f.read()
        # No exact match -> show a concise diagnostic including near-misses
        near = [n for n in names if "wismeshtag" in n or "wismesh" in n or "wis" in n]
        raise RuntimeError(
            f"Could not find {BOARD_PREFIX}*{BOARD_SUFFIX} in ZIP.\n"
            f"Expected exact: {target_name}\n"
            f"Near matches: {near or 'None'}\n"
            f"All names: {names}"
        )


def main():
    p = argparse.ArgumentParser(description="Download Meshtastic nRF52840 ZIP from latest alpha/stable and extract firmware-rak_wismeshtag-<version>.uf2")
    p.add_argument("--channel", choices=["alpha", "stable"], default="alpha", help="Release channel to use (default: alpha)")
    p.add_argument("--tag", help="Override tag name (e.g., v2.7.12.45f15b8). If set, --channel is ignored.")
    p.add_argument("--token", help="GitHub token (optional; avoids low rate limits)", default=os.getenv("GITHUB_TOKEN"))
    p.add_argument("--out", help="Output path for UF2 (default: ./firmware-rak_wismeshtag-<version>.uf2)", default=None)
    p.add_argument("--dry-run", action="store_true", help="Print what would be done, but don't write files")
    p.add_argument("--per-page", type=int, default=20, help="How many releases to fetch from GitHub (default: 20)")
    args = p.parse_args()

    releases = list(list_releases(args.token, per_page=args.per_page))
    if not releases:
        print("[error] No releases returned by GitHub.", file=sys.stderr)
        return 1

    rel = pick_release_by_channel(releases, args.channel, args.tag)
    tag_name = rel.get("tag_name", "<unknown>")
    prerelease = rel.get("prerelease", False)
    asset = pick_nrf_zip_asset(rel)
    zip_name = asset.get("name", "")
    zip_url = asset.get("browser_download_url")

    version = derive_version_from_zip_name(zip_name)
    out_path = args.out or f"{BOARD_PREFIX}{version}{BOARD_SUFFIX}"

    print(f"[info] Selected release tag: {tag_name} (alpha={prerelease})")
    print(f"[info] nRF52840 ZIP asset:  {zip_name}")
    print(f"[info] Will extract:       {os.path.basename(out_path)}")

    if args.dry_run:
        print("[dry-run] Skipping download and extract.")
        return 0

    print("[step] Downloading ZIP...")
    zip_bytes = download_bytes(zip_url, args.token)
    print(f"[ok] Downloaded {len(zip_bytes)} bytes.")

    print("[step] Extracting UF2...")
    uf2_bytes = extract_wismeshtag_uf2_from_zip(zip_bytes, version)
    print(f"[ok] Extracted UF2 length: {len(uf2_bytes)} bytes.")

    with open(out_path, "wb") as f:
        f.write(uf2_bytes)
    print(f"[done] Wrote: {out_path}")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except KeyboardInterrupt:
        print("\n[abort] Interrupted by user.", file=sys.stderr)
        sys.exit(130)
    except Exception as e:
        print(f"[error] {e}", file=sys.stderr)
        sys.exit(1)
