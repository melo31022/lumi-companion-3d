# Solução de problemas

## O arquivo INICIAR_LUMI.bat diz que não encontrou Python

1. Abra o PowerShell.
2. Digite \`python --version\`.
3. A versão precisa ser 3.11.9 ou superior.

Se o comando não funcionar, reinstale Python 3.11.9 ou superior e habilite a opção de adicionar Python ao PATH durante a instalação. Depois, feche e abra novamente o Explorador de Arquivos antes de executar o BAT.

Se \`python --version\` funcionar no PowerShell, mas o BAT não reconhecer Python, envie uma captura da mensagem completa.

## O instalador mostra erro ao instalar PySide6 ou Qt WebEngine

Confira se você está usando Python 3.11.9 ou superior e se há espaço livre no disco. Os pacotes gráficos do Qt são grandes. Uma conexão estável com a internet é necessária.

Não apague a pasta \`.venv\` enquanto o instalador estiver aberto. Se a instalação foi interrompida, feche a janela do BAT, apague a pasta \`.venv\` e execute \`INICIAR_LUMI.bat\` novamente.

## A janela abre, mas o painel 3D fica vazio

O visualizador carrega Three.js e three-vrm do CDN jsDelivr. Verifique sua conexão com a internet e se a rede não bloqueia esse domínio. Drivers gráficos ou suporte a WebGL também podem afetar a exibição.

## A Lumi não responde à mensagem

- Abra **Configurações** e confira a Groq API Key.
- Confira se o nome do modelo está disponível para sua conta.
- Verifique a conexão com a internet.
- Leia a mensagem de erro exibida no chat.

O aplicativo não consegue usar a Groq sem uma chave válida.

## A resposta aparece, mas a voz não toca

- Confira se o botão **Voz** está ligado.
- Confira o provedor TTS selecionado.
- Verifique a API Key e o Voice ID do provedor.
- Consulte os limites e a disponibilidade da sua conta no serviço selecionado.

O chat por texto continua disponível mesmo quando o TTS falha.

## Erros ao carregar um VRM

Confira se o arquivo é um VRM 0.x ou VRM 1.0 válido e se está no caminho exato:

\`lumi/assets/characters/custom/character.vrm\`

Se o arquivo não carregar, a Lumi deve manter o avatar procedural de teste.

## Ao pedir ajuda

Envie a mensagem completa do erro ou uma captura da janela. Antes de compartilhar, esconda chaves de API, tokens, arquivos \`.env\` e informações pessoais.
