#!/usr/bin/env python3
"""Serve the 3D atlas locally.

The atlas is normally served from the `web/` folder, but documentation links
point to `../docs`. This small server maps both `/` and `/web/` to `web/`, and
serves `/docs/`, `/references/`, and the root Markdown files from the package
root. It avoids the common 404 when a plain `http.server` is started in the
wrong directory.
"""
from __future__ import annotations

import argparse
import os
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import unquote, urlparse

ROOT = Path(__file__).resolve().parents[1]
WEB = ROOT / "web"


class AtlasHandler(SimpleHTTPRequestHandler):
    def translate_path(self, path: str) -> str:
        parsed = urlparse(path)
        raw = unquote(parsed.path)
        if raw.startswith("/web/"):
            raw = raw[4:]
        elif raw == "/web":
            raw = "/"
        if raw.startswith("/docs/") or raw.startswith("/references/") or raw in {
            "/README.md", "/README.zh-CN.md", "/SKILL.md", "/LICENSE", "/DATA_LICENSE.md",
            "/THIRD_PARTY_NOTICES.md", "/CITATION.cff", "/index.html",
        }:
            base = ROOT
        else:
            base = WEB
        rel = raw.lstrip("/")
        target = (base / rel).resolve()
        # Prevent path traversal outside the selected base.
        if base not in target.parents and target != base:
            return str(WEB / "index.html")
        if target.is_dir():
            target = target / "index.html"
        return str(target)

    def end_headers(self) -> None:
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def log_message(self, fmt: str, *args) -> None:
        print("%s - %s" % (self.address_string(), fmt % args), flush=True)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--port", type=int, default=8000)
    args = ap.parse_args()
    handler = partial(AtlasHandler, directory=str(WEB))
    server = ThreadingHTTPServer((args.host, args.port), handler)
    print(f"ABAQUS Bridge Atlas: http://{args.host}:{args.port}/", flush=True)
    print(f"Also available at:    http://{args.host}:{args.port}/web/", flush=True)
    print("Press Ctrl+C to stop.", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
