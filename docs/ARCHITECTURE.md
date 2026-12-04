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
9. O parser extrai a resposta, a emoção e um comando corporal estruturado; behavior.py valida nomes, intensidade e duração antes de encaminhar a ação.
10. CharacterController envia o comando validado ao visualizador Three.js, que interpola movimentos aditivos localmente por um período limitado.
11. MemoryStore salva as mensagens concluídas no SQLite.
12. Se a voz estiver ligada, VoiceManager escolhe Piper, Fish Audio ou ElevenLabs.
13. Piper sintetiza localmente usando um modelo ONNX pt-BR; os provedores Fish Audio e ElevenLabs usam serviços externos.
14. QMediaPlayer reproduz o arquivo de áudio e o controlador sinaliza que a personagem está falando.
15. Quando a autonomia está ativada, QTimer observa a janela. Após o intervalo configurado sem atividade e com um modelo carregado, um worker separado solicita à Groq uma única ação corporal não verbal. Não há chamadas por quadro de animação.

## Módulos principais

| Módulo | Responsabilidade |
| --- | --- |
| lumi/ui | Janela, chat, configurações e visualizador 3D. |
| lumi/character | Controlador do avatar, validação de comandos corporais e importação/armazenamento de modelos 3D. |
| lumi/ai | Cliente Groq e prompt/persona com contexto configurável. |
| lumi/services | Orquestração das respostas do chat e decisões não verbais durante períodos ociosos. |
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


## Motor de comportamento

A resposta normal da IA inclui um objeto behavior com olhar, ação da cabeça, gesto, postura, intensidade e duração. O módulo lumi/character/behavior.py funciona como fronteira de validação: valores desconhecidos são descartados, intensidade é limitada a 0–1 e duração a 1–8 segundos. O controlador envia somente esse objeto normalizado ao JavaScript.

O visualizador Three.js aplica offsets aditivos aos ossos detectados e faz fade-in/fade-out localmente. A camada funciona junto da animação procedural e pode ser sobreposta a clipes incorporados quando o modelo expõe os ossos usados pelo gesto. A detecção é baseada em nomes comuns; modelos com rigs personalizados podem não responder a todos os comandos.

A autonomia ociosa usa um QTimer de baixa frequência e um worker de rede independente. Ela só solicita uma ação quando a opção está ativa, existe um modelo importado e a janela está visível e sem atividade. O intervalo padrão é 45 segundos; desativar a opção elimina essas chamadas adicionais. Nenhuma requisição é feita por quadro de animação.


## Arquitetura 2.0.0

O visualizador separa o motor corporal (`character_motion.js`) do motor facial (`facial_engine.js`). Ambos aplicam offsets locais à pose do personagem. Antes de o AnimationMixer avançar, os offsets do quadro anterior são removidos por quaternion inverso; depois da atualização do clipe, os novos offsets são compostos. Isso permite movimento procedural aditivo com clipes incorporados sem acumular rotação continuamente.

O motor corporal obtém ossos VRM por meio do mapeamento humanoide e usa padrões normalizados para rigs GLB/glTF/FBX. O sistema informa capacidades detectadas e simplesmente omite movimentos para ossos ausentes. A busca por nomes não é retargeting universal; rigs proprietários ou com nomenclatura incomum podem exigir uma calibração futura.

O motor facial controla expressões VRM e morph targets conhecidos, piscadas variáveis e direção dos olhos baseada no ponteiro do mouse dentro do canvas. Não há webcam, reconhecimento facial ou rastreamento ocular físico do usuário.

A autonomia local agenda microações discretas durante o repouso, sem chamadas de rede por quadro. As decisões contextuais de maior nível continuam usando o serviço de autonomia ociosa Groq existente. Os minijogos são executados localmente e não usam serviços externos.

A janela de gerenciamento de memórias utiliza as operações SQLite existentes (`forget_many` e `clear_memories`). Histórico de conversa e notas persistentes são armazenados separadamente.
