# Arquitetura da Lumi

A Lumi é uma aplicação desktop **Python-first**. Python controla a janela, configurações, chamadas de API, banco SQLite, tarefas em segundo plano e reprodução de áudio. O painel 3D é um visualizador web embutido em PySide6 WebEngine, usando Three.js e three-vrm.

## Fluxo de execução

1. PySide6 abre a janela desktop e carrega a página local do personagem.
2. A página cria o personagem humanoide cúbico padrão.
3. Se houver um caminho salvo para um modelo importado, CharacterView envia o arquivo ao visualizador 3D.
4. ModelManager copia o modelo para a pasta local da Lumi; formatos com arquivos auxiliares mantêm a pasta e os caminhos relativos.
5. O visualizador escolhe um loader pelo formato, enquadra o objeto e inicia a primeira animação quando compatível.
6. O usuário envia uma mensagem pelo chat.
7. ChatService monta o prompt com personalidade, contexto personalizado, notas salvas, mensagens recentes e texto atual.
8. GroqClient chama a API compatível com Chat Completions da Groq em uma tarefa QThread, sem bloquear a interface.
9. O parser extrai a resposta e uma emoção semântica.
10. MemoryStore salva as mensagens concluídas no SQLite.
11. Se a voz estiver ligada, VoiceManager escolhe Piper, Fish Audio ou ElevenLabs.
12. Piper sintetiza localmente usando um modelo ONNX pt-BR; os provedores Fish Audio e ElevenLabs usam serviços externos.
13. QMediaPlayer reproduz o arquivo de áudio e o controlador sinaliza que a personagem está falando.

## Módulos principais

| Módulo | Responsabilidade |
| --- | --- |
| lumi/ui | Janela, chat, configurações e visualizador 3D. |
| lumi/character | Controlador do avatar e importação/armazenamento de modelos 3D. |
| lumi/ai | Cliente Groq e prompt/persona com contexto configurável. |
| lumi/services | Orquestração das respostas do chat. |
| lumi/memory | Histórico e notas persistentes em SQLite. |
| lumi/voice | Interface comum e implementações dos provedores TTS. |
| lumi/workers.py | Execução das chamadas de rede e síntese em segundo plano. |

## Importação de modelos

ModelManager aceita VRM, GLB, glTF, FBX, OBJ e STL. Os arquivos são copiados para models/ na pasta de dados da Lumi para não depender do local original.

glTF, FBX e OBJ são copiados junto com a pasta de origem para preservar buffers, materiais e texturas referenciados por caminhos relativos. Cada importação possui um limite de 512 MB. O visualizador ajusta escala e posição com base no volume 3D calculado e mantém o avatar anterior caso o novo arquivo falhe ao carregar.

Three.js fornece loaders específicos por formato. GLB/glTF é o caminho recomendado para modelos de uso em tempo real; o suporte a recursos varia de acordo com o formato e o arquivo.

## Contexto personalizado

O campo custom_context fica em settings.json e é adicionado ao prompt de sistema em cada resposta. O texto é limitado a 8.000 caracteres. As regras centrais da persona permanecem separadas do contexto configurável.

## Provedores de voz

- PiperProvider: voz local, gratuita e sem quota de API.
- FishAudioProvider: síntese por API Fish Audio.
- ElevenLabsProvider: síntese por API ElevenLabs.

Todos implementam TTSProvider e retornam o caminho de um arquivo de áudio. O cache aceita MP3 e WAV e mantém apenas os quatro arquivos anteriores mais recentes.

## Dados locais

No Windows, a Lumi usa normalmente %APPDATA%\Lumi; no Linux, ~/.config/Lumi:

- settings.json: preferências, contexto e modelo selecionado.
- .env: chaves de API.
- memory.sqlite3: histórico e notas salvas.
- audio-cache/: arquivos temporários.
- voices/piper/: modelos de voz baixados.
- models/: modelos 3D importados.
