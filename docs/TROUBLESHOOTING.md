# Solução de problemas

## O arquivo INICIAR_LUMI.bat não encontra Python

Isso se aplica à instalação pelo código-fonte. Os pacotes portáteis da página Releases não precisam de Python instalado.

Para executar pelo código-fonte, abra o PowerShell e digite python --version. A versão precisa ser 3.11.9 ou superior. Se o comando não funcionar, instale Python e habilite a opção de adicionar Python ao PATH.

## O pacote portátil do Windows não abre

- Extraia o ZIP inteiro antes de executar Lumi.exe.
- Não mova Lumi.exe para fora da pasta Lumi: os arquivos internos precisam permanecer juntos.
- Tente executar INICIAR_LUMI.bat.
- Confira se o Windows colocou o arquivo em quarentena ou exibiu um aviso de segurança. Baixe os arquivos somente da página oficial de Releases.

Em Windows 11 ARM64, use o pacote Windows x64 pela emulação do sistema. Windows 10 ARM não é suportado por esse pacote.

## O pacote Linux não inicia

- Esta versão oferece pacote Linux x64, não ARM64.
- Extraia o TAR.GZ inteiro.
- Execute ./INICIAR_LUMI.sh dentro da pasta Lumi.
- O sistema precisa de glibc 2.34 ou superior.
- A distribuição pode precisar de bibliotecas de sistema para janela, áudio, OpenGL e X11/Wayland.

## O painel 3D fica vazio

O visualizador carrega Three.js e three-vrm do CDN jsDelivr. Verifique sua conexão com a internet e se a rede não bloqueia esse domínio. Drivers gráficos ou suporte a WebGL também podem afetar a exibição.

## Um modelo 3D não carrega

1. Confira se a extensão é VRM, GLB, glTF, FBX, OBJ ou STL.
2. Verifique se o arquivo não está corrompido e se ele abre em outro visualizador 3D.
3. Para glTF, FBX e OBJ, mantenha texturas, arquivos BIN e materiais na mesma pasta do modelo antes de importar.
4. Para OBJ com materiais, confirme se existe um arquivo MTL com o mesmo nome-base.
5. Reduza modelos muito grandes e texturas de resolução excessiva.
6. Tente exportar novamente para GLB se o formato original não for exibido corretamente.

O limite da importação é 512 MB. A importação copia o arquivo para a pasta de dados da Lumi; se não houver espaço livre suficiente, libere espaço e tente novamente.

## A câmera enquadra o modelo incorretamente

A Lumi calcula automaticamente escala e posição, mas a orientação frontal varia entre modelos. Se o personagem aparecer de costas ou de lado, ajuste a orientação no programa 3D e exporte novamente para GLB/glTF.

## O contexto personalizado não parece surtir efeito

- Abra Configurações e confirme o texto no campo Contexto personalizado da IA.
- Clique em Salvar antes de fechar a janela.
- O limite é 8.000 caracteres.
- O texto é combinado com a personalidade e as regras centrais da Lumi; ele não substitui essas instruções.

## A Lumi não responde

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

## Ao pedir ajuda

Envie a mensagem completa do erro ou uma captura da janela. Antes de compartilhar, esconda chaves de API, tokens, arquivos .env e informações pessoais.
