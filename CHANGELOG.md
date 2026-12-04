# Histórico de alterações

## 2.0.0
- Introduzidos motores corporais e faciais separados, com animações corporais aditivas sobre clipes incorporados.
- Adicionada remoção da camada procedural anterior antes do avanço do AnimationMixer para evitar deriva de rotação.
- Ampliada a identificação de ossos humanoides VRM e padrões comuns de rigs GLB/glTF/FBX.
- Adicionadas microações espontâneas locais durante repouso, sem chamadas de rede por quadro.
- Adicionadas piscadas variáveis, interpolação de expressões e direção ocular acompanhando o cursor quando existem ossos oculares.
- Adicionados zoom e ajuste de câmera por roda do mouse e arraste.
- Adaptação da resolução interna em quedas persistentes de FPS.
- Adicionado gerenciador visual de memórias com seleção múltipla, exclusão individual e exclusão total.
- Adicionados minijogos offline de pedra-papel-tesoura, quiz e adivinhação.
- Adicionados testes para minijogos e operações do armazenamento de memórias.
- A sincronização labial continua aproximada por visemas de texto; alinhamento acústico real não é fornecido por todos os provedores.

## 1.4.0
- Adicionado contrato estruturado de comportamento corporal junto com cada resposta da IA, com olhar, cabeça, postura, gestos, intensidade e duração.
- Implementado validador Python para limitar comandos a ações reconhecidas e impedir valores fora dos limites.
- Adicionada camada de animação aditiva e suavizada no Three.js para rigs VRM e esqueletos comuns de GLB/FBX, também sobre clipes incorporados quando os ossos são compatíveis.
- Adicionada autonomia ociosa opcional: uma decisão corporal adicional via Groq após o intervalo configurado, somente quando há modelo 3D carregado e a janela está sem atividade.
- Adicionadas configurações para ativar/desativar a autonomia, escolher intervalo e ajustar a intensidade dos movimentos.
- Mantidos lip sync, reprodução de áudio, enquadramento de meio-corpo e perfil de renderização existente.

## 1.3.1
- Sincronização labial por visemas sincronizados com o tempo real do áudio, para VRM e morph targets compatíveis.
- Ajustes no controle da boca ao iniciar, interromper e concluir a reprodução de voz.

## 1.3.0
- Adicionada sincronização labial orientada pelo texto: vogais são convertidas em visemas (A, E, I, O, U) e acompanhadas pela posição real do áudio reproduzido.
- Suporte a expressões VRM padrão (aa, ee, ih, oh, ou) e morph targets equivalentes em modelos GLB/FBX com rosto articulado.
- A sincronização labial é encerrada ao terminar ou interromper o áudio; modelos sem expressões/morph targets compatíveis continuam usando a animação de boca básica.

- Reestruturado o movimento procedural de VRM com respiração, oscilação de postura, cabeça, braços, ombros e pernas quando o modelo oferece esses ossos.
- Adicionadas transições comportamentais básicas para repouso, pensamento e fala, conectadas ao estado da conversa.
- Corrigida a ordem da atualização VRM: pose procedural aplicada antes da simulação de Spring Bones.
- Reproduzido o primeiro clipe de animação incorporado também em modelos VRM, quando disponível.
- Protegidos carregamentos concorrentes: um carregamento antigo não substitui um modelo mais recente e o avatar atual permanece visível até a troca bem-sucedida.
- Limitado o delta de simulação a 1/30 s para reduzir saltos após quadros lentos ou pausas.
- Adicionados registros de início, sucesso, falha e descarte de carregamento, além de eventos de perda/restauração do contexto WebGL.
- Ativado antialiasing e melhorada a filtragem e anisotropia de texturas; ampliados os limites de resolução dos perfis.
- Adicionado painel de diagnóstico em tempo real com estado do modelo, animação, WebGL e FPS.

## 1.2.0
- Redesenhada a interface desktop com navegação lateral e modos Início, Conversa e Personagem, usando superfícies grafite e acento lavanda.
- Removido o humanoide geométrico de demonstração. A área 3D inicia vazia até a importação de um modelo próprio.
- O controle das configurações agora remove o modelo selecionado, sem restaurar um personagem fictício.
- Atualizados os textos de estado vazio, documentação e identidade visual do visualizador 3D.
- Corrigido o cálculo do tamanho de pastas de modelos para ignorar diretórios de dependências, cache e metadados que também são excluídos da cópia.
- Adicionados testes para garantir que pastas ignoradas não bloqueiem a importação de modelos glTF.

## 1.1.1

- Adicionada seleção de dispositivo de saída de áudio nas configurações: sistema padrão, alto-falantes, fones e outros dispositivos detectados.
- A seleção de saída é salva, restaurada ao abrir a Lumi e atualizada quando dispositivos são conectados ou removidos.
- As prévias de voz da Cartesia também respeitam a saída de áudio escolhida.
- Corrigida a animação de modelos importados: rigs comuns em GLB/glTF e FBX recebem movimento procedural de cabeça, coluna e braços quando não há clipe de animação.
- Adicionada animação de boca por morph targets conhecidos e osso de mandíbula, quando presentes no modelo.
- Adicionado indicador do tipo de animação e da disponibilidade de boca no visualizador 3D.
- Modelos sem rig recebem movimento leve do conjunto; OBJ/STL não têm animação facial porque não contêm esqueleto ou morph targets.
- Adicionados testes para persistência da saída de áudio e atualizada a documentação.

## 1.1.0

- Adicionado Cartesia Sonic como provedor TTS, com catálogo de vozes pt-BR, filtro de gênero e prévia de áudio.
- Mantidos Piper offline, Fish Audio e ElevenLabs como alternativas.
- Sincronizado o início do texto com o início da reprodução: quando a voz está ligada, a mensagem aguarda a síntese; em caso de erro, o texto é exibido sem áudio.
- Reformulada a paleta principal para grafite e verde-sálvia, removendo roxo predominante da interface e do avatar padrão.
- Melhoradas as animações de descanso do personagem padrão e adicionados movimentos de fallback para ossos de modelos VRM compatíveis.
- Corrigida a escala da boca durante a fala para tornar a animação visível.
- Adicionados perfis de renderização Economia (20 FPS), Equilibrado (30 FPS) e Qualidade (45 FPS), com limite de pixel ratio e pausa de renderização quando a página está oculta.
- Adicionado controle das transições suaves da janela.
- Adicionados testes para seleção do provedor Cartesia e configurações de desempenho.
- Adicionada verificação de tamanho máximo de 350 MB aos pacotes das releases.

## 1.0.5

- Adicionada configuração de modo Janela ou Tela cheia.
- Adicionado controle do tamanho da janela com resoluções predefinidas.
- Adicionado botão de alternância rápida de tela cheia na barra superior.
- A tela cheia utiliza automaticamente a resolução atual do monitor, sem alterar as configurações do sistema.


## 1.0.4

- Interface principal reorganizada automaticamente: painéis lado a lado em janelas largas e empilhados em janelas estreitas.
- Reduzido o tamanho mínimo da janela para acomodar resoluções menores.
- Configurações redimensionáveis de acordo com a área disponível na tela.
- Editor de contexto da IA destacado, com contador de caracteres e ação para limpar o texto.
- Mantido o envio do contexto personalizado junto às instruções de sistema em cada conversa.


## 1.0.3

- Adicionada importação de modelos 3D VRM, GLB, glTF, FBX, OBJ e STL pela janela principal ou configurações.
- Modelos importados são copiados para a pasta de dados da Lumi e permanecem selecionados entre inicializações.
- Arquivos auxiliares de texturas, buffers e materiais são preservados para glTF, FBX e OBJ.
- Adicionado enquadramento automático de escala e posição para modelos importados.
- Adicionada opção para voltar ao personagem cúbico padrão.
- Adicionado campo de contexto personalizado da IA nas configurações, salvo localmente e enviado em cada conversa.
- Limitado o contexto personalizado a 8.000 caracteres.
- Atualizados testes, documentação e publicação v1.0.3.

## 1.0.2

- Substituído o avatar oval provisório por um personagem humanoide cúbico completo, com cabeça, cabelo, rosto, roupa, braços, mãos, pernas e calçados.
- Adicionadas animações leves de idle, gestos, piscadas, expressões e movimento da boca.
- Reformulada a interface desktop: hierarquia visual, painel de personagem, cabeçalho, chat, balões, status e campo de mensagem.
- Adicionado Piper TTS local para português brasileiro, sem API Key e sem quota de requisições remotas.
- Adicionado download automático e cache local das vozes Piper pt-BR.
- Mantidos Fish Audio e ElevenLabs como alternativas online.
- Personalidade revisada: companheira fictícia de 19 anos, espontânea e amigável, sem presumir gênero ou idade da pessoa usuária.

## 1.0.1

- Removido o pacote Linux ARM64 da matriz de publicação.
- Reduzida a carga do avatar 3D em GPUs integradas.
- Limitado o cache temporário de áudio.
- Revisados README, instalação, solução de problemas e instruções de release.

## 1.0.0

- Estrutura inicial do aplicativo desktop em Python 3.11.9+.
- Janela PySide6 e visualizador 3D baseado em Three.js.
- Avatar procedural de teste e carregador preparado para VRM.
- Integração com Groq Chat Completions.
- Histórico de conversa e notas explícitas em SQLite.
- Provedores de voz Fish Audio e ElevenLabs.
- Reprodução de áudio e movimento aproximado da boca.
- Inicializador de Windows com dois cliques.
- Testes automatizados, documentação e workflow de release.
