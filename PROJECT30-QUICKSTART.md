# Project 30 safe setup

## Install local voice input\n\nRun `Start Project30 Voice Setup.cmd`, then click **Install on-device English speech pack** in the browser. The app will require on-device recognition and will not fall back to remote transcription.\n\n## Start the voice orb

Double-click `Start Project30 Orb.cmd`. It asks for your OpenRouter API key with hidden input, then opens the orb in your browser. The key and chat stay in memory only and are erased when the server exits.

The orb has click-to-talk microphone input. It requires a browser with on-device speech recognition support and an installed English speech pack. It never falls back to remote speech recognition. If local speech is unavailable, type into the chat box.

Chat text is sent to OpenRouter's `openrouter/free` route. Avoid secrets and sensitive content.

The assistant is chat-only. It has no PC controls, shell, file tools, Gmail, or Calendar. `AGENTS.md` defines its project profile and behavior guidance; it does not make the model self-aware or train it on project files.

## Terminal chat

Double-click `Start Project30 Chat.cmd` for the text-only version.
