# Lumi — Companheira Virtual 3D

![CI](https://github.com/melo31022/lumi-companion-3d/actions/workflows/ci.yml/badge.svg?branch=main)
![Python](https://img.shields.io/badge/Python-3.11.9%2B-3776AB?logo=python&logoColor=white)
![License](https://img.shields.io/badge/licen%C3%A7a-MIT-8A63D2)

A **Lumi** é um aplicativo desktop com personagem 3D em estilo anime, conversa por texto, respostas em voz e memória local. A personagem procedural incluída serve como protótipo e pode ser substituída por um modelo VRM próprio.

> **Estado:** versão inicial funcional. A personagem procedural é simples e não representa um modelo anime finalizado.

## Recursos

- Interface desktop feita com Python e PySide6.
- Personagem 3D procedural criada automaticamente.
- Carregamento de modelos VRM 0.x e 1.0 colocados pelo usuário.
- Chat com IA pela API da Groq.
- Histórico e notas salvas explicitamente em SQLite.
- Voz de saída por Fish Audio ou ElevenLabs.
- Expressões básicas e movimento aproximado da boca durante o áudio.
- Português brasileiro, inglês, espanhol e seleção automática de idioma.

## Baixar

Acesse [Releases](https://github.com/melo31022/lumi-companion-3d/releases/latest).

| Arquivo | Sistema |
| --- | --- |
| **Lumi-Windows-x64.zip** | Windows 10/11 x64 (Intel/AMD) |
| **Lumi-Linux-x64.tar.gz** | Linux x64, glibc 2.34 ou superior |
| **Source code (zip)** | Código-fonte automático do GitHub |

**Não há pacote Linux ARM64 nesta versão.** O pacote Windows é x64. Em Windows 11 ARM64, ele pode funcionar pela emulação x64 integrada ao sistema, mas não é uma compilação ARM nativa. Windows 10 ARM não é suportado por esse pacote.

Os pacotes portáteis incluem Python e as dependências. Não é necessário instalar Python para usar o executável.

### Windows

1. Baixe `Lumi-Windows-x64.zip`.
2. Extraia o ZIP inteiro.
3. Abra a pasta `Lumi`.
4. Dê dois cliques em `Lumi.exe` ou `INICIAR_LUMI.bat`.

Não mova o executável para fora da pasta extraída.

### Linux x64

1. Baixe `Lumi-Linux-x64.tar.gz`.
2. Extraia o arquivo.
3. Abra a pasta `Lumi`.
4. Execute `./INICIAR_LUMI.sh`.

O pacote requer glibc 2.34 ou superior. Algumas bibliotecas gráficas e de áudio podem precisar estar instaladas pela distribuição.

## Executar pelo código-fonte no Windows

Use este método para modificar o projeto. Requer Python 3.11.9 ou superior e internet na primeira execução.

1. Baixe o [ZIP da branch main](https://github.com/melo31022/lumi-companion-3d/archive/refs/heads/main.zip).
2. Extraia o ZIP.
3. Abra a pasta extraída.
4. Dê dois cliques em `INICIAR_LUMI.bat`.

O inicializador cria um ambiente virtual e instala as dependências automaticamente.

## Configuração

Abra **Configurações** dentro do aplicativo.

### Groq

- Cole sua Groq API Key.
- Confira o identificador do modelo. O padrão é `openai/gpt-oss-120b`; use outro modelo se ele não estiver disponível na sua conta.
- Escolha o idioma automático ou um idioma específico.

### Voz

A voz é apenas de saída: você digita e a Lumi responde em texto e áudio. Não há entrada pelo microfone nesta versão.

- **Fish Audio:** informe a API Key e, quando necessário, o Voice ID.
- **ElevenLabs:** informe a API Key e o Voice ID.

O chat por texto funciona sem uma chave TTS. Limites, idiomas, qualidade e eventuais custos dependem do provedor e da conta utilizada.

## Usar um modelo VRM próprio

Coloque um arquivo VRM que você tenha permissão para usar em:

**Windows:** `%APPDATA%\Lumi\characters\custom\character.vrm`

**Linux:** `~/.config/Lumi/characters/custom/character.vrm`

Crie as pastas se necessário e reinicie a Lumi. O modelo não é incluído no pacote. Consulte [Modelos de personagem](docs/CHARACTER_MODELS.md).

## Comandos de memória

| Comando | Função |
| --- | --- |
| `/remember texto` | Salva uma nota para conversas futuras. |
| `/memories` | Mostra as notas salvas. |
| `/clear` | Apaga o histórico de mensagens, mantendo as notas. |

A Lumi não grava automaticamente tudo o que você diz. Use `/remember` para guardar uma informação.

## Dados e privacidade

As configurações, chaves, histórico, áudio temporário e modelo VRM pessoal ficam na pasta de dados local:

- Windows: `%APPDATA%\Lumi`
- Linux: `~/.config/Lumi`

As chaves ficam em um arquivo local `.env`. Não compartilhe esse arquivo nem capturas que revelem suas chaves. As mensagens enviadas à Groq e ao provedor TTS selecionado são processadas por esses serviços externos.

## Documentação

- [Instalação e configuração](docs/SETUP.md)
- [Solução de problemas](docs/TROUBLESHOOTING.md)
- [Arquitetura](docs/ARCHITECTURE.md)
- [Branches e etapas](docs/BRANCHES.md)
- [Adicionar um modelo VRM](docs/CHARACTER_MODELS.md)
- [Publicar uma versão](docs/RELEASING.md)
- [Histórico de alterações](CHANGELOG.md)

## Limitações conhecidas

- A personagem procedural é composta por formas geométricas simples.
- A sincronização labial é aproximada, não fonema por fonema.
- As expressões VRM dependem dos recursos do modelo.
- Não há entrada de voz pelo microfone, mundo 3D explorável ou autonomia de NPC.
- O visualizador usa Three.js e three-vrm de um CDN; precisa de internet para inicializar o avatar.
- O pacote Linux publicado é somente x64. Não há pacote Linux ARM64 nesta versão.
- O pacote Windows x64 pode ser emulado no Windows 11 ARM64, com possível perda de desempenho.

O pacote portátil tem tamanho elevado porque inclui o runtime do Qt WebEngine/Chromium necessário para exibir o avatar 3D. Isso aumenta o download, mas não significa que o aplicativo use a mesma quantidade de memória RAM durante a execução.

## Licença

MIT. Consulte [LICENSE](LICENSE).
