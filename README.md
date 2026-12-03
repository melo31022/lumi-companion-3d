# Lumi — AI Companion 3D

Lumi is a Python desktop AI companion with an anime-inspired 3D avatar, text chat, expressive text-to-speech, persistent memory, and replaceable VRM characters.

## Requirements

- Python **3.11.9 or newer**
- Windows 10/11 (Windows ARM64 is a target), or another platform supported by PySide6
- Internet access for the initial Three.js / VRM modules and cloud AI/TTS providers

## Run from source

~~~powershell
py -3.11 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
python -m lumi
~~~

If the py launcher is unavailable, use the full path to your Python 3.11.9+ executable.

## Configure services

Open **Settings** in Lumi and enter your Groq API key. Select a Groq model available to your account. The default is **openai/gpt-oss-120b**.

For speech, select a TTS provider and add that provider's API key and voice ID. Text chat works without a TTS key. Keys are stored in the per-user Lumi data folder, not in the repository.

## 3D character

Lumi creates a lightweight procedural test avatar automatically. To use your own compatible VRM character, place it at:

**lumi/assets/characters/custom/character.vrm**

Restart Lumi. The shared character controller keeps the chat, emotion, and speaking interfaces independent of the selected model. See the Character Models guide.

## Project stages

See docs/BRANCHES.md. Each stage branch represents an incremental implementation milestone.

## Source-only releases

Lumi is distributed as source code. Releases do not attach executable installers or bundled binaries. GitHub provides the automatically generated **Source code (zip)** archive for each published release.

## Notes

- The 3D viewport loads pinned Three.js and three-vrm modules from jsDelivr. Internet access is required for those modules unless they are later vendored locally.
- API usage may incur costs or be subject to provider limits.
- The procedural avatar is a functional development stand-in, not a finished anime character model.
