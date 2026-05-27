#!/usr/bin/env python3
"""
Tikdrop Proxy Server
Jalankan: python3 server.py
Lalu buka: http://localhost:8080
"""

import http.server
import urllib.request
import urllib.parse
import json
import os
import sys

PORT = 8080
HTML_FILE = "tikdrop.html"

class TikdropHandler(http.server.BaseHTTPRequestHandler):

    def log_message(self, format, *args):
        print(f"  [{self.address_string()}] {format % args}")

    def send_cors(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")

    def do_OPTIONS(self):
        self.send_response(200)
        self.send_cors()
        self.end_headers()

    def do_GET(self):
        # Sajikan file HTML utama
        if self.path == "/" or self.path == "/index.html":
            self.serve_file(HTML_FILE, "text/html; charset=utf-8")
        else:
            self.send_response(404)
            self.end_headers()
            self.wfile.write(b"Not found")

    def do_POST(self):
        if self.path == "/proxy":
            self.handle_proxy()
        else:
            self.send_response(404)
            self.end_headers()

    def handle_proxy(self):
        try:
            length = int(self.headers.get("Content-Length", 0))
            raw_body = self.rfile.read(length)
            params = urllib.parse.parse_qs(raw_body.decode("utf-8"))

            tiktok_url = params.get("url", [""])[0]
            if not tiktok_url:
                self.respond_json({"error": "URL tidak boleh kosong"}, 400)
                return

            # Kirim request ke ssstik.io
            post_data = urllib.parse.urlencode({
                "id": tiktok_url,
                "locale": "id",
                "tt": "1"
            }).encode("utf-8")

            req = urllib.request.Request(
                "https://ssstik.io/abc?url=dl",
                data=post_data,
                method="POST"
            )
            req.add_header("Content-Type", "application/x-www-form-urlencoded; charset=UTF-8")
            req.add_header("HX-Request", "true")
            req.add_header("HX-Current-URL", "https://ssstik.io/")
            req.add_header("User-Agent", "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36")
            req.add_header("Referer", "https://ssstik.io/")
            req.add_header("Origin", "https://ssstik.io")

            with urllib.request.urlopen(req, timeout=20) as resp:
                html_bytes = resp.read()
                html = html_bytes.decode("utf-8", errors="replace")

            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_cors()
            self.end_headers()
            self.wfile.write(html.encode("utf-8"))

        except urllib.error.HTTPError as e:
            self.respond_json({"error": f"ssstik.io error: HTTP {e.code}"}, 502)
        except urllib.error.URLError as e:
            self.respond_json({"error": f"Tidak bisa terhubung ke ssstik.io: {e.reason}"}, 502)
        except Exception as e:
            self.respond_json({"error": str(e)}, 500)

    def respond_json(self, data, status=200):
        body = json.dumps(data).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_cors()
        self.end_headers()
        self.wfile.write(body)

    def serve_file(self, filename, content_type):
        script_dir = os.path.dirname(os.path.abspath(__file__))
        filepath = os.path.join(script_dir, filename)
        try:
            with open(filepath, "rb") as f:
                content = f.read()
            self.send_response(200)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(content)))
            self.end_headers()
            self.wfile.write(content)
        except FileNotFoundError:
            self.send_response(404)
            self.end_headers()
            self.wfile.write(b"File tidak ditemukan")


def main():
    script_dir = os.path.dirname(os.path.abspath(__file__))
    os.chdir(script_dir)

    print("=" * 50)
    print("  🎵  Tikdrop Proxy Server")
    print("=" * 50)
    print(f"  Buka browser: http://localhost:{PORT}")
    print(f"  Tekan Ctrl+C untuk berhenti")
    print("=" * 50)

    server = http.server.HTTPServer(("localhost", PORT), TikdropHandler)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n  Server dihentikan.")
        sys.exit(0)


if __name__ == "__main__":
    main()
