# Painel de apresentação no GitHub Pages

O exportador usa a mesma base, o mesmo treinamento e os mesmos textos do painel Streamlit. Cada arquivo em `semanas/` reúne as previsões, os resultados observados e os caminhos da árvore para uma semana do teste. O navegador carrega os dados dessa semana ao selecionar o período. A aplicação também leva o histórico usado nos gráficos, as métricas de avaliação, a malha, a bandeira, os brasões e as fichas municipais.

## Gerar e conferir a publicação

A partir da raiz da cópia de trabalho, com o Python e as dependências de `requirements-painel.txt` instalados, execute os comandos abaixo em PowerShell. Ajuste o caminho do CSV e use um diretório de saída novo a cada exportação.

```powershell
npm ci --prefix pages
python pages/exportar.py --dados 'D:\Thalles\ProjetoIA\000.Dev\projetoIA-saude\rafa\01_saude_dengue.csv' --saida 'historico/publicacao/projetoIA-saude'
python -m http.server 8502 --bind 127.0.0.1 --directory 'historico/publicacao'
```

Abra o [painel de prévia](http://127.0.0.1:8502/projetoIA-saude/). Na publicação, a raiz de `gh-pages` recebe o conteúdo de `historico/publicacao/projetoIA-saude`, com o `.nojekyll` gerado. O GitHub Pages publica essa branch a partir da raiz. O código-fonte do exportador fica em `pages-apresentacao`. Para atualizar a demonstração, gere uma nova saída e use o conteúdo validado em um commit de atualização em `gh-pages`.

O CSV didático, os relatórios, as capturas e os insumos de treinamento ficam na cópia local. Os JSON publicados contêm os resultados agregados e os valores exibidos no painel.

A exportação também gera `downloads/testar_dengue.py` com a mesma árvore, pronto para uso com a biblioteca padrão do Python. O link fica em **Avaliação do modelo**, na seção **Teste ao vivo da árvore**. [Como executar o teste](teste_ao_vivo/LEIA-ME.md)
