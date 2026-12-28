"""Local-only HTTP adapter with a fixed list of public resources."""

from base64 import b64decode
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

from .corpus import Corpus
from .game import Game
from .geo import Point
from .pixels import decode, street
from .records import require
from .storage import canonical, parse

WEB = Path(__file__).parent / "web"
STATIC = {
    "/": ("index.html", "text/html"),
    "/map.js": ("map.js", "text/javascript"),
    "/app.js": ("app.js", "text/javascript"),
    "/atlas.css": ("atlas.css", "text/css"),
}


class Service:
    def __init__(self, game):
        self.game = game
        self.pixels = {key for r in game.deck for key in r.pixels}

    def get(self, uri):
        path = urlsplit(uri)
        if path.path in STATIC:
            name, kind = STATIC[path.path]
            return kind, (WEB / name).read_bytes()
        if path.path == "/borders":
            return "application/json", (self.game.corpus.path / "borders.json").read_bytes()
        if path.path.startswith("/pixels/"):
            key = path.path.removeprefix("/pixels/")
            require(key in self.pixels, "unknown image")
            return "image/jpeg", (self.game.corpus.path / "pixels" / f"{key}.jpg").read_bytes()
        require(path.path == "/scene", "unknown route")
        args = parse_qs(path.query, strict_parsing=True)
        require(
            set(args) == {"round", "views"} and all(len(v) == 1 for v in args.values()),
            "invalid view request",
        )
        return "application/json", canonical(
            self.game.scene(int(args["round"][0]), int(args["views"][0]))
        )

    def post(self, path, request):
        require(type(request) is dict, "invalid body")
        if path == "/guess":
            require(set(request) == {"index", "views", "lat", "lon"}, "invalid guess")
            return self.game.submit(
                request["index"], request["views"], Point(request["lat"], request["lon"])
            )
        if path == "/replay":
            return self.game.replay(request)
        if path == "/manual":
            require(
                set(request) == {"images"}
                and type(request["images"]) is list
                and 1 <= len(request["images"]) <= 2,
                "invalid upload",
            )
            images = [street(decode(b64decode(x, validate=True))) for x in request["images"]]
            return self.game.gallery.predictor.manual(images)
        raise ValueError("unknown action")


class Handler(BaseHTTPRequestHandler):
    def reply(self, status, kind, raw):
        self.send_response(status)
        self.send_header("Content-Type", kind)
        self.send_header("Content-Length", str(len(raw)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header(
            "Content-Security-Policy",
            "default-src 'self'; img-src 'self' blob: data:; frame-ancestors 'none'; base-uri 'none'",
        )
        self.end_headers()
        self.wfile.write(raw)

    def handle_request(self, post):
        try:
            host = f"127.0.0.1:{self.server.server_port}"
            require(self.headers.get("Host") == host, "local host required")
            if post:
                require(self.headers.get("Origin") == "http://" + host, "invalid origin")
                require(self.headers.get_content_type() == "application/json", "expected JSON")
                size = int(self.headers["Content-Length"])
                require(0 < size <= 54_000_000, "invalid body size")
                data = self.server.service.post(self.path, parse(self.rfile.read(size)))
                kind, raw = "application/json", canonical(data)
            else:
                kind, raw = self.server.service.get(self.path)
        except (OSError, ValueError, TypeError, KeyError, IndexError, OverflowError) as exc:
            self.reply(
                400,
                "application/json",
                canonical({"error": type(exc).__name__, "detail": str(exc)}),
            )
            return
        self.reply(200, kind, raw)

    def do_GET(self):
        self.handle_request(False)

    def do_POST(self):
        self.handle_request(True)


def serve(port, corpus=None):
    require(0 <= port <= 65535, "invalid port")
    with HTTPServer(("127.0.0.1", port), Handler) as server:
        server.service = Service(Game(corpus or Corpus()))
        print(f"http://127.0.0.1:{server.server_port}/", flush=True)
        server.serve_forever()
