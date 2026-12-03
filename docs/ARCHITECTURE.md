# Arquitetura da Lumi

A Lumi é uma aplicação desktop **Python-first**. Python controla a janela, configurações, chamadas de API, banco SQLite, tarefas em segundo plano e reprodução de áudio. O painel 3D é um visualizador web embutido em PySide6 WebEngine, usando Three.js e three-vrm.

## Fluxo de execução

1. PySide6 abre a janela desktop e carrega a página local do personagem.
2. A página cria um avatar procedural provisório.
3. Se existir \`lumi/assets/characters/custom/character.vrm\`, o visualizador tenta carregar o VRM no lugar do avatar provisório.
4. O usuário envia uma mensagem pelo chat.
5. \`ChatService\` monta o prompt de personalidade com as notas salvas, as mensagens recentes e o texto atual.
6. \`GroqClient\` chama a API compatível com Chat Completions da Groq em uma tarefa \`QThread\`, sem bloquear a interface.
7. O parser extrai a resposta e uma emoção semântica.
8. \`MemoryStore\` salva as mensagens concluídas no SQLite.
9. Se a voz estiver ligada, \`VoiceManager\` escolhe Fish Audio ou ElevenLabs e gera um arquivo de áudio.
10. \`QMediaPlayer\` reproduz o áudio, e o controlador sinaliza que a personagem está falando.

## Módulos principais

| Módulo | Responsabilidade |
| --- | --- |
| \`lumi/ui\` | Janela, chat, configurações e visualizador 3D. |
| \`lumi/character\` | API Python comum para controlar emoções e estado de fala. |
| \`lumi/ai\` | Cliente Groq e prompt/persona da Lumi. |
| \`lumi/services\` | Orquestração das respostas do chat. |
| \`lumi/memory\` | Histórico de conversa e notas persistentes em SQLite. |
| \`lumi/voice\` | Interface comum e implementações dos provedores TTS. |
| \`lumi/workers.py\` | Execução das chamadas de rede em segundo plano. |

## Limites entre provedores

- \`GroqClient\` cuida somente das respostas da IA.
- \`TTSProvider\` define a interface comum dos serviços de voz.
- \`FishAudioProvider\` e \`ElevenLabsProvider\` fazem as chamadas específicas de cada serviço.
- \`MemoryStore\` mantém histórico e notas salvas explicitamente.
- \`CharacterController\` é a interface Python que separa o restante do aplicativo do tipo de modelo 3D.

Essa separação permite trocar o modelo de linguagem, o provedor de voz ou o avatar sem reescrever toda a aplicação.

## Dados locais

No Windows, a Lumi usa normalmente \`%APPDATA%\\Lumi\` para armazenar:

- \`settings.json\`: preferências do aplicativo.
- \`.env\`: chaves de API.
- \`memory.sqlite3\`: histórico e notas salvas.
- \`audio-cache/\`: arquivos de áudio temporários.

Esses dados não fazem parte do repositório nem dos arquivos-fonte do release.
