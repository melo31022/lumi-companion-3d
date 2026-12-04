# Lumi — Companheira Virtual 3D

![CI](https://github.com/melo31022/lumi-companion-3d/actions/workflows/ci.yml/badge.svg?branch=main)
![Python](https://img.shields.io/badge/Python-3.11.9%2B-3776AB?logo=python&logoColor=white)
![Versão](https://img.shields.io/badge/vers%C3%A3o-2.0.0-8d78c7)
![License](https://img.shields.io/badge/licen%C3%A7a-MIT-6F978A)

A **Lumi** é uma companheira virtual para desktop: conversa por texto, responde em voz e pode exibir um personagem 3D importado por você. A área 3D começa vazia, sem avatar de demonstração, e o contexto usado pela IA pode ser editado nas configurações.

## Recursos

- Interface desktop responsiva em Python e PySide6, com navegação lateral e visual escuro Material 3 inspirado no MetroList, usando superfícies grafite e destaque lavanda.
- Visualizador 3D para modelos importados pelo usuário, sem personagem de demonstração incluído.
- Perfis de renderização Economia, Equilibrado e Qualidade, ajustando taxa de quadros e resolução interna do avatar.
- Importação de modelos próprios: **VRM, GLB, glTF, FBX, OBJ e STL**.
- Enquadramento automático do modelo importado na janela 3D.
- Memorização do último modelo selecionado.
- Campo de contexto editável enviado junto com as conversas da IA.
- Conversa com IA pela API da Groq.
- Histórico e notas salvas explicitamente em SQLite.
- **Cartesia Sonic 3.6:** provedor online de baixa latência, com catálogo de vozes pt-BR, filtro por vozes femininas/masculinas e prévias.
- **Piper TTS:** voz local, gratuita, sem API Key e sem limite de requisições por minuto.
- Fish Audio e ElevenLabs como provedores online alternativos.
- Seleção do alto-falante ou fone de ouvido que reproduz a voz, com atualização da lista de dispositivos e salvamento da escolha.
- Sincronização de início do texto com a reprodução da voz: a resposta fica aguardando a síntese do áudio e aparece quando a reprodução começa.
- Movimento procedural ampliado para VRM: respiração, postura, cabeça, ombros, braços e pernas quando o rig oferece esses ossos.
- Estados do personagem conectados à conversa: repouso, digitação/atenção, pensamento e fala.
- Reprodução do primeiro clipe de animação incorporado em GLB/glTF/FBX e clipes compatíveis presentes em arquivos VRM.
- Antialiasing e filtragem de texturas aprimorados, com perfis de renderização e resolução ajustável.
- Diagnóstico ao vivo de modelo, estado da animação, capacidades do rig, WebGL e FPS.
- Motores corporais e faciais em camadas, com offsets aditivos que coexistem com clipes incorporados sem acumular rotação.
- Microações locais espontâneas durante repouso, sem chamadas de IA por quadro.
- Piscadas variáveis, expressões graduais e olhos que acompanham o cursor quando há ossos oculares.
- Câmera ajustável por roda do mouse e arraste diretamente na área 3D.
- Resolução interna adaptativa quando a taxa de quadros permanece abaixo da meta.
- Gerenciador de memórias para apagar itens selecionados ou todas as lembranças salvas.
- Minijogos offline: pedra-papel-tesoura, quiz e adivinhação.
- Comportamento corporal escolhido pela IA: olhar, cabeça, postura e gestos breves.
- Gestos aplicados localmente aos ossos reconhecidos, inclusive sobre clipes de animação compatíveis.
- Autonomia ociosa configurável, com decisões ocasionais da Groq após períodos sem atividade.
- Registros técnicos de carregamento e perda/restauração do contexto WebGL para investigar travamentos ou saltos do avatar.
- Sincronização labial guiada pelo texto e pela posição real do áudio, com visemas de vogais (A/E/I/O/U) para expressões VRM padrão e morph targets compatíveis; fallback de boca simples para modelos sem visemas.
- Português brasileiro, inglês, espanhol e seleção automática de idioma.

## Baixar

Acesse [Releases](https://github.com/melo31022/lumi-companion-3d/releases/latest).

| Arquivo | Sistema |
| --- | --- |
| **Lumi-Windows-x64.zip** | Windows 10/11 x64 (Intel/AMD) |
| **Lumi-Linux-x64.tar.gz** | Linux x64, glibc 2.34 ou superior |
| **Source code (zip)** | Código-fonte automático do GitHub |

**Não há pacote Linux ARM64.** O pacote Windows é x64. Em Windows 11 ARM64, ele pode funcionar pela emulação x64 integrada ao sistema, mas não é uma compilação ARM nativa. Windows 10 ARM não é suportado por esse pacote.

Os pacotes incluem Python e o motor Piper. Não é necessário instalar Python para usar o executável. O workflow de release verifica que cada pacote portátil fique abaixo de 350 MB.

### Windows

1. Baixe Lumi-Windows-x64.zip.
2. Extraia o ZIP inteiro.
3. Abra a pasta Lumi.
4. Dê dois cliques em Lumi.exe ou INICIAR_LUMI.bat.

Não mova o executável para fora da pasta extraída.

### Linux x64

1. Baixe Lumi-Linux-x64.tar.gz.
2. Extraia o arquivo.
3. Abra a pasta Lumi.
4. Execute ./INICIAR_LUMI.sh.

## Primeira configuração

Abra **Configurações** dentro do aplicativo.

### Inteligência e contexto personalizado

- Cole sua Groq API Key.
- Confira o identificador do modelo. O padrão é openai/gpt-oss-120b; use outro modelo se ele não estiver disponível para sua conta.
- Escolha o idioma automático ou um idioma específico.
- No campo **Contexto personalizado da IA**, escreva informações sobre a personalidade, o estilo de conversa, os interesses e o cenário ficcional da Lumi.
- O contexto é salvo localmente e enviado em cada conversa. O limite é de 8.000 caracteres.

Não coloque senhas ou chaves de API no contexto. As regras centrais da Lumi continuam valendo mesmo quando o contexto é personalizado.

### Trocar o personagem 3D

Clique em **Trocar modelo** no painel da personagem ou abra Configurações → Personagem 3D → Importar modelo 3D.

Formatos aceitos:

- **VRM:** personagens humanoides com expressões e dados de avatar.
- **GLB / glTF:** modelos com geometria, materiais, texturas, esqueleto e animações.
- **FBX:** modelos e animações FBX compatíveis.
- **OBJ:** geometria OBJ; materiais são carregados quando há um arquivo MTL com o mesmo nome.
- **STL:** geometria 3D com material simples.

Para GLB, VRM e STL, basta escolher o arquivo. Para glTF, FBX e OBJ, a Lumi também copia a pasta onde está o arquivo para preservar texturas, buffers e materiais relativos. O limite de importação é 512 MB por modelo/pasta.

A importação copia o modelo para a pasta de dados da Lumi. Assim, ele continua disponível mesmo que você mova ou apague o arquivo original. O modelo selecionado é carregado automaticamente nas próximas inicializações.

A Lumi identifica ossos VRM pelo mapeamento humanoide e procura nomes comuns em rigs GLB/glTF/FBX (cabeça, coluna, braços, mãos, olhos e pernas), quando disponíveis. Se houver clipes de animação no arquivo, o primeiro clipe é reproduzido. A boca só pode acompanhar a fala quando o modelo contém um morph target de boca/visema reconhecido ou um osso de mandíbula. OBJ/STL não carregam esqueleto nem expressões faciais; nesses formatos, só há movimento leve do modelo inteiro.

Use **Remover modelo** nas configurações para limpar o personagem selecionado. A Lumi não inclui um avatar de demonstração: sem um modelo importado, a área 3D permanece vazia. A Lumi não converte formatos; para arquivos de outros tipos, exporte pelo seu programa 3D para GLB ou glTF antes de importar.

## Voz

O provedor padrão é **Piper**, que roda localmente:

- Não precisa de API Key.
- Não depende de cota de serviço remoto nem de limite de RPM.
- Na primeira fala, baixa o modelo de voz pt-BR escolhido (aproximadamente 63 MB).
- Depois do download, gera áudio localmente e pode funcionar sem internet.
- As vozes brasileiras disponíveis são Faber, Cadu e Jeff.

**Cartesia Sonic 3.6** é a opção online recomendada para respostas faladas com menor espera:
1. Adicione a Cartesia API Key nas configurações.
2. Em Voz da personagem, selecione Cartesia Sonic.
3. Escolha o filtro de vozes femininas ou masculinas e clique em **Buscar vozes**.
4. Selecione uma voz e use **Ouvir prévia**.
5. Salve as configurações.

A Cartesia exige uma API Key e um Voice ID. As vozes disponíveis dependem do catálogo da sua conta. Fish Audio e ElevenLabs continuam disponíveis para quem prefere esses serviços; seus Voice IDs ainda podem ser informados manualmente. Custos e limites dependem de cada conta.

**Sincronização:** para evitar que o texto apareça muito antes da fala, a Lumi aguarda o áudio completo da resposta ficar pronto. No início da reprodução, texto e voz são apresentados juntos. Isso sincroniza o início, mas não é streaming de texto palavra por palavra; se a síntese falhar, a Lumi mostra o texto normalmente.

Em **Configurações → Desempenho e interface**, escolha Economia, Equilibrado ou Qualidade. Também é possível desligar a transição suave da janela.

### Escolher onde a voz toca

Em **Configurações → Saída de áudio**, selecione **Padrão do sistema**, os alto-falantes internos, um headset/fone ou outro dispositivo conectado. Use **Atualizar dispositivos** depois de conectar ou desconectar um aparelho. A escolha fica salva e é reaplicada quando a Lumi abre. As prévias de voz também usam a saída selecionada.

A Lumi gera voz de saída. Ela não recebe áudio pelo microfone nesta versão.

## Lumi 2.0.0 — motor de personagem

A 2.0.0 separa os motores corporal e facial do sistema de conversa. As animações locais são compostas sobre a pose dos clipes incorporados: a camada anterior é removida antes do avanço do AnimationMixer e a nova camada é aplicada em seguida, evitando o acúmulo progressivo de rotações. Pequenas variações de olhar e postura podem acontecer durante o repouso sem chamadas remotas.

O motor facial interpola expressões VRM/morph targets conhecidos e varia os intervalos das piscadas. Quando o modelo oferece ossos oculares, os olhos acompanham a posição do cursor dentro do painel 3D. Isso não é rastreamento facial nem reconhecimento da direção dos olhos do usuário.

Use a roda do mouse para aproximar ou afastar a câmera. Arraste sobre o personagem para ajustar o ângulo e a altura. A resolução interna também pode diminuir automaticamente quando o FPS fica abaixo da meta do perfil.

O botão **Memórias**, no cabeçalho da conversa, permite marcar e apagar lembranças individuais ou apagar todas. O histórico de mensagens é mantido separadamente. Para abrir os minijogos, digite `/games`. Use `/game rps`, `/game quiz` ou `/game guess` para iniciar e `/game stop` para encerrar.

## Autonomia corporal

A Lumi 1.4.0 recebe um comando corporal estruturado junto com cada resposta da IA. A personagem pode direcionar o olhar, inclinar ou mover a cabeça, ajustar a postura e executar gestos breves como explicar, acenar, concordar, pensar ou abrir as mãos.

Em **Configurações → Autonomia corporal**, ajuste a intensidade e ative ou desative as decisões espontâneas durante períodos ociosos. Quando ativada, a Lumi faz uma chamada adicional à Groq no intervalo escolhido (45 segundos por padrão), somente com um modelo 3D carregado e sem atividade na janela. Desative esta opção para impedir chamadas adicionais em segundo plano.

Os movimentos são interpolados localmente e não exigem uma chamada à IA por quadro. O suporte depende do esqueleto do modelo: VRM e rigs comuns em GLB/FBX podem responder aos gestos quando os ossos correspondentes são reconhecidos; modelos OBJ/STL ou modelos sem rig não conseguem executar gestos corporais articulados. Clipes incorporados continuam sendo reproduzidos e recebem a camada de movimento quando há ossos compatíveis.

## Memória

| Comando | Função |
| --- | --- |
| /remember texto | Salva uma nota para conversas futuras. |
| /memories | Mostra as notas salvas. |
| /clear | Apaga o histórico de mensagens, mantendo as notas. |

A Lumi não grava automaticamente tudo o que você diz. Use /remember para guardar uma informação.

## Dados e privacidade

As configurações, chaves, histórico, áudio temporário, vozes baixadas e modelos importados ficam na pasta local:

- Windows: %APPDATA%\Lumi
- Linux: ~/.config/Lumi

As chaves ficam em um arquivo local .env. Não compartilhe esse arquivo nem capturas que revelem suas chaves. As mensagens enviadas à Groq e aos provedores TTS online são processadas por esses serviços. O Piper sintetiza localmente.

## Documentação

- [Instalação e configuração](docs/SETUP.md)
- [Formatos e modelos 3D](docs/CHARACTER_MODELS.md)
- [Solução de problemas](docs/TROUBLESHOOTING.md)
- [Arquitetura](docs/ARCHITECTURE.md)
- [Branches e etapas](docs/BRANCHES.md)
- [Publicar uma versão](docs/RELEASING.md)
- [Histórico de alterações](CHANGELOG.md)
- [Avisos de terceiros](THIRD_PARTY_NOTICES.md)

## Limitações conhecidas

- Nem todo recurso de um formato/modelo é suportado por seu loader. Animações dependem do arquivo e da estrutura do rig; a boca precisa de morph targets de visema/boca ou de uma mandíbula articulada.
- O enquadramento automático ajusta escala e posição, mas a orientação frontal pode variar entre modelos.
- A sincronização labial continua aproximada por visemas derivados do texto e não é uma análise acústica fonema por fonema.
- Modelos muito pesados podem consumir bastante RAM e GPU. Em computadores de entrada, prefira arquivos leves.
- Não há entrada de voz pelo microfone nem mundo 3D explorável. A autonomia desta versão controla apenas a personagem 3D local; ela não é um NPC que navega em um mundo.
- O visualizador usa Three.js e three-vrm de um CDN; precisa de internet para inicializar o avatar.
- A sincronização texto/voz aguarda a síntese do arquivo de áudio completo antes de exibir a resposta falada.
- O pacote Windows x64 pode ser emulado no Windows 11 ARM64, com possível perda de desempenho.

## Licença

O código original da Lumi é MIT. Consulte LICENSE e avisos de terceiros para as dependências distribuídas.

