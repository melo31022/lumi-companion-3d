# Etapas de desenvolvimento e branches

A implementação foi separada em etapas cumulativas. Cada branch \`stage/*\` preserva o estado do projeto ao final daquela etapa. A branch \`main\` contém a versão consolidada e os ajustes posteriores.

| Branch | Escopo |
| --- | --- |
| \`stage/01-foundation\` | Pacote Python 3.11.9+, janela PySide6, configurações e armazenamento local de chaves. |
| \`stage/02-character-ui\` | Interface de chat, avatar 3D procedural e carregador preparado para VRM. |
| \`stage/03-groq-memory\` | Integração Groq, personalidade, SQLite e comandos de memória. |
| \`stage/04-voice\` | Provedores TTS intercambiáveis e reprodução de áudio. |
| \`stage/05-release-tests\` | Testes, documentação, CI e workflow de release somente com código-fonte. |
| \`main\` | Versão consolidada, incluindo correções de instalação e documentação. |

## Consultar uma etapa

Com Git instalado, você pode alternar para uma branch com:

~~~bash
git switch stage/03-groq-memory
~~~

Para voltar à versão consolidada:

~~~bash
git switch main
~~~

## Cuidados ao contribuir

Não envie para o repositório:

- Chaves de API ou arquivos \`.env\`.
- Bancos de dados e histórico pessoal.
- Áudio gerado ou cache.
- Modelos VRM de terceiros sem licença compatível.

O arquivo \`.gitignore\` já exclui esses arquivos comuns, incluindo modelos \`.vrm\` colocados na pasta personalizada.
