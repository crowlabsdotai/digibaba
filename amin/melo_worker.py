#!/usr/bin/env python3
"""
MeloTTS worker service - a tiny persistent HTTP server, run under melo_venv
(Python 3.9, matching Wilson's own Dockerfile). MeloTTS pins
transformers==4.27.4, which conflicts with the main server's Python 3.12
environment, so it runs as its own process - exactly like Wilson's actual
architecture, where MeloTTS is its own container/service, not in-process.

Keeps the model loaded in memory across requests (loading it fresh per
call took ~6s, which would be too slow for live conversation).

Usage: melo_venv/bin/python3 melo_worker.py
Listens on http://127.0.0.1:8788/tts (POST, form field "text") -> wav bytes
"""
import io
import time
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs

from melo.api import TTS

PORT = 8788
print("[melo_worker] loading MeloTTS model (this takes a few seconds)...")
_model = TTS(language="EN", device="cpu")
_speaker_id = _model.hps.data.spk2id["EN-US"]
print("[melo_worker] ready.")


class Handler(BaseHTTPRequestHandler):
    def log_message(self, fmt, *args):
        pass  # keep stdout clean

    def do_GET(self):
        if self.path == "/health":
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(b'{"ok": true}')
        else:
            self.send_response(404)
            self.end_headers()

    def do_POST(self):
        if self.path != "/tts":
            self.send_response(404)
            self.end_headers()
            return
        length = int(self.headers.get("Content-Length", 0))
        body = self.rfile.read(length)
        fields = parse_qs(body.decode())
        text = fields.get("text", [""])[0]
        if not text:
            self.send_response(400)
            self.end_headers()
            return

        t0 = time.time()
        out_path = f"/tmp/melo_out_{int(t0*1000)}.wav"
        _model.tts_to_file(text, _speaker_id, out_path, speed=1.0, quiet=True)
        with open(out_path, "rb") as f:
            wav_bytes = f.read()
        print(f"[melo_worker] synthesized {len(text)} chars in {time.time()-t0:.2f}s")

        self.send_response(200)
        self.send_header("Content-Type", "audio/wav")
        self.send_header("Content-Length", str(len(wav_bytes)))
        self.end_headers()
        self.wfile.write(wav_bytes)


if __name__ == "__main__":
    server = HTTPServer(("127.0.0.1", PORT), Handler)
    print(f"[melo_worker] listening on http://127.0.0.1:{PORT}")
    server.serve_forever()
