# Instalação e configuração

## Aplicativo portátil

Baixe o pacote correspondente na página de Releases.

- **Windows:** Lumi-Windows-x64.zip
- **Linux x64:** Lumi-Linux-x64.tar.gz

Os pacotes incluem Python, PySide6, Qt WebEngine e Piper. Não é necessário instalar Python.

### Windows

1. Extraia o ZIP inteiro.
2. Abra a pasta Lumi.
3. Dê dois cliques em Lumi.exe ou INICIAR_LUMI.bat.

Em Windows 11 ARM64, o pacote x64 depende da emulação do sistema. Não é um executável ARM nativo.

### Linux x64

1. Extraia o TAR.GZ.
2. Abra a pasta Lumi.
3. Execute ./INICIAR_LUMI.sh.

## Primeira configuração

Abra **Configurações** dentro da Lumi.

### Groq

1. Cole sua Groq API Key.
2. Confira o campo Modelo Groq.
3. Salve.

O modelo inicial é openai/gpt-oss-120b. Você pode informar outro identificador disponível para sua conta.

### Contexto personalizado da IA

No campo **Contexto personalizado da IA**, escreva as preferências que devem acompanhar as conversas, por exemplo:

- Personalidade e maneira de falar da Lumi.
- Assuntos de que a personagem gosta.
- Cenário ou informações ficcionais que ajudam a manter continuidade.
- Preferências de estilo (respostas curtas, humor leve, explicações detalhadas etc.).

O texto é salvo no settings.json local e incluído no prompt de sistema em cada conversa. O limite é de 8.000 caracteres. Não coloque chaves de API, senhas ou dados sigilosos nesse campo.

### Importar modelo 3D

Clique em **Trocar modelo** no painel principal ou acesse Configurações → Personagem 3D → Importar modelo 3D.

São aceitos VRM, GLB, glTF, FBX, OBJ e STL. A Lumi copia os modelos para a pasta de dados local e lembra o último modelo escolhido.

Para glTF, FBX e OBJ, ela copia a pasta de origem para preservar caminhos relativos de texturas e materiais. Mantenha esses arquivos auxiliares junto do modelo antes de importar. O limite é 512 MB por importação.

Clique em **Usar personagem padrão** para voltar ao avatar cúbico. A Lumi não converte formatos; exporte arquivos de outros tipos para GLB/glTF antes de importar.

### Voz local gratuita (Piper)

Piper é o provedor padrão:

- Não precisa de API Key.
- Não usa requisições de uma API remota, portanto não tem limite de RPM do provedor.
- Na primeira fala, baixa o modelo de voz selecionado (aproximadamente 63 MB).
- O modelo fica salvo em voices/piper dentro da pasta de dados da Lumi.
- Depois do download, a síntese acontece localmente.

No seletor, escolha uma voz pt-BR: Faber, Cadu ou Jeff. O desempenho depende do processador; em máquinas de entrada, a geração pode demorar alguns segundos.

### Fish Audio e ElevenLabs

São alternativas online. Selecione o provedor, informe a API Key e o Voice ID quando solicitado. Custos e limites são definidos por cada serviço e pela conta.

A Lumi gera voz de saída. Ela não recebe áudio pelo microfone nesta versão.

## Código-fonte no Windows

Requer Python 3.11.9 ou superior e internet na primeira instalação.

1. Baixe o ZIP da branch main.
2. Extraia o ZIP.
3. Abra a pasta extraída.
4. Dê dois cliques em INICIAR_LUMI.bat.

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

No Windows, a Lumi usa normalmente %APPDATA%\Lumi. No Linux, usa ~/.config/Lumi. A pasta contém configurações, chaves de API, banco SQLite, áudio temporário, vozes Piper baixadas e modelos 3D importados (models/). Não compartilhe o arquivo .env.
