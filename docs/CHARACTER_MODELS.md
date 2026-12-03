# Modelos de personagem

## Personagem cúbico padrão

Quando nenhum VRM personalizado é encontrado, a Lumi cria um personagem humanoide 3D procedural inspirado em personagens geométricos de jogos:

- Cabeça, tronco, braços, mãos, pernas e calçados em formas de bloco.
- Cabelo em blocos, rosto, olhos, sobrancelhas e boca.
- Roupa estilizada com detalhes simples.
- Movimento de idle, gestos discretos, piscadas e movimento da boca durante o áudio.
- Expressões neutral, happy, sad, angry, surprised e thinking.

O personagem é criado pelo Three.js no navegador embutido. Não exige baixar um modelo externo.

## Adicionar um modelo VRM

1. Obtenha um modelo VRM que você tenha permissão para usar.
2. Confira se o arquivo é compatível com VRM 0.x ou VRM 1.0.
3. Renomeie o arquivo para `character.vrm`.
4. Coloque-o no caminho correspondente:

**Windows:**

~~~text
%APPDATA%\Lumi\characters\custom\character.vrm
~~~

**Linux:**

~~~text
~/.config/Lumi/characters/custom/character.vrm
~~~

5. Crie as pastas se necessário.
6. Feche e abra a Lumi novamente.

O projeto não distribui modelos de personagem de terceiros. Confira a licença e as permissões do criador antes de utilizar um modelo externo.

## Emoções e movimento da boca

O controlador trabalha com neutral, happy, sad, angry, surprised e thinking.

Nem todo VRM implementa todas as expressões. O visualizador tenta associar as emoções aos presets disponíveis; o resultado pode variar entre modelos.

Durante a fala, o visualizador tenta usar o preset de boca `aa`. A sincronização atual é aproximada, não uma animação labial precisa por fonema.

## Desempenho

Em computadores com memória ou GPU limitadas, prefira modelos leves, texturas otimizadas e poucos acessórios. O visualizador usa Three.js dentro do Qt WebEngine e carrega os módulos JavaScript de um CDN.
