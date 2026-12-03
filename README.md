# Lumi — Companheira Virtual 3D

![CI](https://github.com/melo31022/lumi-companion-3d/actions/workflows/ci.yml/badge.svg?branch=main)
![Python](https://img.shields.io/badge/Python-3.11.9%2B-3776AB?logo=python&logoColor=white)
![License](https://img.shields.io/badge/licen%C3%A7a-MIT-8A63D2)

A **Lumi** é um aplicativo desktop em Python com uma personagem 3D em estilo anime, conversa por texto, respostas em voz, memória local e suporte planejado para trocar a personagem de teste por um modelo VRM.

> **Estado do projeto:** versão inicial em desenvolvimento. A interface, o chat, a memória e as integrações estão implementados; a personagem atual é um protótipo procedural simples, não um modelo anime finalizado.

## O que já existe

- **Janela desktop:** interface feita com PySide6.
- **Personagem provisória 3D:** criada automaticamente pelo aplicativo. Não é necessário baixar um modelo para abrir a janela.
- **Suporte a VRM:** carregador preparado para um modelo colocado na pasta indicada abaixo.
- **Chat com IA:** integração com a API da Groq. O identificador do modelo pode ser alterado nas configurações.
- **Memória local:** histórico e notas explícitas salvos em SQLite.
- **Voz de saída:** provedores Fish Audio e ElevenLabs, selecionáveis nas configurações.
- **Expressões e fala:** emoções básicas e movimento aproximado da boca durante o áudio.
- **Idioma:** modo automático e opções para português brasileiro, inglês e espanhol.

## Instalação fácil no Windows

**Você não precisa abrir o terminal nem digitar comandos.**

1. Baixe o [código-fonte ZIP da branch principal](https://github.com/melo31022/lumi-companion-3d/archive/refs/heads/main.zip).
2. Extraia o ZIP para uma pasta do computador.
3. Abra a pasta extraída.
4. Dê dois cliques em **INICIAR_LUMI.bat**.
5. Na primeira execução, o inicializador cria o ambiente Python e instala as dependências. Depois, abre a Lumi.

### Requisitos

- Windows 10 ou 11.
- Python **3.11.9 ou superior**, instalado e disponível pelo comando \`python\`.
- Conexão com a internet durante a instalação e para usar Groq, TTS e carregar os módulos 3D do CDN.

O Qt publica pacotes para Windows ARM64, mas a aplicação ainda precisa de validação gráfica no dispositivo ARM específico. O CI do projeto verifica a instalação e os testes em Linux; ele não substitui um teste no Windows do usuário.

### Se a janela do inicializador fechar ou mostrar erro

Consulte [Solução de problemas](docs/TROUBLESHOOTING.md). Se continuar falhando, envie uma captura da janela com a mensagem completa. **Nunca envie uma captura que mostre suas chaves de API.**

## Configuração inicial

Na janela da Lumi, abra **Configurações**.

### 1. Groq

- Cole sua Groq API Key no campo correspondente.
- Confira o identificador do modelo. O valor inicial é \`openai/gpt-oss-120b\`; troque-o caso esse modelo não esteja disponível na sua conta.
- Escolha o idioma automático ou um idioma específico.

A chave é armazenada na pasta local de dados da Lumi, fora do repositório.

### 2. Voz

A comunicação por voz é de **saída**: você digita, a Lumi responde em texto e pode falar a resposta em áudio. O aplicativo não recebe fala pelo microfone nesta versão.

Escolha um provedor:

- **Fish Audio:** informe a API Key e, se necessário para sua conta/voz, o Voice ID.
- **ElevenLabs:** informe a API Key e o Voice ID.

O chat por texto não depende de uma chave TTS. Sem configurar um provedor de voz, desative o botão **Voz** até terminar a configuração.

A qualidade, o idioma, os limites e eventuais custos dependem da conta, da voz e do plano do provedor escolhido.

## Usar uma personagem VRM própria

A personagem provisória é criada automaticamente. Para testar um modelo seu:

1. Use um arquivo VRM 0.x ou VRM 1.0 que você tenha permissão para utilizar.
2. Renomeie o arquivo para \`character.vrm\`.
3. Coloque-o em:

\`\`\`text
lumi/
└── assets/
    └── characters/
        └── custom/
            └── character.vrm
\`\`\`

4. Feche e abra a Lumi novamente.

O arquivo VRM não é incluído no repositório nem no código-fonte ZIP. Leia [Modelos de personagem](docs/CHARACTER_MODELS.md) antes de adicionar um avatar.

## Memória e comandos

A Lumi salva as mensagens recentes no banco de dados local e inclui uma memória de notas que você escolhe salvar explicitamente:

| Comando | O que faz |
| --- | --- |
| \`/remember texto\` | Salva uma nota para conversas futuras. |
| \`/memories\` | Mostra as notas salvas. |
| \`/clear\` | Apaga o histórico de mensagens, mantendo as notas salvas. |

A memória não é uma gravação automática de tudo que você diz. Use \`/remember\` para registrar uma informação.

## Dados locais e privacidade

No Windows, configurações, chaves, histórico e áudio temporário ficam na pasta de dados do usuário, normalmente:

\`\`\`text
%APPDATA%\\Lumi
\`\`\`

As chaves ficam em um arquivo local \`.env\`. Não compartilhe esse arquivo, a pasta de dados ou capturas que revelem suas chaves. As mensagens enviadas à Groq e ao provedor TTS selecionado são processadas pelos respectivos serviços.

## Documentação

- [Instalação e configuração](docs/SETUP.md)
- [Solução de problemas](docs/TROUBLESHOOTING.md)
- [Arquitetura do projeto](docs/ARCHITECTURE.md)
- [Etapas e branches](docs/BRANCHES.md)
- [Adicionar um modelo VRM](docs/CHARACTER_MODELS.md)
- [Publicar uma versão](docs/RELEASING.md)
- [Histórico de alterações](CHANGELOG.md)

## Desenvolvimento

As etapas ficam em branches separadas, e a versão consolidada fica em \`main\`. Consulte [docs/BRANCHES.md](docs/BRANCHES.md) para ver o escopo de cada uma.

Para instalação manual:

~~~powershell
python -m venv .venv
.venv\Scripts\python.exe -m pip install --upgrade pip
.venv\Scripts\python.exe -m pip install -e ".[dev]"
.venv\Scripts\python.exe -m lumi
~~~

## Limitações conhecidas da versão atual

- A personagem procedural é feita de formas geométricas simples. Ela serve para testar a janela e o controlador, não substitui um avatar anime profissional.
- A sincronização labial é aproximada: a boca se movimenta enquanto o áudio toca, sem sincronização fonema por fonema.
- As expressões VRM dependem dos recursos presentes no modelo e usam um mapeamento de melhor esforço.
- Não há entrada de voz pelo microfone, exploração de mundo 3D ou autonomia de NPC nesta versão.
- O visualizador carrega Three.js e three-vrm de um CDN; por isso, precisa de internet para inicializar o renderizador.
- A execução gráfica completa ainda precisa ser validada em diferentes versões do Windows e dispositivos ARM64.

## Releases e licença

O projeto é distribuído como código-fonte, sem instalador ou executável anexado. Em cada GitHub Release, o GitHub gera automaticamente os arquivos **Source code (zip)** e **Source code (tar.gz)**. Não é possível ocultar apenas o TAR.GZ automático nas configurações padrão de Releases.

Licença: [MIT](LICENSE).
