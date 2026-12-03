# Publicar uma versão

O workflow **Source Release** cria uma GitHub Release sem anexar executáveis, instaladores ou outros binários. O GitHub gera automaticamente os arquivos-fonte para cada tag.

## Publicar pelo site do GitHub

1. Abra a aba **Actions** do repositório.
2. Selecione o workflow **Source Release**.
3. Clique em **Run workflow**.
4. Escolha a branch \`main\`.
5. Para a primeira versão, mantenha a tag \`v1.0.0\`.
6. Execute o workflow e confira a aba **Releases**.

Se uma release com a mesma tag já existir, o workflow não cria outra.

## Publicar usando Git

~~~bash
git switch main
git pull
git tag v1.0.0
git push origin v1.0.0
~~~

Para versões seguintes, use a próxima tag semântica, por exemplo \`v1.0.1\`.

## Arquivos gerados pelo GitHub

O workflow não envia nenhum asset binário. O GitHub oferece automaticamente:

- **Source code (zip)**.
- **Source code (tar.gz)**.

O TAR.GZ é um arquivo-fonte automático do GitHub; não é um executável nem um asset anexado pelo projeto. As configurações padrão de Releases não permitem ocultar apenas esse arquivo automático.
