
<p align="center">
  <img src="assets/pocketshare-banner.png"
       alt="PocketShare - Personal File Sharing Server"
       width="100%">
</p>

# 🚀 PocketShare

Your personal file-sharing server. Your phone is the host.

PocketShare is a lightweight, self-hosted file-transfer server built with Python and Flask. It allows you to transfer files between Android phones and Linux laptops through a web browser over the same trusted Wi-Fi network.

No cloud account. No external transfer service. Just your devices and your local network.

<p align="center">
  <a href="https://github.com/harshp001/PocketShare/releases"><img src="https://img.shields.io/github/v/release/harshp001/PocketShare?style=for-the-badge&color=blue" alt="Latest Release"></a>
  <a href="https://github.com/harshp001/PocketShare/stargazers"><img src="https://img.shields.io/github/stars/harshp001/PocketShare?style=for-the-badge" alt="GitHub Stars"></a>
  <a href="https://github.com/harshp001/PocketShare/issues"><img src="https://img.shields.io/github/issues/harshp001/PocketShare?style=for-the-badge" alt="GitHub Issues"></a>
</p>---

✨ Features

- 📱 Responsive Web Interface — Works on phones and laptops.
- 📤 File Upload — Upload multiple files through your browser.
- 📥 File Download — Retrieve files from your server.
- 🗑️ File Management — List and delete transferred files.
- 🔐 Token Authentication — Random 256-bit access token generated on first launch.
- 🛡️ Security Checks — Token validation, filename/path validation and symlink avoidance.
- 📦 Upload Limits — 512 MB maximum upload size by default.
- 🔄 Safe Uploads — Temporary files and atomic rename operations.
- 🌐 Local Network — Transfer files without a cloud account or third-party transfer service.

🏗️ Architecture

PocketShare uses a simple client-server architecture.

       ANDROID PHONE
      ┌──────────────┐
      │    Termux    │
      │              │
      │  Flask Server│
      │   Port 8765  │
      └──────┬───────┘
             │
       Trusted Wi-Fi
             │
      ┌──────▼───────┐
      │ Laptop / PC  │
      │              │
      │ Web Browser  │
      └──────────────┘

The recommended setup is to run PocketShare on your Android phone and access it from a laptop connected to the same Wi-Fi network.

📲 Installation

1. Android (Termux)

Requirements

- Android device.
- Termux installed from a trusted source.
- Python and pip (installed by the setup script).

Installation

1. Download or clone this repository into your Termux home directory.
2. Open Termux.
3. Enter the project directory:

cd ~/pocketshare

4. Run the installation script:

bash scripts/install-termux.sh

5. Start PocketShare:

bash scripts/start.sh

On first launch, PocketShare generates an access token.

Keep this token private.

The server listens on port "8765" by default and stores transferred files in the project's "shared/" directory.

2. Connect from your laptop

1. Connect your phone and laptop to the same trusted Wi-Fi network.
2. Find your phone's Wi-Fi IPv4 address from Android Wi-Fi settings.
3. On your laptop, open a browser.
4. Enter:

http://PHONE_IP:8765

Replace "PHONE_IP" with your phone's actual local IP address.

5. Enter the access token displayed in Termux.
6. Select Connect.

You can now upload, download and delete files through the browser.

3. Linux Installation

PocketShare can also run directly on Linux.

Run:

bash scripts/install-linux.sh

Then:

bash scripts/start.sh

Open:

http://127.0.0.1:8765

Linux installation is useful for local testing or running PocketShare on a Linux machine instead of Android.

---

⚙️ Configuration

PocketShare supports environment variables for customizing the server.

Variable| Default| Description
"POCKETSHARE_HOST"| "0.0.0.0"| Server listening address
"POCKETSHARE_PORT"| "8765"| Server port
"POCKETSHARE_MAX_UPLOAD_MB"| "512"| Maximum upload size
"POCKETSHARE_DATA_DIR"| "./shared"| File storage directory
"POCKETSHARE_TOKEN"| Generated| Custom access token
"POCKETSHARE_TOKEN_FILE"| "./.access_token"| Token file location

Example:

Run PocketShare with a different port and upload limit:

POCKETSHARE_PORT=9000 \
POCKETSHARE_MAX_UPLOAD_MB=1024 \
bash scripts/start.sh

Access token management

- A random token is generated on first launch.
- The token is stored in ".access_token".
- The file is created with owner-only permissions where supported.
- Keep a secure backup if you need to retain the same token.
- To generate a new token, stop the server and delete ".access_token" (unless a custom "POCKETSHARE_TOKEN" is configured).

---

🔒 Security

Security is important when transferring personal files.

PocketShare includes:

- Random 256-bit access token generation.
- Authentication for file operations.
- Constant-time token comparison.
- Filename and path validation.
- Symlink avoidance.
- Temporary-file and atomic rename uploads.
- Security response headers.

Important security limitations

- The default connection uses HTTP, not HTTPS.
- Access tokens and transferred files are not encrypted in transit.
- Anyone with your access token can access file operations.
- Uploaded files are stored unencrypted.
- Use PocketShare only on a trusted private network.
- Never expose the server directly to the public internet or configure public port forwarding.
- Stop the server when you finish transferring files.

For untrusted networks, use a VPN such as WireGuard or Tailscale rather than exposing the HTTP port directly.

---

🧪 Running Tests

PocketShare includes an automated backend test suite.

From the project directory, run:

.venv/bin/python -m unittest discover -s tests -v

The tests cover:

- Public health endpoint.
- Authentication requirements.
- Invalid access tokens.
- File upload, listing, download and deletion.
- Duplicate filename handling.
- Invalid path and traversal attempts.

---

🛠️ Troubleshooting

Problem| Possible solution
Laptop cannot connect| Check that both devices use the same Wi-Fi network.
Connection refused| Ensure Termux is running and PocketShare is started.
401 Unauthorized| Enter the correct access token.
413 Upload too large| Increase "POCKETSHARE_MAX_UPLOAD_MB".
Cannot access Android Downloads| Run "termux-setup-storage" and grant permission.
Server stops in background| Keep Termux open and review battery optimization settings.

---

📁 Project Structure

PocketShare/
│
├── app.py
├── requirements.txt
├── README.md
│
├── scripts/
│   ├── install-termux.sh
│   ├── install-linux.sh
│   └── start.sh
│
├── templates/
│   └── index.html
│
├── static/
│   ├── app.js
│   └── style.css
│
├── tests/
│   └── test_app.py
│
└── shared/
    └── .gitkeep

File| Purpose
"app.py"| Flask backend and API
"requirements.txt"| Python dependencies
"templates/"| Browser interface
"static/"| CSS and JavaScript
"scripts/"| Installation and startup scripts
"tests/"| Automated tests
"shared/"| Transferred file storage

---

📌 Release Information

Current Version: v1.0.0

The first public release of PocketShare.

See the "Releases" (https://github.com/harshp001/PocketShare/releases) page for release information.

🤝 Contributing

Suggestions, bug reports and improvements are welcome.

If you find an issue, please open a GitHub issue with details about the problem.

👨‍💻 Author

Harsh Pandya

- GitHub: "@harshp001" (https://github.com/harshp001)

⭐ Support

If you find PocketShare useful, consider giving the repository a star on GitHub.

It helps the project gain visibility and encourages further development.

---

<p align="center">
  **PocketShare — Simple. Private. Local.**
</p>
