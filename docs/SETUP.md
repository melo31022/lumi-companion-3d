# Setup on Windows

## Python version

Install Python **3.11.9 or newer** for your Windows architecture. The application is Python-first and relies on PySide6 wheels for the desktop UI.

## Installation

Open PowerShell in the extracted source folder:

~~~powershell
py -3.11 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
python -m lumi
~~~

If PowerShell blocks activation, run the environment's Python directly:

~~~powershell
.\.venv\Scripts\python.exe -m pip install -e ".[dev]"
.\.venv\Scripts\python.exe -m lumi
~~~

## API setup

In Lumi, open Configurações and enter the API keys. Do not paste real keys into source files, issues, pull requests or screenshots. The keys are saved locally in the user's Lumi data directory.

The Groq model name must match a model currently enabled for your account. The initial default is openai/gpt-oss-120b.

## VRM setup

Place your own compatible character model at lumi/assets/characters/custom/character.vrm and restart Lumi. Large or complex avatars may reduce performance on low-memory devices; use an optimized model and textures.
