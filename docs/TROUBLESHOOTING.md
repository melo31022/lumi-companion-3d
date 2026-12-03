# Solução de problemas

## O arquivo INICIAR_LUMI.bat diz que não encontrou Python

Isso se aplica à instalação pelo código-fonte. Os pacotes portáteis da página Releases não precisam de Python instalado.

Para executar pelo código-fonte:

1. Abra o PowerShell.
2. Digite python --version.
3. A versão precisa ser 3.11.9 ou superior.

Se o comando não funcionar, instale Python 3.11.9 ou superior e habilite a opção de adicionar Python ao PATH durante a instalação.

## O pacote portátil do Windows não abre

- Extraia o ZIP inteiro antes de executar Lumi.exe.
- Não mova Lumi.exe para fora da pasta Lumi: os arquivos internos precisam permanecer juntos.
- Tente executar INICIAR_LUMI.bat para iniciar o mesmo aplicativo.
- Confira se o Windows colocou o arquivo em quarentena ou exibiu um aviso de segurança. Só execute arquivos baixados do repositório oficial do projeto.

Em Windows 11 ARM64, use o pacote Windows x64 e deixe a emulação x64 do Windows ativada. Windows 10 ARM não oferece suporte à emulação x64.

## O pacote Linux não inicia

- Extraia o TAR.GZ inteiro.
- Execute INICIAR_LUMI.sh dentro da pasta Lumi.
- Confira a arquitetura: x64 ou ARM64.
- O pacote Linux x64 requer glibc 2.34 ou superior. O pacote Linux ARM64 requer glibc 2.39 ou superior.
- A distribuição pode precisar de bibliotecas de sistema para janela, áudio, OpenGL e X11/Wayland.

## O painel 3D fica vazio

O visualizador carrega Three.js e three-vrm do CDN jsDelivr. Verifique sua conexão com a internet e se a rede não bloqueia esse domínio. Drivers gráficos ou suporte a WebGL também podem afetar a exibição.

## A Lumi não responde à mensagem

- Abra Configurações e confira a Groq API Key.
- Confira se o nome do modelo está disponível para sua conta.
- Verifique a conexão com a internet.
- Leia a mensagem de erro exibida no chat.

O aplicativo não consegue usar a Groq sem uma chave válida.

## A resposta aparece, mas a voz não toca

- Confira se o botão Voz está ligado.
- Confira o provedor TTS selecionado.
- Verifique a API Key e o Voice ID do provedor.
- Consulte os limites e a disponibilidade da sua conta no serviço selecionado.

O chat por texto continua disponível mesmo quando o TTS falha.

## Erros ao carregar um VRM

Confira se o arquivo é um VRM 0.x ou VRM 1.0 válido e se está no local correspondente:

Windows: %APPDATA%\Lumi\characters\custom\character.vrm

Linux: ~/.config/Lumi/characters/custom/character.vrm

Se o arquivo não carregar, a Lumi deve manter o avatar procedural de teste.

## Ao pedir ajuda

Envie a mensagem completa do erro ou uma captura da janela. Antes de compartilhar, esconda chaves de API, tokens, arquivos .env e informações pessoais.
