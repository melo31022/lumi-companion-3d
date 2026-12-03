# Setup on Windows

## Easiest method

1. Download the repository ZIP and extract it.
2. Open the extracted folder.
3. Double-click INICIAR_LUMI.bat.
4. The first run creates a .venv folder, installs the dependencies and opens the app. Later runs reuse the environment and check the installed package.

The launcher requires Python 3.11.9 or newer and internet access. If Python is installed but the launcher says it cannot find it, make sure the Python installation's PATH option is enabled.

## Manual method

~~~powershell
python -m venv .venv
.venv\Scripts\python.exe -m pip install --upgrade pip
.venv\Scripts\python.exe -m pip install -e .
.venv\Scripts\python.exe -m lumi
~~~

## API setup

In Lumi, open Configurações and enter the API keys. Do not paste real keys into source files, issues, pull requests or screenshots. The keys are saved locally in the user's Lumi data directory.

The Groq model name must match a model currently enabled for your account. The initial default is openai/gpt-oss-120b.

## VRM setup

Place your own compatible character model at lumi/assets/characters/custom/character.vrm and restart Lumi. Large or complex avatars may reduce performance on low-memory devices; use an optimized model and textures.

## If the launcher stops

The launcher leaves its terminal open when it reports an error. Take a screenshot of the full message and share it when asking for help. Do not paste API keys in screenshots.
