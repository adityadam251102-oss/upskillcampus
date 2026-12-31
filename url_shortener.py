"""A small, local URL shortener using only Python's standard library."""

from __future__ import annotations

import argparse
from contextlib import closing
import html
import os
import re
import secrets
import sqlite3
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

DEFAULT_DB = Path(__file__).resolve().with_name("url_shortener.db")
MAX_URL_LENGTH = 2048
CODE_PATTERN = re.compile(r"^[A-Za-z0-9_-]{1,32}$")


def validate_url(raw_url: str) -> str:
    """Return a clean HTTP(S) URL or raise ValueError."""
    if not isinstance(raw_url, str):
        raise ValueError("Enter a valid URL.")
    url = raw_url.strip()
    if not url or len(url) > MAX_URL_LENGTH:
        raise ValueError(f"URL must contain between 1 and {MAX_URL_LENGTH} characters.")
    if any(character.isspace() or ord(character) < 32 for character in url):
        raise ValueError("The URL cannot contain spaces or control characters.")

    try:
        parts = urlsplit(url)
        # Accessing .port also validates that a supplied port is numeric and in range.
        _ = parts.port
    except ValueError as exc:
        raise ValueError("The URL is malformed.") from exc

    if parts.scheme.lower() not in {"http", "https"} or not parts.hostname:
        raise ValueError("Only complete http:// or https:// URLs are accepted.")
    if parts.username is not None or parts.password is not None:
        raise ValueError("URLs containing embedded usernames or passwords are not accepted.")
    return url


def initialize_database(db_path: str | Path) -> None:
    path = Path(db_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(path)) as connection:
        with connection:
            connection.execute(
                """CREATE TABLE IF NOT EXISTS urls (
                    code TEXT PRIMARY KEY,
                    original_url TEXT NOT NULL,
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                )"""
            )
            connection.execute("CREATE INDEX IF NOT EXISTS idx_urls_created_at ON urls(created_at)")


def shorten_url(raw_url: str, db_path: str | Path = DEFAULT_DB) -> str:
    """Save a URL and return its unique short code."""
    original_url = validate_url(raw_url)
    initialize_database(db_path)
    with closing(sqlite3.connect(db_path, timeout=10)) as connection:
        with connection:
            for _ in range(10):
                code = secrets.token_urlsafe(6).replace("-", "a").replace("_", "b")
                try:
                    connection.execute(
                        "INSERT INTO urls(code, original_url) VALUES (?, ?)",
                        (code, original_url),
                    )
                    return code
                except sqlite3.IntegrityError:
                    continue
    raise RuntimeError("Could not generate a unique short code. Please try again.")


def get_original_url(code: str, db_path: str | Path = DEFAULT_DB) -> str | None:
    if not CODE_PATTERN.fullmatch(code):
        return None
    initialize_database(db_path)
    with closing(sqlite3.connect(db_path)) as connection:
        row = connection.execute(
            "SELECT original_url FROM urls WHERE code = ?", (code,)
        ).fetchone()
    return row[0] if row else None


def recent_urls(db_path: str | Path, limit: int = 10) -> list[tuple[str, str, str]]:
    initialize_database(db_path)
    with closing(sqlite3.connect(db_path)) as connection:
        return connection.execute(
            "SELECT code, original_url, created_at FROM urls ORDER BY created_at DESC, rowid DESC LIMIT ?",
            (limit,),
        ).fetchall()


def create_handler(db_path: Path, public_base_url: str):
    class URLShortenerHandler(BaseHTTPRequestHandler):
        server_version = "LocalURLShortener/1.0"

        def _send_html(self, content: str, status: int = 200) -> None:
            data = content.encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(data)))
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Content-Security-Policy", "default-src 'self' 'unsafe-inline'; form-action 'self'; frame-ancestors 'none'")
            self.end_headers()
            self.wfile.write(data)

        def _page(self, notice: str = "", short_url: str = "", status: int = 200) -> None:
            notice_html = f'<p class="notice">{html.escape(notice)}</p>' if notice else ""
            result_html = (
                '<div class="result"><span>Your short link</span>'
                f'<a id="short-link" href="{html.escape(short_url, quote=True)}">{html.escape(short_url)}</a>'
                '<button type="button" onclick="navigator.clipboard.writeText(document.getElementById(\'short-link\').href)">Copy</button></div>'
                if short_url else ""
            )
            rows = recent_urls(db_path)
            history = "".join(
                "<tr><td><a href=\"{base}/{code}\">{base}/{code}</a></td>"
                "<td><a href=\"{original}\" rel=\"noopener noreferrer\">{original}</a></td></tr>".format(
                    base=html.escape(public_base_url.rstrip("/"), quote=True),
                    code=html.escape(code),
                    original=html.escape(original, quote=True),
                )
                for code, original, _created in rows
            ) or '<tr><td colspan="2">No links created yet.</td></tr>'
            page = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>URL Shortener</title><style>
:root{{font-family:Arial,sans-serif;color:#1e293b;background:#f3f6fb}}body{{margin:0;padding:40px 16px}}main{{max-width:850px;margin:auto;background:#fff;padding:32px;border-radius:14px;box-shadow:0 8px 30px #17255412}}h1{{margin-top:0}}p{{line-height:1.5;color:#475569}}form{{display:flex;gap:10px;margin:24px 0}}input{{flex:1;min-width:0;padding:13px;border:1px solid #cbd5e1;border-radius:8px;font-size:16px}}button{{padding:12px 18px;border:0;border-radius:8px;background:#1d4ed8;color:white;font-weight:700;cursor:pointer}}.notice{{padding:12px;background:#fff7ed;border-radius:8px}}.result{{display:flex;gap:12px;align-items:center;background:#eff6ff;padding:14px;border-radius:8px;flex-wrap:wrap}}.result span{{font-weight:700}}a{{overflow-wrap:anywhere}}table{{width:100%;border-collapse:collapse;margin-top:12px}}th,td{{padding:10px;text-align:left;border-bottom:1px solid #e2e8f0}}th{{background:#f8fafc}}small{{color:#64748b}}
</style></head><body><main><h1>URL Shortener</h1><p>Convert a long HTTP or HTTPS link into a compact local link. Links are stored in a local SQLite database.</p>
{notice_html}<form method="post" action="/shorten"><input type="url" name="url" placeholder="https://example.com/your/long/link" required maxlength="2048"><button type="submit">Shorten URL</button></form>
{result_html}<h2>Recently created links</h2><table><thead><tr><th>Short link</th><th>Original URL</th></tr></thead><tbody>{history}</tbody></table>
<p><small>Local demo only. Do not use as a public production service without authentication, abuse controls, HTTPS, rate limiting and operational monitoring.</small></p></main></body></html>"""
            self._send_html(page, status)

        def do_GET(self) -> None:  # noqa: N802
            path = self.path.split("?", 1)[0]
            if path == "/":
                self._page()
                return
            code = path.lstrip("/")
            target = get_original_url(code, db_path)
            if target:
                self.send_response(302)
                self.send_header("Location", target)
                self.send_header("Cache-Control", "no-store")
                self.end_headers()
            else:
                self._page("That short link was not found.", status=404)

        def do_POST(self) -> None:  # noqa: N802
            if self.path != "/shorten":
                self._page("Page not found.", status=404)
                return
            try:
                length = int(self.headers.get("Content-Length", "0"))
            except ValueError:
                self._page("Invalid request.", status=400)
                return
            if length <= 0 or length > 8192:
                self._page("Invalid request size.", status=400)
                return
            form = parse_qs(self.rfile.read(length).decode("utf-8", errors="replace"))
            try:
                raw_url = form.get("url", [""])[0]
                code = shorten_url(raw_url, db_path)
            except (ValueError, RuntimeError) as exc:
                self._page(str(exc), status=400)
                return
            self._page("Link created successfully.", f"{public_base_url.rstrip('/')}/{code}")

        def log_message(self, fmt: str, *args) -> None:
            # Keep the terminal log useful without exposing the full submitted URL.
            super().log_message(fmt, *args)

    return URLShortenerHandler


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the local URL shortener web app.")
    parser.add_argument("--host", default="127.0.0.1", help="Bind address (default: 127.0.0.1).")
    parser.add_argument("--port", type=int, default=5000, help="Port (default: 5000).")
    parser.add_argument("--db", type=Path, default=DEFAULT_DB, help="SQLite database path.")
    args = parser.parse_args()
    if not (1 <= args.port <= 65535):
        parser.error("--port must be between 1 and 65535")
    initialize_database(args.db)
    base_url = os.environ.get("PUBLIC_BASE_URL", f"http://{args.host}:{args.port}")
    server = ThreadingHTTPServer((args.host, args.port), create_handler(args.db, base_url))
    print(f"URL Shortener running at {base_url}")
    print("Press Ctrl+C to stop the server.")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nServer stopped.")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
