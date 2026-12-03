# Instalação e configuração no Windows

## Método recomendado: iniciar com dois cliques

1. Baixe o [ZIP da branch main](https://github.com/melo31022/lumi-companion-3d/archive/refs/heads/main.zip).
2. Extraia o arquivo ZIP.
3. Abra a pasta extraída \`lumi-companion-3d-main\`.
4. Dê dois cliques em \`INICIAR_LUMI.bat\`.
5. Aguarde a instalação inicial terminar e a janela da Lumi abrir.

O inicializador cria a pasta \`.venv\`, instala o projeto e abre o aplicativo. Nas próximas vezes, basta executar o mesmo arquivo novamente.

### Pré-requisitos

- Python 3.11.9 ou superior.
- O comando \`python\` precisa funcionar no Windows.
- Internet para instalar as dependências, carregar o visualizador 3D e acessar os serviços online.

Se o inicializador disser que Python não foi encontrado, veja [Solução de problemas](TROUBLESHOOTING.md).

## Configurar a Groq

1. Abra **Configurações** na Lumi.
2. Cole sua Groq API Key.
3. Confira o campo **Modelo Groq**.
4. Salve.

O modelo inicial é \`openai/gpt-oss-120b\`, mas você pode informar outro identificador que esteja disponível na sua conta Groq.

## Configurar a voz

A voz é opcional. O chat por texto funciona sem provedor TTS.

1. Em **Configurações**, selecione Fish Audio ou ElevenLabs.
2. Informe a API Key do provedor escolhido.
3. Informe o Voice ID quando necessário.
4. Salve e deixe o botão **Voz** ligado.

Para ElevenLabs, o Voice ID é necessário. No Fish Audio, o campo Voice ID pode ser deixado vazio quando sua configuração/provedor permitir uma voz padrão.

Se a voz não estiver configurada, desligue **Voz** na janela principal para continuar usando somente texto.

## Colocar um modelo 3D próprio

A Lumi cria um personagem provisório automaticamente. Para usar um modelo seu, coloque um arquivo VRM compatível em:

\`\`\`text
lumi/assets/characters/custom/character.vrm
\`\`\`

Feche e abra a Lumi novamente. Consulte [Modelos de personagem](CHARACTER_MODELS.md).

## Instalação manual (opcional)

Só use estes comandos se preferir não executar o arquivo BAT:

~~~powershell
python -m venv .venv
.venv\Scripts\python.exe -m pip install --upgrade pip
.venv\Scripts\python.exe -m pip install -e ".[dev]"
.venv\Scripts\python.exe -m lumi
~~~

## Onde ficam os dados

No Windows, a Lumi usa normalmente a pasta \`%APPDATA%\\Lumi\`. Ela contém configurações, chaves de API, banco SQLite e áudio temporário. Não compartilhe o arquivo \`.env\`.

As notas salvas podem ser consultadas no chat com \`/memories\`. O comando \`/clear\` apaga o histórico de conversas, mas mantém essas notas.
