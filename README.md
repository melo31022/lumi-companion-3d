# Lumi — Companheira Virtual 3D

![CI](https://github.com/melo31022/lumi-companion-3d/actions/workflows/ci.yml/badge.svg?branch=main)
![Python](https://img.shields.io/badge/Python-3.11.9%2B-3776AB?logo=python&logoColor=white)
![License](https://img.shields.io/badge/licen%C3%A7a-MIT-8A63D2)

A **Lumi** é uma companheira virtual para desktop: conversa por texto, responde em voz e aparece como um personagem humanoide 3D de estilo cúbico. A interface foi redesenhada com foco no chat e na personagem, sem painéis técnicos desnecessários.

## Recursos

- Interface desktop em Python e PySide6.
- Personagem humanoide cúbica, construída em 3D com formas de bloco, animações leves e expressões.
- Carregamento opcional de modelos VRM 0.x e VRM 1.0.
- Conversa com IA pela API da Groq.
- Personalidade casual, curiosa, bem-humorada e amigável.
- Histórico e notas salvas explicitamente em SQLite.
- **Piper TTS:** voz local, gratuita, sem API Key e sem limite de requisições por minuto.
- Fish Audio e ElevenLabs como provedores online opcionais.
- Reprodução de voz, movimento da boca e expressões.
- Português brasileiro, inglês, espanhol e seleção automática de idioma.

## Baixar

Acesse [Releases](https://github.com/melo31022/lumi-companion-3d/releases/latest).

| Arquivo | Sistema |
| --- | --- |
| **Lumi-Windows-x64.zip** | Windows 10/11 x64 (Intel/AMD) |
| **Lumi-Linux-x64.tar.gz** | Linux x64, glibc 2.34 ou superior |
| **Source code (zip)** | Código-fonte automático do GitHub |

**Não há pacote Linux ARM64.** O pacote Windows é x64. Em Windows 11 ARM64, ele pode funcionar pela emulação x64 integrada ao sistema, mas não é uma compilação ARM nativa. Windows 10 ARM não é suportado por esse pacote.

Os pacotes incluem Python e o motor Piper. Não é necessário instalar Python para usar o executável.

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

## Primeira configuração

Abra **Configurações** dentro do aplicativo.

### Inteligência

- Cole sua Groq API Key.
- Confira o identificador do modelo. O padrão é `openai/gpt-oss-120b`; use outro modelo se ele não estiver disponível para sua conta.
- Escolha o idioma automático ou um idioma específico.

### Voz

O provedor padrão é **Piper**, que roda localmente:

- Não precisa de API Key.
- Não depende de cota de serviço remoto nem de limite de 30 requisições por minuto.
- Na primeira fala, baixa o modelo de voz pt-BR escolhido (aproximadamente 63 MB).
- Depois do download, gera áudio localmente e pode funcionar sem internet.
- As vozes brasileiras disponíveis no seletor são Faber, Cadu e Jeff.

Fish Audio e ElevenLabs continuam disponíveis para quem prefere usar uma API externa. Os limites e custos desses serviços dependem da conta.

A Lumi gera voz de saída. Ela não recebe áudio pelo microfone nesta versão.

## Personagem 3D

Sem um VRM personalizado, a Lumi usa o novo personagem humanoide cúbico procedural. Ele tem corpo completo, cabelo em blocos, roupa, rosto, olhos, expressões e animações simples.

Para usar um modelo VRM próprio, coloque um arquivo compatível em:

**Windows:** `%APPDATA%\Lumi\characters\custom\character.vrm`

**Linux:** `~/.config/Lumi/characters/custom/character.vrm`

Crie as pastas se necessário e reinicie a Lumi. O projeto não redistribui modelos 3D de terceiros. Confira a licença de qualquer modelo que você adicionar.

## Memória

| Comando | Função |
| --- | --- |
| `/remember texto` | Salva uma nota para conversas futuras. |
| `/memories` | Mostra as notas salvas. |
| `/clear` | Apaga o histórico de mensagens, mantendo as notas. |

A Lumi não grava automaticamente tudo o que você diz. Use `/remember` para guardar uma informação.

## Dados e privacidade

As configurações, chaves, histórico, áudio temporário, vozes baixadas e modelo VRM pessoal ficam na pasta local:

- Windows: `%APPDATA%\Lumi`
- Linux: `~/.config/Lumi`

As chaves ficam em um arquivo local `.env`. Não compartilhe esse arquivo nem capturas que revelem suas chaves. As mensagens enviadas à Groq e aos provedores TTS online são processadas por esses serviços. O Piper sintetiza localmente.

## Documentação

- [Instalação e configuração](docs/SETUP.md)
- [Solução de problemas](docs/TROUBLESHOOTING.md)
- [Arquitetura](docs/ARCHITECTURE.md)
- [Branches e etapas](docs/BRANCHES.md)
- [Adicionar um modelo VRM](docs/CHARACTER_MODELS.md)
- [Publicar uma versão](docs/RELEASING.md)
- [Histórico de alterações](CHANGELOG.md)
- [Avisos de terceiros](THIRD_PARTY_NOTICES.md)

## Limitações conhecidas

- A personagem cúbica é procedural; não é um modelo artístico externo com rig completo.
- A sincronização labial é aproximada, não fonema por fonema.
- As expressões VRM dependem dos recursos do modelo.
- Não há entrada de voz pelo microfone, mundo 3D explorável ou autonomia de NPC.
- O visualizador usa Three.js e three-vrm de um CDN; precisa de internet para inicializar o avatar.
- O pacote Windows x64 pode ser emulado no Windows 11 ARM64, com possível perda de desempenho.
- O motor Piper é local; o primeiro uso baixa o modelo de voz pt-BR selecionado.

## Licença

O código original da Lumi é MIT. Consulte [LICENSE](LICENSE) e [avisos de terceiros](THIRD_PARTY_NOTICES.md) para as dependências distribuídas.
