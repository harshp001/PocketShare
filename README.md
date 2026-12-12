# PocketShare

A small, self-hosted file-transfer server for Android (Termux) and Linux. The recommended setup is to run the server on the phone and open its web interface from a laptop on the same trusted Wi-Fi network.

## Features

- Browser interface that adapts to phones and laptops
- Upload multiple files, list, download, and delete
- Random 256-bit access token generated on first launch
- Token required for all file operations; constant-time token comparison
- Upload size limit (512 MB by default), unique names rather than overwrites
- Temporary-file + atomic rename uploads
- Filename/path validation, symlink avoidance, security response headers
- No cloud account, external frontend assets, or third-party transfer service

## 1. Install on Android (Termux)

1. Install Termux from a trusted source such as F-Droid or the official Termux GitHub releases. Avoid mixing Termux and add-on installs from different sources.
2. Extract this project folder into Termux-accessible storage or clone/copy it into `$HOME/pocketshare`.
3. In Termux, run `termux-setup-storage` if you want to access Android shared storage, then grant the permission prompt.
4. Enter the project directory and run:

   ```bash
   bash scripts/install-termux.sh
   bash scripts/start.sh
   ```

The first start prints an access token. Keep it private. The server listens on port **8765** and stores transfers in the project's `shared/` folder by default.

## 2. Connect from Linux laptop

1. Connect the laptop and phone to the same trusted Wi-Fi network. Disable VPN/client isolation if it prevents local device connections.
2. Find the phone's Wi-Fi IPv4 address in Android Wi-Fi network details. In Termux you can also try `ip -4 addr` (look for the Wi-Fi interface address).
3. On the laptop, open `http://PHONE_IP:8765` (replace `PHONE_IP` with the phone's address).
4. Paste the access token printed by Termux and select **Connect**.
5. Upload, download, or delete files from the browser.

To send a laptop file to the phone, use the browser upload area. To retrieve a phone file, select Download. Files live in `shared/` unless you configure another data directory.

## 3. Linux installation (optional server or client-side test)

```bash
bash scripts/install-linux.sh
bash scripts/start.sh
```

Then open `http://127.0.0.1:8765`. The Linux installation is useful for testing or running the server on Linux instead of Android.

## Configuration

Environment variables (set before `bash scripts/start.sh`):

| Variable | Default | Purpose |
|---|---|---|
| `POCKETSHARE_HOST` | `0.0.0.0` | Listen address. Use `127.0.0.1` for local-only access. |
| `POCKETSHARE_PORT` | `8765` | TCP port |
| `POCKETSHARE_MAX_UPLOAD_MB` | `512` | Maximum size of one upload |
| `POCKETSHARE_DATA_DIR` | `./shared` | Storage directory |
| `POCKETSHARE_TOKEN` | generated | Override token (use a long random value) |
| `POCKETSHARE_TOKEN_FILE` | `./.access_token` | Token file path |

Example:

```bash
POCKETSHARE_PORT=9000 POCKETSHARE_MAX_UPLOAD_MB=1024 bash scripts/start.sh
```

The generated `.access_token` file is created with owner-only permissions where supported. Back it up securely if you need to retain the same token. Delete it while the server is stopped to generate a new token on next launch (unless `POCKETSHARE_TOKEN` is set).

## Security notes — read before use

- This default setup uses **HTTP, not HTTPS**. The token and files are not encrypted in transit. Use it only on a trusted private Wi-Fi network; do not port-forward the server, expose it to the public internet, or use public Wi-Fi.
- Anyone who obtains the token can list, download, upload, and delete files. Do not share it casually.
- Android may stop background Termux processes to save battery. Keep Termux open and exempt it from battery optimization while transferring.
- The server binds to all interfaces by default so the laptop can connect. Stop it with `Ctrl+C` when finished.
- This is designed for a trusted home/local network, not as an internet-facing multi-user service. For untrusted networks, use a VPN such as WireGuard/Tailscale and avoid exposing the HTTP port directly.
- Uploaded files are stored unencrypted on the phone. Android storage permissions and device lock remain important.

## Tests

Install dependencies, then run:

```bash
.venv/bin/python -m unittest discover -s tests -v
```

Tests cover health, authentication, upload/list/download/delete, duplicate filenames, and traversal attempts.

## Troubleshooting

- **Laptop cannot connect:** verify same Wi-Fi, correct phone IP, Termux still running, and no guest-network/client isolation. Try `http://PHONE_IP:8765` exactly.
- **Connection refused:** restart `bash scripts/start.sh`; check whether Android killed Termux or another app uses port 8765.
- **401 Unauthorized:** paste the full current token from the Termux startup output.
- **413 upload too large:** raise `POCKETSHARE_MAX_UPLOAD_MB` and restart. Ensure sufficient free phone storage.
- **Cannot access Android Downloads:** run `termux-setup-storage`, grant permission, then copy files into the project `shared/` folder or set `POCKETSHARE_DATA_DIR` to an accessible directory.
- **Battery/background issue:** keep Termux in foreground during transfers and review Android battery optimization settings.

## Project layout

- `app.py` — backend API and server entry point
- `templates/index.html` — web interface
- `static/` — local CSS and JavaScript
- `shared/` — received files
- `scripts/` — Termux/Linux install and start scripts
- `tests/` — automated backend tests
