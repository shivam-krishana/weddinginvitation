"""PDF export matching the live website (jewel bands, arches, miniatures).

Renders print-website.html in headless Chrome and saves:
  print/wedding-invitation-website.pdf

Run from project root:  python3 tools/make-website-pdf.py
"""

from __future__ import annotations

import http.server
import os
import shutil
import socket
import subprocess
import threading
import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PRINT_DIR = os.path.join(ROOT, "print")
OUT_PDF = os.path.join(PRINT_DIR, "wedding-invitation-website.pdf")

CHROME_CANDIDATES = (
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
    "google-chrome",
    "chromium",
)


def _free_port() -> int:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(("127.0.0.1", 0))
        return sock.getsockname()[1]


def _find_chrome() -> str:
    for candidate in CHROME_CANDIDATES:
        path = shutil.which(candidate) if "/" not in candidate else candidate
        if path and os.path.isfile(path):
            return path
    raise SystemExit("Chrome/Chromium not found — install Google Chrome for PDF export.")


def main() -> None:
    os.makedirs(PRINT_DIR, exist_ok=True)
    port = _free_port()
    os.chdir(ROOT)

    class Handler(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *_args) -> None:
            pass

    server = http.server.HTTPServer(("127.0.0.1", port), Handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    time.sleep(0.4)

    url = f"http://127.0.0.1:{port}/print-website.html"
    chrome = _find_chrome()

    cmd = [
        chrome,
        "--headless=new",
        "--disable-gpu",
        "--no-pdf-header-footer",
        "--run-all-compositor-stages-before-draw",
        "--virtual-time-budget=15000",
        f"--print-to-pdf={OUT_PDF}",
        url,
    ]
    try:
        subprocess.run(cmd, check=True, timeout=90)
    finally:
        server.shutdown()

    if not os.path.isfile(OUT_PDF):
        raise SystemExit("PDF was not created.")

    print("wedding-invitation-website.pdf", os.path.getsize(OUT_PDF) // 1024, "KB")


if __name__ == "__main__":
    main()