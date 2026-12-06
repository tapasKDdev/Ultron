#!/usr/bin/env python3
"""Project 30 safe starter: terminal chat through OpenRouter's free-model router.

This program has no tools, shell access, file access, desktop control, email, or
calendar integration. The API key is requested without echo and kept in memory
only for this process. Chat history is also kept in memory only.
"""

from __future__ import annotations

import getpass
import json
import urllib.error
import urllib.request

API_URL = "https://openrouter.ai/api/v1/chat/completions"
MODEL = "openrouter/free"
MAX_TOKENS = 1000
SYSTEM_MESSAGE = {
    "role": "system",
    "content": (
        "You are Ultron, a helpful chat-only assistant. You have no shell, tools, "
        "computer access, or ability to create files. Never claim that you opened "
        "a shell, project, app, or file. When asked to write code, provide complete "
        "code inline in your reply. If the user asks for multiple examples, label "
        "each one and provide each complete example. Be concise and helpful."
    ),
}


def ask(messages: list[dict[str, str]], api_key: str) -> str:
    payload = json.dumps(
        {"model": MODEL, "messages": messages, "max_tokens": MAX_TOKENS}
    ).encode("utf-8")
    request = urllib.request.Request(
        API_URL,
        data=payload,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "HTTP-Referer": "https://github.com/tapasKDdev/Ultron",
            "X-Title": "JARVIS Project 30",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=90) as response:
            result = json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        # Do not print the response body; it may include request details.
        raise RuntimeError(
            f"OpenRouter returned HTTP {exc.code}. Check the key or wait and retry."
        ) from None
    except urllib.error.URLError as exc:
        raise RuntimeError(f"Could not reach OpenRouter: {exc.reason}") from None
    except (TimeoutError, json.JSONDecodeError):
        raise RuntimeError(
            "OpenRouter timed out or returned an unreadable response."
        ) from None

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
            "This free model returned no text. Try again, or use /reset if it repeats."
        )
    return answer.strip()


def main() -> int:
    print("JARVIS Project 30 — safe chat starter")
    print("Chat only: no PC controls, tools, Gmail, or Calendar.")
    print("Messages go to OpenRouter and a selected model provider. Avoid secrets.")
    print("Type /reset to clear this chat, or /exit to quit.\n")

    api_key = getpass.getpass("OpenRouter API key (hidden input): ").strip()
    if not api_key:
        print("No key entered; nothing was sent.")
        return 1

    messages: list[dict[str, str]] = [SYSTEM_MESSAGE]
    while True:
        try:
            prompt = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nBye.")
            return 0
        if not prompt:
            continue
        if prompt.lower() in {"/exit", "/quit"}:
            print("Bye.")
            return 0
        if prompt.lower() == "/reset":
            messages = [SYSTEM_MESSAGE]
            print("Chat cleared.\n")
            continue

        messages.append({"role": "user", "content": prompt})
        try:
            answer = ask(messages, api_key)
        except RuntimeError as exc:
            messages.pop()
            print(f"Error: {exc}\n")
            continue
        messages.append({"role": "assistant", "content": answer})
        print(f"Ultron: {answer}\n")


if __name__ == "__main__":
    raise SystemExit(main())
