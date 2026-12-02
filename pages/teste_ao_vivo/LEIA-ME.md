# Teste ao vivo da árvore de dengue

Abra o terminal na pasta do arquivo `testar_dengue.py`. Use Python 3.10 ou mais recente. O script usa apenas a biblioteca padrão do Python.

## Executar o exemplo de Trindade

```powershell
python testar_dengue.py
```

O exemplo usa a semana de 13 a 19 de janeiro de 2025. A árvore é executada na hora, exibe as decisões que percorreu e compara o resultado com a previsão do painel.

## Simular com outras contagens

```powershell
python testar_dengue.py simular
```

Informe a segunda-feira da semana analisada, no formato `AAAA-MM-DD`, e as cinco contagens, começando pela semana analisada e seguindo para as quatro anteriores, da mais recente à mais antiga. Se souber a contagem da semana seguinte, informe-a para comparar a previsão com o resultado observado.

A soma das últimas quatro semanas inclui a semana analisada e as três anteriores. A média anterior usa apenas as quatro semanas anteriores, como no modelo do painel.

O mesmo exemplo de Trindade pode ser executado com argumentos.

```powershell
python testar_dengue.py simular --semana 2025-01-13 --notificacoes 53 50 47 37 48 --observado 70
```

## Conferir um caso publicado

```powershell
python testar_dengue.py conferir-site --municipio "Trindade" --semana 2025-01-13
```

Com conexão à internet, o script busca o histórico no painel, recalcula a previsão e confere se o resultado coincide com a classe publicada. Use uma semana disponível no seletor do painel. O código IBGE de seis dígitos também é aceito. [Painel de dengue em Goiás](https://th3ai99la.github.io/projetoIA-saude/)
