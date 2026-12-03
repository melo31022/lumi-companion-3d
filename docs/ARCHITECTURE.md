# Arquitetura da Lumi

A Lumi é uma aplicação desktop **Python-first**. Python controla a janela, configurações, chamadas de API, banco SQLite, tarefas em segundo plano e reprodução de áudio. O painel 3D é um visualizador web embutido em PySide6 WebEngine, usando Three.js e three-vrm.

## Fluxo de execução

1. PySide6 abre a janela desktop e carrega a página local do personagem.
2. A página cria um personagem humanoide cúbico procedural, com corpo completo e animações leves.
3. Se existir um VRM personalizado na pasta de dados, o visualizador tenta carregar o VRM no lugar do personagem procedural.
4. O usuário envia uma mensagem pelo chat.
5. `ChatService` monta o prompt de personalidade com as notas salvas, mensagens recentes e texto atual.
6. `GroqClient` chama a API compatível com Chat Completions da Groq em uma tarefa `QThread`, sem bloquear a interface.
7. O parser extrai a resposta e uma emoção semântica.
8. `MemoryStore` salva as mensagens concluídas no SQLite.
9. Se a voz estiver ligada, `VoiceManager` escolhe Piper, Fish Audio ou ElevenLabs.
10. Piper sintetiza localmente usando um modelo ONNX pt-BR; os provedores Fish Audio e ElevenLabs usam serviços externos.
11. `QMediaPlayer` reproduz o arquivo de áudio e o controlador sinaliza que a personagem está falando.

## Módulos principais

| Módulo | Responsabilidade |
| --- | --- |
| `lumi/ui` | Janela, chat, configurações e visualizador 3D. |
| `lumi/character` | API Python comum para controlar emoções e estado de fala. |
| `lumi/ai` | Cliente Groq e prompt/persona da Lumi. |
| `lumi/services` | Orquestração das respostas do chat. |
| `lumi/memory` | Histórico de conversa e notas persistentes em SQLite. |
| `lumi/voice` | Interface comum e implementações dos provedores TTS. |
| `lumi/workers.py` | Execução das chamadas de rede e síntese em segundo plano. |

## Provedores de voz

- `PiperProvider`: voz local, gratuita e sem quota de API. Baixa uma voz pt-BR na primeira utilização e reutiliza o modelo local nas próximas sínteses.
- `FishAudioProvider`: síntese por API Fish Audio.
- `ElevenLabsProvider`: síntese por API ElevenLabs.

Todos implementam `TTSProvider` e retornam o caminho de um arquivo de áudio. O cache aceita MP3 e WAV e mantém apenas os quatro arquivos anteriores mais recentes.

## Dados locais

No Windows, a Lumi usa normalmente `%APPDATA%\Lumi`; no Linux, `~/.config/Lumi`:

- `settings.json`: preferências.
- `.env`: chaves de API.
- `memory.sqlite3`: histórico e notas salvas.
- `audio-cache/`: arquivos temporários.
- `voices/piper/`: modelos de voz baixados.
- `characters/custom/`: modelo VRM pessoal.
