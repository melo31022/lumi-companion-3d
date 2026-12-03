# Modelos de personagem

## Avatar de teste automático

Quando nenhum modelo personalizado é encontrado, a Lumi cria um avatar 3D procedural dentro do visualizador. Ele é formado por geometrias simples e serve para testar:

- A janela e a câmera 3D.
- A comunicação entre Python e o visualizador.
- As mudanças de emoção.
- O movimento aproximado da boca durante a reprodução de voz.

Esse avatar é provisório e não representa o visual anime final planejado.

## Adicionar um modelo VRM

1. Obtenha um modelo VRM que você tenha permissão para usar.
2. Confira se o arquivo é compatível com VRM 0.x ou VRM 1.0.
3. Renomeie o arquivo para character.vrm.
4. Coloque-o no caminho correspondente ao seu sistema:

**Windows:**

~~~text
%APPDATA%\Lumi\characters\custom\character.vrm
~~~

**Linux:**

~~~text
~/.config/Lumi/characters/custom/character.vrm
~~~

5. Crie as pastas se elas ainda não existirem.
6. Feche e abra a Lumi novamente.

O projeto não distribui modelos de personagem de terceiros. Confira a licença do modelo e as permissões do criador antes de utilizá-lo.

## Emoções e movimento da boca

O controlador trabalha com estas emoções: neutral, happy, sad, angry, surprised e thinking.

Nem todo VRM implementa todas as expressões. O visualizador tenta associar as emoções aos presets disponíveis; por isso, o resultado pode variar entre modelos.

Durante a fala, o visualizador tenta usar o preset de boca aa. A sincronização atual é aproximada, não uma animação labial precisa por fonema.

## Desempenho

Em computadores com memória ou GPU limitadas, prefira modelos leves, texturas otimizadas e poucos acessórios. O visualizador usa Three.js dentro do Qt WebEngine e carrega os módulos JavaScript de um CDN.
