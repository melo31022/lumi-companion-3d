# Lumi — Companheira Virtual 3D

![CI](https://github.com/melo31022/lumi-companion-3d/actions/workflows/ci.yml/badge.svg?branch=main)
![Python](https://img.shields.io/badge/Python-3.11.9%2B-3776AB?logo=python&logoColor=white)
![License](https://img.shields.io/badge/licen%C3%A7a-MIT-8A63D2)

A **Lumi** é uma companheira virtual para desktop: conversa por texto, responde em voz e aparece como um personagem humanoide 3D. Você pode trocar o personagem por um modelo seu e editar o contexto usado pela IA nas configurações.

## Recursos

- Interface desktop responsiva em Python e PySide6, com painéis que se reorganizam conforme a largura da janela.
- Personagem humanoide cúbica padrão, com animações leves e expressões.
- Importação de modelos próprios: **VRM, GLB, glTF, FBX, OBJ e STL**.
- Enquadramento automático do modelo importado na janela 3D.
- Memorização do último modelo selecionado.
- Campo de contexto editável enviado junto com as conversas da IA.
- Conversa com IA pela API da Groq.
- Histórico e notas salvas explicitamente em SQLite.
- **Piper TTS:** voz local, gratuita, sem API Key e sem limite de requisições por minuto.
- Fish Audio e ElevenLabs como provedores online opcionais.
- Reprodução de voz, movimento da boca e expressões compatíveis com o personagem.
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

Use **Usar personagem padrão** nas configurações para voltar ao avatar cúbico. A Lumi não converte formatos: para arquivos de outros tipos, exporte pelo seu programa 3D para GLB ou glTF antes de importar.

## Voz

O provedor padrão é **Piper**, que roda localmente:

- Não precisa de API Key.
- Não depende de cota de serviço remoto nem de limite de RPM.
- Na primeira fala, baixa o modelo de voz pt-BR escolhido (aproximadamente 63 MB).
- Depois do download, gera áudio localmente e pode funcionar sem internet.
- As vozes brasileiras disponíveis são Faber, Cadu e Jeff.

Fish Audio e ElevenLabs continuam disponíveis para quem prefere uma API externa. Custos e limites dependem da conta.

A Lumi gera voz de saída. Ela não recebe áudio pelo microfone nesta versão.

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

- Nem todo recurso de um formato/modelo é suportado por seu loader. Animações dependem do arquivo; expressões faciais avançadas são específicas de VRM.
- O enquadramento automático ajusta escala e posição, mas a orientação frontal pode variar entre modelos.
- A sincronização labial é aproximada, não fonema por fonema.
- Modelos muito pesados podem consumir bastante RAM e GPU. Em computadores de entrada, prefira arquivos leves.
- Não há entrada de voz pelo microfone, mundo 3D explorável ou autonomia de NPC.
- O visualizador usa Three.js e three-vrm de um CDN; precisa de internet para inicializar o avatar.
- O pacote Windows x64 pode ser emulado no Windows 11 ARM64, com possível perda de desempenho.

## Licença

O código original da Lumi é MIT. Consulte LICENSE e avisos de terceiros para as dependências distribuídas.
