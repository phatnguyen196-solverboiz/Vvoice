"""Vvoice. Local TTS and voice creation using the offline VieNeu engine."""

from freevoice import Voices, SR
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from collections import OrderedDict
from threading import Lock
from pathlib import Path
import io
import secrets
import webbrowser
import sys
import json
import soundfile as sf
from random_voice import select_seed
from natural import profile, synthesize
from phrasing import plan

HERE = Path(__file__).resolve().parent
TOKEN = secrets.token_urlsafe(24)
LOCK = Lock()
KNOWN = json.loads((HERE / "names.json").read_text(encoding="utf8"))
cache = OrderedDict()


def identity(engine, n, family):
    if not 0 <= n <= 4294967295:
        raise ValueError("Seed cần nằm trong khoảng 0 đến 4294967295.")
    key = (family, n)
    if key not in cache:
        cache[key] = profile(engine, n, family)
        if len(cache) > 32:
            cache.popitem(last=False)
    cache.move_to_end(key)
    return cache[key]


def render_with_info(engine, n, text, reading, temp=0.705, family="new", takes=1):
    if temp not in (0.705, 0.72, 0.68):
        raise ValueError("Nhiệt độ không hợp lệ.")
    if not 0 <= reading <= 4294967295:
        raise ValueError("Seed câu đọc không hợp lệ.")
    if takes not in (1, 2):
        raise ValueError("Chọn một hoặc hai lượt đọc.")
    with LOCK:
        parts = plan(text)
        voice = identity(engine, n, family)
        x, log = synthesize(engine, voice, parts, reading, temp, takes)
    out = io.BytesIO()
    sf.write(out, x, SR, format="WAV", subtype="PCM_24")
    return out.getvalue(), log


def render(engine, n, text, reading, temp=0.705):
    """Keep the previous Python entry point for reproducing raw Vvoice Classic samples."""
    if temp not in (0.705, 0.72, 0.68) or not 0 <= reading <= 4294967295:
        raise ValueError("Thông số không hợp lệ.")
    if not text.strip() or len(text.strip()) > 180 or len(text.split()) > 32:
        raise ValueError("Câu gốc tối đa 32 tiếng.")
    with LOCK:
        v, c, _ = identity(engine, n, "classic")
        x, _ = engine.speak(text.strip(), v, reading, c, temp, 1.14)
    out = io.BytesIO()
    sf.write(out, x, SR, format="WAV", subtype="PCM_24")
    return out.getvalue()


class Request(BaseHTTPRequestHandler):
    def send_body(self, b, mime, status=200, extra=None):
        self.send_response(status)
        self.send_header("Content-Type", mime)
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(b)))
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header(
            "Content-Security-Policy",
            "default-src 'self'; media-src blob: 'self'; script-src 'self' 'unsafe-inline';style-src 'self' 'unsafe-inline';base-uri 'none';frame-ancestors 'none'",
        )
        for k, v in (extra or {}).items():
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(b)

    def do_GET(self):
        if self.headers.get("Host") != self.server.addr:
            return self.send_error(404)
        if self.path == "/random" and self.headers.get("X-Vvoice") == TOKEN:
            return self.send_body(str(select_seed()).encode(), "text/plain")
        if self.path != "/":
            return self.send_error(404)
        tpl = (HERE / "index.html").read_text(encoding="utf8")
        data = json.dumps(dict(token=TOKEN, voices=KNOWN), ensure_ascii=False)
        self.send_body(
            tpl.replace("/*DATA*/null", data).encode(), "text/html;charset=utf-8"
        )

    def do_POST(self):
        if (
            self.path != "/speak"
            or self.headers.get("Host") != self.server.addr
            or self.headers.get("Origin") != "http://" + self.server.addr
            or self.headers.get("X-Vvoice") != TOKEN
        ):
            return self.send_error(403)
        try:
            size = int(self.headers.get("Content-Length", "0"))
            if size <= 0 or size > 16384:
                raise ValueError("Dữ liệu quá dài.")
            obj = json.loads(self.rfile.read(size))
            n, reading = int(obj["seed"]), int(obj["reading"])
            temp = float(obj.get("temp", 0.705))
            if "family" not in obj:  # Classic API
                b = render(self.server.engine, n, obj["text"], reading, temp)
                log = [dict(selected=reading)]
            else:
                b, log = render_with_info(
                    self.server.engine,
                    n,
                    obj["text"],
                    reading,
                    temp,
                    obj["family"],
                    int(obj.get("takes", 1)),
                )
        except Exception as exc:
            return self.send_body(str(exc).encode(), "text/plain;charset=utf-8", 400)
        info = ",".join(str(segment["selected"]) for segment in log)
        self.send_body(b, "audio/wav", extra={"X-Vvoice-Seeds": info})


def weights_path():
    manifest = json.loads((HERE / "models.json").read_text(encoding="utf-8"))
    for item in manifest:
        path = HERE / item["path"]
        if not path.is_file() or path.stat().st_size != item["bytes"]:
            raise SystemExit(
                f"Thiếu tệp hoặc sai kích thước {item['path']}. "
                "Chạy python download_models.py hoặc giải nén đầy đủ Vvoice-Windows.zip."
            )
    return HERE / "weights"


def main():
    e = Voices(weights_path())
    with ThreadingHTTPServer(("127.0.0.1", 0), Request) as server:
        server.engine = e
        server.addr = f"127.0.0.1:{server.server_port}"
        url = "http://" + server.addr + "/"
        print(url, flush=True)
        if "--quiet" not in sys.argv:
            webbrowser.open(url)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass


if __name__ == "__main__":
    main()
