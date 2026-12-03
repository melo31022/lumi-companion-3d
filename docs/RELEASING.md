# Publicar uma versão

O workflow **Build and Publish Release** compila os pacotes portáteis e publica os arquivos como assets de uma GitHub Release.

## Plataformas publicadas

| Asset | Plataforma-alvo |
| --- | --- |
| `Lumi-Windows-x64.zip` | Windows 10/11 x64 |
| `Lumi-Linux-x64.tar.gz` | Linux x64, glibc 2.34+ |
| `SHA256SUMS.txt` | Checksums SHA-256 dos pacotes |

**Linux ARM64 foi removido da matriz de build e não é publicado.** Windows 11 ARM64 pode tentar executar o pacote Windows x64 pela emulação do sistema; não há build nativo Windows ARM64.

Os pacotes são portáteis e incluem Python e as dependências. O usuário não precisa instalar Python. Não são instaladores MSI/DEB/RPM: são arquivos compactados com a pasta executável.

## Executar o workflow

1. Abra a aba **Actions** do repositório.
2. Selecione **Build and Publish Release**.
3. Clique em **Run workflow**.
4. Escolha a branch `main`.
5. Informe a tag da versão, por exemplo `v1.0.2`.
6. Execute o workflow.

O workflow compila Windows x64 e Linux x64. A publicação só acontece quando os dois builds terminam com sucesso. Os checksums são gerados depois do download dos pacotes.

A versão `v1.0.1` é a revisão que remove o pacote Linux ARM64 e aplica as otimizações iniciais de desempenho e cache.

## Verificação dos arquivos

Antes da publicação, o workflow verifica a presença do executável, do visualizador 3D e do processo Qt WebEngine. A etapa de publicação rejeita qualquer artefato cujo nome indique ARM64 e gera `SHA256SUMS.txt`.

O GitHub também gera automaticamente os arquivos **Source code (zip)** e **Source code (tar.gz)** para a tag. Eles contêm o código-fonte e não são executáveis.

## Observação sobre o tamanho

O Qt WebEngine inclui o runtime baseado em Chromium usado para renderizar o avatar 3D. Por isso, os pacotes portáteis podem ter algumas centenas de megabytes. Não remova os arquivos do WebEngine para tentar reduzir o ZIP: isso impede a abertura do painel 3D.
