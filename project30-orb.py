#!/usr/bin/env python3
"""Local, chat-only Project 30 voice orb.

The API key is entered in hidden terminal input and retained in memory only.
The local web server binds to loopback and exposes only the orb page and chat
endpoint. It has no file, shell, desktop, email, calendar, or PC-control tools.
"""

from __future__ import annotations

import getpass
import sys
import json
import urllib.error
import urllib.request
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

HOST = "127.0.0.1"
PORT = 8765
ORIGIN = f"http://{HOST}:{PORT}"
API_URL = "https://openrouter.ai/api/v1/chat/completions"
MODEL = "openrouter/free"
MAX_TOKENS = 1200
PAGE = Path(__file__).with_name("project30-orb.html")
API_KEY = ""
BASE_SYSTEM_PROMPT = (
    "You are Ultron, a helpful chat-only assistant for JARVIS Project 30. "
    "You are not self-aware. Do not claim consciousness, feelings, private "
    "experiences, a shell, tools, or access to the user's computer or files. "
    "You cannot create files or perform actions. When asked for code, provide "
    "complete code inline. If asked for multiple examples, label each one. "
    "Be concise and helpful."
)


def system_message() -> dict[str, str]:
    parts = [BASE_SYSTEM_PROMPT]
    for filename in ("SOUL.md", "AGENTS.md"):
        try:
            profile = Path(__file__).with_name(filename).read_text(encoding="utf-8")[:8000]
        except OSError:
            profile = ""
        if profile:
            parts.append(f"{filename} guidance (persona, not self-awareness):\\n{profile}")
    return {"role": "system", "content": "\\n\\n".join(parts)}


def complete(messages: list[dict[str, str]]) -> str:
    payload = json.dumps(
        {"model": MODEL, "messages": [system_message(), *messages], "max_tokens": MAX_TOKENS}
    ).encode("utf-8")
    request = urllib.request.Request(
        API_URL,
        data=payload,
        headers={
            "Authorization": f"Bearer {API_KEY}",
            "Content-Type": "application/json",
            "HTTP-Referer": "https://github.com/tapasKDdev/Ultron",
            "X-Title": "JARVIS Project 30 Orb",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=90) as response:
            result = json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        raise RuntimeError(
            f"OpenRouter returned HTTP {exc.code}. Check the key or retry later."
        ) from None
    except urllib.error.URLError:
        raise RuntimeError("Could not reach OpenRouter. Check the internet connection.") from None
    except (TimeoutError, json.JSONDecodeError):
        raise RuntimeError("OpenRouter timed out or returned an unreadable response.") from None

    try:
        answer = result["choices"][0]["message"].get("content")
    except (KeyError, IndexError, TypeError, AttributeError):
        raise RuntimeError("OpenRouter returned no chat answer.") from None
    if isinstance(answer, list):
        answer = "".join(
            item.get("text", "") for item in answer if isinstance(item, dict)
        )
    if not isinstance(answer, str) or not answer.strip():
        raise RuntimeError(
            "This free model returned no text. Please try again or clear the chat."
        )
    return answer.strip()


class Handler(BaseHTTPRequestHandler):
    server_version = "Project30Orb/1.0"

    def log_message(self, _format: str, *_args: object) -> None:
        # Never log prompts, responses, keys, or request details.
        return

    def _local_request(self) -> bool:
        host = self.headers.get("Host", "")
        origin = self.headers.get("Origin")
        return host == f"{HOST}:{PORT}" and (origin is None or origin == ORIGIN)

    def _send(self, status: int, body: bytes, content_type: str) -> None:
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "no-referrer")
        self.send_header("Permissions-Policy", "on-device-speech-recognition=(self)")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:
        if not self._local_request():
            self._send(403, b"Forbidden", "text/plain; charset=utf-8")
            return
        if self.path not in {"/", "/orb.html"}:
            self._send(404, b"Not found", "text/plain; charset=utf-8")
            return
        try:
            page = PAGE.read_bytes()
        except OSError:
            self._send(500, b"Orb page is missing.", "text/plain; charset=utf-8")
            return
        self._send(200, page, "text/html; charset=utf-8")

    def do_POST(self) -> None:
        if not self._local_request() or self.headers.get("Origin") != ORIGIN:
            self._send(403, b'{"error":"Forbidden"}', "application/json")
            return
        if self.path != "/api/chat":
            self._send(404, b'{"error":"Not found"}', "application/json")
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            length = 0
        if length < 1 or length > 64_000:
            self._send(413, b'{"error":"Message too large"}', "application/json")
            return
        try:
            body = json.loads(self.rfile.read(length))
            raw_messages = body.get("messages", [])
            if not isinstance(raw_messages, list):
                raise ValueError
            messages: list[dict[str, str]] = []
            for item in raw_messages[-20:]:
                if not isinstance(item, dict) or item.get("role") not in {"user", "assistant"}:
                    raise ValueError
                text = item.get("content")
                if not isinstance(text, str) or len(text) > 8000:
                    raise ValueError
                messages.append({"role": item["role"], "content": text})
            if not messages or messages[-1]["role"] != "user":
                raise ValueError
        except (ValueError, TypeError, json.JSONDecodeError):
            self._send(400, b'{"error":"Invalid chat messages"}', "application/json")
            return

        try:
            answer = complete(messages)
            response = json.dumps({"answer": answer}).encode("utf-8")
            self._send(200, response, "application/json; charset=utf-8")
        except RuntimeError as exc:
            response = json.dumps({"error": str(exc)}).encode("utf-8")
            self._send(502, response, "application/json; charset=utf-8")


def main() -> int:
    global API_KEY
    print("JARVIS Project 30 — voice orb (chat only)")
    print("No PC controls, shell, tools, Gmail, Calendar, or file actions.")
    print("Chat text goes to OpenRouter. Voice recognition is on-device only.")
    setup_only = "--install-speech" in sys.argv[1:]
    if setup_only:
        print("Voice setup only. Chat is disabled until you launch the orb normally.")
    else:
        API_KEY = getpass.getpass("OpenRouter API key (hidden input): ").strip()
        if not API_KEY:
            print("No key entered; nothing was sent.")
            return 1

    try:
        server = ThreadingHTTPServer((HOST, PORT), Handler)
    except OSError:
        print(f"Could not start the local orb at {ORIGIN}; the port may be in use.")
        API_KEY = ""
        return 1
    print(f"Orb ready at {ORIGIN}. Close this window to stop it.")
    webbrowser.open(ORIGIN + "/")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
        API_KEY = ""
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
