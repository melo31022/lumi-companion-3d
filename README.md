# Lumi — AI Companion 3D

**Lumi** is a Python desktop AI companion with an anime-inspired 3D avatar, natural text chat, expressive speech, persistent memory, and support for replaceable VRM character models.

## Version 1.0.0 scope

- Python desktop application (Python **3.11.9 or newer**)
- PySide6 interface for Windows, with Windows ARM64 as a target
- Procedural half-body avatar generated automatically for testing
- Optional user-provided VRM character at a fixed path
- Groq Chat Completions integration (default model: openai/gpt-oss-120b)
- SQLite conversation history and explicit long-term notes
- Interchangeable Fish Audio and ElevenLabs TTS providers
- Voice on/off control and basic speaking animation
- Portuguese, English and Spanish reply settings, plus automatic language matching

## Requirements

- Python 3.11.9+
- Internet access for the pinned Three.js / three-vrm modules and selected cloud APIs
- A Groq API key for AI conversation
- A Fish Audio or ElevenLabs API key and voice configuration for speech output

## Install and run

~~~powershell
py -3.11 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
python -m lumi
~~~

If the py launcher is unavailable, run the same commands using the full path to Python 3.11.9 or newer.

## First launch

1. Open **Configurações**.
2. Paste your Groq API key and confirm the model ID available to your account.
3. Select Fish Audio or ElevenLabs.
4. Add the selected provider's API key. For ElevenLabs, also provide the Voice ID. Fish Audio's Voice ID is optional if the provider account/model supports a default voice.
5. Save and send a message. Voice can be switched on or off in the main window.

Keys are stored under the current user's application-data directory in a local .env file. They are not written into the source repository.

## Character model

Lumi generates a simple procedural 3D test character if no custom VRM is present. To replace it, put a compatible model at:

**lumi/assets/characters/custom/character.vrm**

Restart the application. Read docs/CHARACTER_MODELS.md before adding a model. Lumi does not redistribute third-party avatars.

## Memory commands

- **/remember text** — explicitly save a note for future chats.
- **/memories** — list saved notes.
- **/clear** — clear conversation history without deleting saved notes.

## Development stages

The work is divided into cumulative stage branches. See docs/BRANCHES.md.

## Source-only releases

The project is released as source code only. The release workflow does not attach executables, installers or bundled binaries. GitHub automatically provides the Source code (zip) archive for a published release. GitHub also generates its standard tar.gz source archive.

## Limitations

- The generated avatar is a basic procedural stand-in, not a production anime model.
- Lip sync is approximate: it animates the mouth while audio plays, rather than matching phonemes.
- The browser-based 3D viewport loads pinned Three.js modules from jsDelivr, so internet access is required for the renderer on first launch.
- Voice quality, language support, availability and charges depend on the selected TTS provider, voice and account plan.
