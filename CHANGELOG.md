# Histórico de alterações

## 1.0.1

- Removido o pacote Linux ARM64 da matriz de publicação.
- Reduzida a carga do avatar 3D em GPUs integradas: renderização limitada a 30 FPS, antialiasing desativado e resolução interna limitada.
- Limitado o cache de áudio temporário para evitar acúmulo indefinido de arquivos.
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

## Preparação de pacotes portáteis

- Adicionado empacotamento com PyInstaller em modo pasta (onedir).
- Adicionados builds Windows x64, Linux x64 e Linux ARM64 na versão inicial.
- Adicionado carregamento de VRM pela pasta de dados do usuário, para funcionar também nos pacotes portáteis.
- Adicionados checksums SHA-256 aos releases.
- Windows 11 ARM64 utiliza o pacote x64 via emulação; build nativo Windows ARM64 indisponível com a dependência atual do Qt WebEngine.
