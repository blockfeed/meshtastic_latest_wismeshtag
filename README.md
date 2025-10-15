# meshtastic_latest_wismeshtag

CLI helper to fetch the **latest Meshtastic alpha prerelease** (default), download the **nRF52840** ZIP asset, and extract:
`firmware-rak_wismeshtag-<version>.uf2`

## Requirements
- Python 3.8+
- `pip install requests`

## Install
```bash
chmod +x meshtastic_latest_wismeshtag.py
# optional
python3 -m venv .venv && . .venv/bin/activate
pip install --upgrade pip requests
```

## Usage
```bash
# default: latest alpha
./meshtastic_latest_wismeshtag.py

# specific tag
./meshtastic_latest_wismeshtag.py --tag v2.7.12.45f15b8

# latest stable
./meshtastic_latest_wismeshtag.py --channel stable

# custom output path
./meshtastic_latest_wismeshtag.py --out /path/to/wismeshtag.uf2

# avoid rate limits (or set env GITHUB_TOKEN)
./meshtastic_latest_wismeshtag.py --token "$GITHUB_TOKEN"

# dry run (no download/write)
./meshtastic_latest_wismeshtag.py --dry-run
```

## Verify
```bash
test -s firmware-rak_wismeshtag-*.uf2
sha256sum firmware-rak_wismeshtag-*.uf2
```

## License
GPL-3.0
