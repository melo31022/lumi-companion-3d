# Publicar uma versão

O workflow **Build and Publish Release** compila três pacotes portáteis e publica os arquivos como assets de uma GitHub Release.

## Pacotes gerados

| Asset | Plataforma-alvo |
| --- | --- |
| Lumi-Windows-x64.zip | Windows 10/11 x64 |
| Lumi-Linux-x64.tar.gz | Linux x64, glibc 2.34+ |
| Lumi-Linux-ARM64.tar.gz | Linux ARM64, glibc 2.39+ |

O pacote Windows contém Lumi.exe e um iniciador BAT. Os pacotes Linux contêm o executável Lumi e INICIAR_LUMI.sh. Os pacotes incluem o runtime Python e as dependências, então o usuário final não precisa instalar Python.

**Windows 11 ARM64:** use o pacote Windows x64, que roda pela emulação x64 integrada ao Windows 11. Não há build nativo ARM64 do Windows nesta versão, pois a dependência Qt WebEngine não fornece os módulos nativos ARM64 necessários. Windows 10 ARM não oferece emulação x64.

## Publicar pelo site do GitHub

1. Abra a aba Actions do repositório.
2. Selecione Build and Publish Release.
3. Clique em Run workflow.
4. Escolha a branch main.
5. Informe a tag da versão. Para a primeira publicação, use v1.0.0.
6. Execute o workflow.

O GitHub compilará Windows x64, Linux x64 e Linux ARM64. A etapa de publicação só será executada se todas as três compilações forem concluídas. Os arquivos e os checksums SHA-256 aparecerão na página Releases.

## Publicar usando Git

~~~bash
git switch main
git pull
git tag v1.0.0
git push origin v1.0.0
~~~

Para versões seguintes, use a próxima tag semântica, por exemplo v1.0.1.

## Arquivos gerados pelo GitHub

A Release contém os três pacotes listados acima e SHA256SUMS.txt. O GitHub também gera automaticamente Source code (zip) e Source code (tar.gz) para a tag. Esses dois arquivos automáticos são arquivos-fonte, não executáveis.
