# Instalação e configuração

## Aplicativo portátil

Baixe o pacote correspondente na página de [Releases](https://github.com/melo31022/lumi-companion-3d/releases/latest).

- **Windows:** `Lumi-Windows-x64.zip`
- **Linux x64:** `Lumi-Linux-x64.tar.gz`

Os pacotes incluem Python, PySide6, Qt WebEngine e Piper. Não é necessário instalar Python.

### Windows

1. Extraia o ZIP inteiro.
2. Abra a pasta `Lumi`.
3. Dê dois cliques em `Lumi.exe` ou `INICIAR_LUMI.bat`.

Em Windows 11 ARM64, o pacote x64 depende da emulação do sistema. Não é um executável ARM nativo.

### Linux x64

1. Extraia o TAR.GZ.
2. Abra a pasta Lumi.
3. Execute `./INICIAR_LUMI.sh`.

## Primeira configuração

Abra **Configurações** dentro da Lumi.

### Groq

1. Cole sua Groq API Key.
2. Confira o campo Modelo Groq.
3. Salve.

O modelo inicial é `openai/gpt-oss-120b`. Você pode informar outro identificador disponível para sua conta.

### Voz local gratuita (Piper)

Piper é o provedor padrão:

- Não precisa de API Key.
- Não usa requisições de uma API remota, portanto não tem limite de RPM do provedor.
- Na primeira fala, baixa o modelo de voz selecionado (aproximadamente 63 MB).
- O modelo fica salvo em `voices/piper` dentro da pasta de dados da Lumi.
- Depois do download, a síntese acontece localmente.

No seletor, escolha uma voz pt-BR: Faber, Cadu ou Jeff. O desempenho depende do processador; em máquinas de entrada, a geração pode demorar alguns segundos.

### Fish Audio e ElevenLabs

São alternativas online. Selecione o provedor, informe a API Key e o Voice ID quando solicitado. Custos e limites são definidos por cada serviço e pela conta.

A Lumi gera voz de saída. Ela não recebe áudio pelo microfone nesta versão.

## Personagem 3D

A Lumi inicia com um personagem humanoide cúbico criado proceduralmente. Para usar um modelo VRM próprio, coloque um arquivo compatível em:

**Windows:** `%APPDATA%\Lumi\characters\custom\character.vrm`

**Linux:** `~/.config/Lumi\characters\custom\character.vrm`

Crie as pastas se necessário e reinicie o aplicativo. Use somente modelos que você tenha permissão para utilizar.

## Código-fonte no Windows

Requer Python 3.11.9 ou superior e internet na primeira instalação.

1. Baixe o [ZIP da branch main](https://github.com/melo31022/lumi-companion-3d/archive/refs/heads/main.zip).
2. Extraia o ZIP.
3. Abra a pasta extraída.
4. Dê dois cliques em `INICIAR_LUMI.bat`.

O inicializador cria o ambiente virtual e instala as dependências.

## Instalação manual

No PowerShell, dentro da pasta do projeto:

~~~powershell
python -m venv .venv
.venv\Scripts\python.exe -m pip install --upgrade pip
.venv\Scripts\python.exe -m pip install -e ".[dev]"
.venv\Scripts\python.exe -m lumi
~~~

## Dados locais

No Windows, a Lumi usa normalmente `%APPDATA%\Lumi`. No Linux, usa `~/.config/Lumi`. A pasta contém configurações, chaves de API, banco SQLite, áudio temporário, vozes Piper baixadas e o modelo VRM pessoal. Não compartilhe o arquivo `.env`.
