# Project 30 safe chat starter

This is the first, chat-only setup path for the Ultron fork. It uses Python's
standard library and OpenRouter's `openrouter/free` router. It does not install
the full Ultron desktop app or enable tools, microphone access, PC control,
Gmail, or Calendar.

## Requirements

- Windows 10/11
- Python 3.11–3.13 available as `py -3.12` (Python 3.12 is recommended)

No packages need to be installed for this starter.

## Start

Open PowerShell in this repository folder and run:

```powershell
py -3.12 .\project30-chat.py
```

Or double-click `Start Project30 Chat.cmd`.

When prompted, paste your OpenRouter key into the terminal. The input is hidden.
The key is held in memory only until you quit; the script does not write it to a
file. Do not paste the key into ChatGPT or commit it to GitHub.

Type `/reset` to clear the conversation or `/exit` to quit. The conversation
is kept in memory only and disappears when the program closes.

## OpenRouter

Create a key from your OpenRouter account's API Keys page. The starter uses the
`openrouter/free` model route, which chooses among available free chat models.
Free availability and limits can change. If the route is rate-limited, wait and
try again later. Requests go to OpenRouter and are routed to a model provider;
avoid sending passwords, API keys, private work, or other sensitive content.

## Scope

This is a safe first milestone for text chat. It does not provide wake-word
voice, a floating orb, screen reading, file access, web browsing, PC actions,
Gmail, or Calendar. Those features need separate security review and explicit
opt-in before they are added.
