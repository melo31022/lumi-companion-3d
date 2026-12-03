# Lumi — Companheira Virtual 3D

![CI](https://github.com/melo31022/lumi-companion-3d/actions/workflows/ci.yml/badge.svg?branch=main)
![Python](https://img.shields.io/badge/Python-3.11.9%2B-3776AB?logo=python&logoColor=white)
![License](https://img.shields.io/badge/licen%C3%A7a-MIT-8A63D2)

A **Lumi** é um aplicativo desktop com uma personagem 3D em estilo anime, conversa por texto, respostas em voz, memória local e suporte para trocar a personagem de teste por um modelo VRM.

> **Estado do projeto:** versão inicial em desenvolvimento. O chat, a memória e as integrações estão implementados. A personagem incluída é um protótipo procedural simples, não um modelo anime finalizado.

## O que já existe

- **Janela desktop:** interface feita com Python e PySide6.
- **Personagem provisória 3D:** criada automaticamente; não é necessário baixar um modelo para abrir o aplicativo.
- **Suporte a VRM:** carregador preparado para um modelo colocado na pasta pessoal da Lumi.
- **Chat com IA:** integração com a API da Groq.
- **Memória local:** histórico e notas explícitas salvos em SQLite.
- **Voz de saída:** Fish Audio e ElevenLabs, selecionáveis nas configurações.
- **Expressões e fala:** emoções básicas e movimento aproximado da boca durante o áudio.
- **Idioma:** modo automático e opções para português brasileiro, inglês e espanhol.

## Baixar a Lumi pronta

Abra a página de [Releases do Lumi](https://github.com/melo31022/lumi-companion-3d/releases/latest). Os pacotes portáteis previstos são:

| Arquivo | Sistema |
| --- | --- |
| Lumi-Windows-x64.zip | Windows 10/11 x64 (Intel/AMD) |
| Lumi-Linux-x64.tar.gz | Linux x64, Ubuntu 22.04 ou compatível |
| Lumi-Linux-ARM64.tar.gz | Linux ARM64, Ubuntu 24.04 ou compatível |
| Source code (zip) | Código-fonte do projeto |

**Os pacotes portáteis incluem o Python e as dependências do aplicativo.** Não é necessário instalar Python para executar esses pacotes. Extraia o arquivo e abra o iniciador que vem dentro da pasta Lumi.

### Windows

1. Baixe Lumi-Windows-x64.zip.
2. Extraia o ZIP.
3. Abra a pasta Lumi que foi extraída.
4. Dê dois cliques em **INICIAR_LUMI.bat** ou **Lumi.exe**.

O pacote x64 atende Windows 10 e Windows 11 em computadores Intel/AMD. Em computadores com **Windows 11 ARM64**, o mesmo pacote pode ser executado pela emulação x64 integrada ao Windows. Não é um executável ARM64 nativo e pode ter desempenho inferior. O Windows 10 ARM não oferece emulação x64; não há pacote ARM nativo nesta versão.

### Linux

1. Baixe o pacote correspondente à arquitetura do Linux.
2. Extraia o arquivo TAR.GZ.
3. Abra a pasta Lumi extraída.
4. Execute o arquivo **INICIAR_LUMI.sh**.

No Linux x64, o pacote requer glibc 2.34 ou superior. No Linux ARM64, o pacote requer glibc 2.39 ou superior. Dependências gráficas e de áudio do sistema podem variar conforme a distribuição.

## Alternativa: instalar pelo código-fonte no Windows

**Você não precisa usar este método se baixou um pacote portátil na página Releases.**

1. Baixe o [código-fonte ZIP da branch principal](https://github.com/melo31022/lumi-companion-3d/archive/refs/heads/main.zip).
2. Extraia o ZIP.
3. Abra a pasta extraída.
4. Dê dois cliques em **INICIAR_LUMI.bat**.

Este método requer Python 3.11.9 ou superior. Na primeira execução, o inicializador cria um ambiente virtual e instala as dependências.

## Configuração inicial

Na janela da Lumi, abra **Configurações**.

### Groq

- Cole sua Groq API Key.
- Confira o identificador do modelo. O valor inicial é **openai/gpt-oss-120b**; troque-o se não estiver disponível na sua conta.
- Escolha o idioma automático ou um idioma específico.

A chave é armazenada na pasta local de dados da Lumi, fora do repositório.

### Voz

A comunicação por voz é de **saída**: você digita, a Lumi responde em texto e pode falar a resposta em áudio. O aplicativo não recebe fala pelo microfone nesta versão.

- **Fish Audio:** informe a API Key e, se necessário para sua voz/conta, o Voice ID.
- **ElevenLabs:** informe a API Key e o Voice ID.

O chat por texto funciona sem uma chave TTS. A qualidade, os idiomas, os limites e eventuais custos dependem da conta e do plano do provedor.

## Usar uma personagem VRM própria

A personagem provisória é criada automaticamente. Para usar um modelo seu, utilize um arquivo VRM 0.x ou VRM 1.0 que você tenha permissão para usar e coloque-o em:

**Windows:** %APPDATA%\Lumi\characters\custom\character.vrm

**Linux:** ~/.config/Lumi/characters/custom/character.vrm

Crie as pastas se elas ainda não existirem e feche/abra a Lumi novamente. O arquivo VRM não é incluído nos pacotes nem no repositório. Leia [Modelos de personagem](docs/CHARACTER_MODELS.md).

## Memória e comandos

| Comando | O que faz |
| --- | --- |
| **/remember texto** | Salva uma nota para conversas futuras. |
| **/memories** | Mostra as notas salvas. |
| **/clear** | Apaga o histórico de mensagens, mantendo as notas salvas. |

A memória não grava automaticamente tudo que você diz. Use /remember para registrar uma informação.

## Dados locais e privacidade

No Windows, configurações, chaves, histórico e áudio temporário ficam normalmente em %APPDATA%\Lumi. No Linux, ficam normalmente em ~/.config/Lumi.

As chaves ficam em um arquivo local .env. Não compartilhe esse arquivo, a pasta de dados ou capturas que revelem suas chaves. As mensagens enviadas à Groq e ao provedor TTS selecionado são processadas pelos respectivos serviços.

## Documentação

- [Instalação e configuração](docs/SETUP.md)
- [Solução de problemas](docs/TROUBLESHOOTING.md)
- [Arquitetura do projeto](docs/ARCHITECTURE.md)
- [Etapas e branches](docs/BRANCHES.md)
- [Adicionar um modelo VRM](docs/CHARACTER_MODELS.md)
- [Publicar uma versão](docs/RELEASING.md)
- [Histórico de alterações](CHANGELOG.md)

## Limitações conhecidas

- A personagem procedural é feita de formas geométricas simples; não substitui um avatar anime profissional.
- A sincronização labial é aproximada, sem sincronização fonema por fonema.
- As expressões VRM dependem dos recursos presentes no modelo.
- Não há entrada de voz pelo microfone, exploração de mundo 3D ou autonomia de NPC nesta versão.
- O visualizador carrega Three.js e three-vrm de um CDN; precisa de internet para inicializar.
- A versão Windows ARM64 nativa não está disponível porque a dependência Qt WebEngine ainda não fornece os módulos nativos necessários para esse alvo. Windows 11 ARM pode usar o pacote x64 por emulação.
- Os pacotes Linux foram construídos em versões específicas do Ubuntu. A compatibilidade depende também das bibliotecas gráficas disponíveis no sistema.

## Releases e licença

Os releases contêm pacotes portáteis de Windows e Linux, além do código-fonte automático do GitHub. Não são instaladores MSI/DEB/RPM: os pacotes são arquivos compactados que contêm a pasta executável do aplicativo.

Licença: [MIT](LICENSE).
