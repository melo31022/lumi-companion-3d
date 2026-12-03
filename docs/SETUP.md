# Instalação e configuração

## Opção A — Baixar o aplicativo portátil

Abra a página de [Releases](https://github.com/melo31022/lumi-companion-3d/releases/latest) e baixe o arquivo correspondente:

- Lumi-Windows-x64.zip: Windows 10/11 x64.
- Lumi-Linux-x64.tar.gz: Linux x64 com glibc 2.34 ou superior.
- Lumi-Linux-ARM64.tar.gz: Linux ARM64 com glibc 2.39 ou superior.

Os pacotes incluem o interpretador Python e as dependências. Não é necessário instalar Python.

### Windows

1. Extraia o ZIP.
2. Abra a pasta Lumi extraída.
3. Dê dois cliques em INICIAR_LUMI.bat ou Lumi.exe.

Em Windows 11 ARM64, use o pacote Windows x64. O Windows 11 ARM executa aplicativos x64 por emulação. Não é uma compilação ARM nativa e pode apresentar desempenho inferior. Windows 10 ARM não oferece emulação x64.

### Linux

1. Extraia o TAR.GZ.
2. Abra a pasta Lumi.
3. Execute INICIAR_LUMI.sh.

O Linux pode precisar de bibliotecas gráficas e de áudio fornecidas pela distribuição. Se o aplicativo não abrir, veja Solução de problemas.

## Opção B — Código-fonte no Windows

Use esta opção se deseja executar ou modificar o código Python.

1. Baixe o [ZIP da branch main](https://github.com/melo31022/lumi-companion-3d/archive/refs/heads/main.zip).
2. Extraia o arquivo.
3. Abra a pasta extraída.
4. Dê dois cliques em INICIAR_LUMI.bat.

Esse método requer Python 3.11.9 ou superior e conexão com a internet. O inicializador cria o ambiente virtual e instala as dependências.

## Configurar a Groq

1. Abra Configurações na Lumi.
2. Cole sua Groq API Key.
3. Confira o campo Modelo Groq.
4. Salve.

O modelo inicial é openai/gpt-oss-120b. Você pode informar outro identificador disponível na sua conta Groq.

## Configurar a voz

A voz é opcional. O chat por texto funciona sem provedor TTS.

1. Em Configurações, selecione Fish Audio ou ElevenLabs.
2. Informe a API Key do provedor escolhido.
3. Informe o Voice ID quando necessário.
4. Salve e deixe o botão Voz ligado.

Para ElevenLabs, o Voice ID é necessário. No Fish Audio, ele pode ficar vazio quando sua configuração permitir uma voz padrão.

## Colocar um modelo 3D próprio

A personagem de teste é criada automaticamente. Para usar um modelo seu, coloque um arquivo VRM compatível em:

Windows: %APPDATA%\Lumi\characters\custom\character.vrm

Linux: ~/.config/Lumi/characters/custom/character.vrm

Crie as pastas se necessário e reinicie a Lumi. Consulte Modelos de personagem.

## Instalação manual do código-fonte

Se preferir, execute estes comandos no PowerShell dentro da pasta do projeto:

~~~powershell
python -m venv .venv
.venv\Scripts\python.exe -m pip install --upgrade pip
.venv\Scripts\python.exe -m pip install -e ".[dev]"
.venv\Scripts\python.exe -m lumi
~~~

## Onde ficam os dados

No Windows, a Lumi usa normalmente %APPDATA%\Lumi. No Linux, usa normalmente ~/.config/Lumi. A pasta contém configurações, chaves de API, banco SQLite, áudio temporário e o modelo VRM pessoal. Não compartilhe o arquivo .env.
