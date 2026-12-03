# Architecture

Lumi is Python-first. Python owns the desktop window, settings, API calls, SQLite storage, workers and audio playback. The 3D canvas is embedded in a PySide6 WebEngine view because Three.js and three-vrm provide the VRM rendering ecosystem.

## Runtime flow

1. PySide6 starts the desktop shell and embeds the local character page.
2. The page creates a procedural avatar. If a custom VRM exists, the shared character view asks the renderer to load it.
3. ChatService combines the persona prompt, explicit saved notes, recent messages and the current user message.
4. GroqClient calls the OpenAI-compatible Groq Chat Completions endpoint in a background QThread worker.
5. The response parser extracts visible text and a semantic emotion.
6. MemoryStore saves successful user/assistant turns in SQLite.
7. If voice is enabled, VoiceManager selects the configured provider, creates an audio file and QMediaPlayer plays it.
8. CharacterController sends emotion and speaking state to the 3D renderer.

## Provider boundaries

- GroqClient: language-model requests only.
- TTSProvider: common interface for voice services.
- FishAudioProvider and ElevenLabsProvider: provider-specific HTTP requests.
- MemoryStore: conversation history and user-approved memory notes.
- CharacterController: stable Python API independent of procedural or VRM rendering.

This separation allows providers and character models to be swapped without rewriting the rest of the app.

## Local data

The app stores settings, API keys, SQLite data and generated audio in the user's Lumi application-data directory. These files are not part of the source release.
