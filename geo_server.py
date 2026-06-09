"""
geo_server.py — PhantomDroid Geo Intelligence Server
Serves geo_trace_map.html and map_data.json over HTTP so
the browser can fetch live coordinates without CORS issues.
"""
import http.server
import socketserver
import json
import os
import threading
import webbrowser
import time

PORT = 8000
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

class GeoHandler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=BASE_DIR, **kwargs)

    def do_GET(self):
        # Add CORS headers for all responses
        if self.path.startswith('/map_data.json'):
            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.send_header('Access-Control-Allow-Origin', '*')
            self.send_header('Cache-Control', 'no-cache, no-store, must-revalidate')
            self.end_headers()
            try:
                fpath = os.path.join(BASE_DIR, 'map_data.json')
                if os.path.exists(fpath):
                    with open(fpath, 'r', encoding='utf-8') as f:
                        self.wfile.write(f.read().encode('utf-8'))
                else:
                    self.wfile.write(b'{}')
            except Exception as e:
                self.wfile.write(b'{}')
        else:
            super().do_GET()

    def log_message(self, format, *args):
        # Suppress log spam
        pass

def run_server():
    with socketserver.TCPServer(("", PORT), GeoHandler) as httpd:
        httpd.allow_reuse_address = True
        httpd.serve_forever()

if __name__ == '__main__':
    print("=" * 55)
    print("  [ PHANTOMDROID GEO INTELLIGENCE SERVER ]  ")
    print("=" * 55)
    print(f"  Serving on: http://localhost:{PORT}")
    print(f"  Map URL   : http://localhost:{PORT}/geo_trace_map.html")
    print(f"  Data URL  : http://localhost:{PORT}/map_data.json")
    print("=" * 55)
    print()

    # Start server in background thread
    t = threading.Thread(target=run_server, daemon=True)
    t.start()

    time.sleep(0.5)
    print("[!] Opening Geo Trace Map in browser...")
    webbrowser.open(f"http://localhost:{PORT}/geo_trace_map.html")
    print("[+] Server is live. Keep this window open while tracking.")
    print("[+] Run GPS Tracker (Feature 52) to push live coordinates.")
    print()
    print("[*] Press Ctrl+C to stop the server.")
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n[!] Geo Server stopped.")
