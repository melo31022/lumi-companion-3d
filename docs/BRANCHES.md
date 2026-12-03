# Development branches

The repository is built in small, reviewable stages. Branches are cumulative: each stage starts from the previous stage.

| Branch | Scope |
| --- | --- |
| stage/01-foundation | Python 3.11.9+ package, PySide6 shell, settings and local secret storage |
| stage/02-character-ui | Desktop chat layout, procedural 3D avatar and VRM-ready character viewport |
| stage/03-groq-memory | Groq chat provider, SQLite conversation history and explicit memory |
| stage/04-voice | Interchangeable Fish Audio / ElevenLabs TTS providers and audio playback |
| stage/05-release-tests | Tests, CI, documentation and source-only release workflow |

main is the stable branch. Each stage branch is retained so that the implementation can be inspected at the milestone where that feature was added.

## Working on a stage

~~~bash
git switch stage/03-groq-memory
~~~

Do not commit API keys, .env files, database files, audio files or downloaded VRM models. The repository intentionally contains no private character assets.
