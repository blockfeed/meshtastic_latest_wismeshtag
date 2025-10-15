# meshtastic_latest_wismeshtag

CLI helper to fetch the **latest Meshtastic alpha prerelease** (default), download the **nRF52840** ZIP asset, and extract:
`firmware-rak_wismeshtag-<version>.uf2`

## Requirements
- Python 3.8+ (stdlib only; no external deps)

## Install
```
chmod +x meshtastic_latest_wismeshtag.py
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

# avoid API rate limits (or set env GITHUB_TOKEN)
./meshtastic_latest_wismeshtag.py --token "$GITHUB_TOKEN"

# dry run (no download/write)
./meshtastic_latest_wismeshtag.py --dry-run
```

## Flashing the WisMeshTag (DFU / UF2 drag-and-drop)
1. Connect the device via USB.
2. **Press the rear button twice** to enter DFU/UF2 bootloader mode.
3. A mass-storage device (WisMesh) will enumerate.
4. Drag the generated `firmware-rak_wismeshtag-<version>.uf2` onto that disk.

## Verify
```bash
test -s firmware-rak_wismeshtag-*.uf2
sha256sum firmware-rak_wismeshtag-*.uf2
```

## License
GPL-3.0
