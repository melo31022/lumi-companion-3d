# Modelos de personagem

## Personagem cúbico padrão

Quando nenhum modelo personalizado está selecionado, a Lumi cria um personagem humanoide 3D procedural inspirado em personagens geométricos de jogos:

- Cabeça, tronco, braços, mãos, pernas e calçados em formas de bloco.
- Cabelo em blocos, rosto, olhos, sobrancelhas e boca.
- Roupa estilizada com detalhes simples.
- Movimento idle, gestos discretos, piscadas e movimento da boca durante o áudio.

## Importar um modelo pela interface

1. Abra a Lumi.
2. Clique em **Trocar modelo** abaixo do personagem, ou abra **Configurações**.
3. Na seção **Personagem 3D**, clique em **Importar modelo 3D**.
4. Selecione o arquivo.
5. Aguarde a cópia e o carregamento do modelo.

A Lumi salva o arquivo importado na pasta de dados do aplicativo e memoriza o caminho. Você não precisa manter o arquivo original no mesmo lugar.

Também é possível voltar ao personagem cúbico por Configurações → **Usar personagem padrão**.

## Formatos aceitos

| Extensão | Recursos e observações |
| --- | --- |
| .vrm | Personagem humanoide VRM 0.x/1.0. Pode oferecer expressões e dados de avatar. |
| .glb | glTF binário. Recomendado para modelos com texturas e materiais incorporados. |
| .gltf | glTF JSON. A Lumi copia a pasta para preservar arquivos externos como buffers e texturas. |
| .fbx | FBX. Animações podem ser reproduzidas quando presentes e compatíveis. A pasta original é copiada para preservar texturas. |
| .obj | Geometria OBJ. Um arquivo MTL com o mesmo nome-base é carregado quando existe. A pasta original é copiada para preservar materiais e texturas. |
| .stl | Geometria STL com material simples. Não inclui materiais ou animações complexas. |

O limite de importação é **512 MB**. A Lumi não suporta todos os formatos 3D existentes e não converte arquivos. Para um formato não listado, exporte pelo programa de modelagem para GLB ou glTF.

## Materiais e arquivos auxiliares

- **GLB e VRM:** normalmente carregam geometria e texturas incorporadas no arquivo.
- **glTF:** pode referenciar arquivos BIN e imagens externas. A Lumi copia a pasta para manter os caminhos relativos.
- **FBX:** pode referenciar texturas externas. A Lumi copia a pasta original.
- **OBJ:** pode depender de um MTL e de imagens. A Lumi procura um MTL com o mesmo nome-base e copia a pasta.

Mantenha os arquivos auxiliares dentro da mesma pasta do modelo antes de importar. Se uma textura estiver fora dela ou usar caminho absoluto de outro computador, o visualizador pode não encontrá-la.

## Como a câmera enquadra o modelo

Depois do carregamento, a Lumi calcula o volume do objeto e ajusta a escala, centralização horizontal e posição do chão. Isso evita que modelos muito pequenos ou muito grandes apareçam fora da câmera. A frente do personagem pode variar: alguns modelos podem precisar ser reexportados com a orientação frontal voltada para +Z.

## Desempenho

Em computadores com memória ou GPU limitadas, prefira GLB leves, texturas otimizadas e poucos acessórios. Modelos de alta contagem de polígonos, texturas 4K/8K ou várias animações podem deixar o painel 3D lento.

## Expressões e animações

O controlador trabalha com neutral, happy, sad, angry, surprised e thinking.

- Os presets de expressão e a sincronização aproximada da boca são aplicados quando o modelo VRM oferece os recursos correspondentes.
- GLB/glTF e FBX podem reproduzir a primeira animação incluída no arquivo.
- OBJ e STL são formatos de geometria e não fornecem rig ou expressões por conta própria.

Use somente modelos que você tenha permissão para utilizar e confira a licença do criador.
