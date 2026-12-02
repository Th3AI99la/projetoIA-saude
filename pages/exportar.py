"""Gera os arquivos públicos de apresentação a partir do painel Streamlit."""

import argparse
from contextlib import contextmanager
from html import escape
import json
from pathlib import Path
import re
from shutil import copy2, copytree
import sys
from unittest.mock import patch

import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
PAGES = RAIZ / "pages"
sys.path.insert(0, str(RAIZ))

import app
from pages.teste_ao_vivo.exportar import gerar_script
from painel_dados import Caso, Regra, carregar_painel


def iso(data):
    return data.date().isoformat()


def inline(texto):
    texto = escape(texto)
    texto = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", texto)
    return re.sub(r"\[([^]]+)\]\((https://[^)]+)\)", r'<a href="\2">\1</a>', texto)


class Html:
    """Renderiza o subconjunto de elementos usados pelas seções exportadas."""

    def __init__(self):
        self.partes = []
        self.graficos = []
        self.slot = ""

    def html(self, texto):
        self.partes.append(texto.strip())

    def subheader(self, titulo):
        self.html(f'<div data-testid="stHeading"><h3>{escape(titulo)}</h3></div>')

    def caption(self, texto):
        self.html(f'<p class="legenda-textual">{inline(texto)}</p>')

    def markdown(self, texto):
        linhas = texto.splitlines()
        if linhas and all(linha.startswith("- ") for linha in linhas):
            self.html("<ul>" + "".join(f"<li>{inline(linha[2:])}</li>" for linha in linhas) + "</ul>")
        else:
            self.html("<p>" + "<br>".join(map(inline, linhas)) + "</p>")

    def metric(self, label, value, delta=None, **_):
        complemento = f'<small class="metrica-variacao">{escape(delta)}</small>' if delta is not None else ""
        self.html(
            f'<div data-testid="stMetric"><div data-testid="stMetricLabel"><p>{escape(label)}</p></div>'
            f'<div data-testid="stMetricValue">{escape(value)}</div>{complemento}</div>'
        )

    def altair_chart(self, grafico, *, alt, **_):
        self.graficos.append(grafico)
        self.html(f'<div data-grafico="{self.slot}" role="group" aria-label="{escape(alt)}"></div>')

    @contextmanager
    def expander(self, titulo, **_):
        self.html(f'<details class="secao-expansivel"><summary>{escape(titulo)}</summary>')
        yield
        self.html("</details>")

    def columns(self, tamanhos, **_):
        filhos = [[] for _ in range(tamanhos if isinstance(tamanhos, int) else len(tamanhos))]
        pai = self.partes

        @contextmanager
        def coluna(filho):
            self.partes = filho
            try:
                yield
            finally:
                self.partes = pai

        pai.append(lambda: '<div class="painel-colunas">' + "".join(
            '<section class="painel-cartao">' + "".join(filho) + "</section>" for filho in filhos
        ) + "</div>")
        return tuple(coluna(filho) for filho in filhos)

    def renderizar(self, funcao, *args, slot=""):
        self.partes.clear()
        self.graficos.clear()
        self.slot = slot
        funcao(*args)
        return "".join(parte() if callable(parte) else parte for parte in self.partes)


def gravar_json(destino, dados):
    destino.write_text(
        json.dumps(dados, ensure_ascii=False, allow_nan=False, separators=(",", ":")), encoding="utf-8",
    )


def extrair_municipios(painel, html):
    catalogo = app.catalogo_brasoes()
    por_nome = {
        linha.municipio: str(linha.codigo_municipio)
        for linha in painel.teste[["municipio", "codigo_municipio"]].drop_duplicates().itertuples(index=False)
    }
    municipios = {}
    for bruto in painel.municipios:
        codigo = por_nome[bruto]
        brasao = None
        if codigo in catalogo:
            arquivo = f"app/static/brasoes/{codigo}.webp"
            if not (RAIZ / "static" / "brasoes" / f"{codigo}.webp").is_file():
                raise FileNotFoundError(arquivo)
            brasao = {"arquivo": arquivo, "fonte": catalogo[codigo]["fonte"]}
        municipios[codigo] = {
            "bruto": bruto,
            "nome": app.nome_municipio(bruto),
            "brasao": brasao,
            "ficha": html.renderizar(app.renderizar_perfil, codigo, brasao),
            "semanas": [iso(dia) for dia in painel.semanas(bruto)],
        }
    return municipios, por_nome


def casos_do_teste(painel):
    modelo = painel._arvore.tree_
    matriz = painel.teste[painel.entradas]
    caminhos = painel._arvore.decision_path(matriz)
    for indice, linha in enumerate(painel.teste.itertuples(index=False)):
        valores = matriz.iloc[indice]
        regras = []
        for no in caminhos.indices[caminhos.indptr[indice]:caminhos.indptr[indice + 1]]:
            atributo = modelo.feature[no]
            if atributo >= 0:
                entrada = painel.entradas[atributo]
                valor, limite = float(valores[entrada]), float(modelo.threshold[no])
                regras.append(Regra(entrada, valor, "≤" if valor <= limite else ">", limite))
        yield str(linha.codigo_municipio), Caso(
            linha.municipio, linha.semana_inicio, linha.semana_inicio + pd.Timedelta(weeks=1),
            int(linha.notificacoes_semana_atual),
            int(linha.notificacoes_semana_seguinte) if pd.notna(linha.notificacoes_semana_seguinte) else None,
            int(linha.classe_prevista), int(linha.aumento_semana_seguinte), regras,
        )


def regras_html(html, caso):
    with html.expander("Ver o caminho da árvore"):
        html.caption("Cada condição compara um valor do histórico com o limiar aprendido pela árvore.")
        if caso.regras:
            linhas = "".join(
                f"<tr><td>{i}</td><td>{escape(app.ATRIBUTOS[regra.entrada])}</td>"
                f"<td>{app.numero(regra.valor)}</td><td>{regra.operador} {app.numero(regra.limite)}</td></tr>"
                for i, regra in enumerate(caso.regras, 1)
            )
            html.html(
                '<div class="tabela-scroll"><table class="tabela-regras"><thead><tr>'
                '<th scope="col">Etapa</th><th scope="col">Entrada</th><th scope="col">Valor no caso</th>'
                '<th scope="col">Condição seguida</th></tr></thead><tbody>' + linhas + "</tbody></table></div>"
            )
        else:
            html.caption("A árvore atribuiu a classe diretamente, sem divisões.")
        html.markdown(f"**Classe na folha:** {caso.classe_prevista} — {app.ROTULOS[caso.classe_prevista]}.")


def resultado_html(html, caso, semana, referencia, seguinte):
    if caso is None:
        html.subheader("Resumo estadual")
        html.markdown(f"**{app.ESTADO_GOIAS}** · {app.periodo_semana(referencia)}")
        app.resumo_estado(semana, seguinte)
    else:
        html.subheader("Previsão e observação")
        html.markdown(f"**{app.nome_municipio(caso.municipio)}** · {app.periodo_semana(referencia)}")
        app.resultado(caso)


def copiar_recursos(destino):
    for entrada in ("pages.css", "pages.js"):
        copy2(PAGES / entrada, destino / entrada)
    interface = destino / "interface"
    interface.mkdir()
    for entrada in ("busca.js", "mapa.js", "indicadores.js", "tailwind.css"):
        copy2(app.INTERFACE / entrada, interface / entrada)
    copy2(RAIZ / "painel.css", destino / "painel.css")
    copytree(RAIZ / "static", destino / "app" / "static")
    vendor = destino / "vendor"
    vendor.mkdir()
    for nome in ("vega", "vega-lite", "vega-embed"):
        pacote = PAGES / "node_modules" / nome
        arquivo = next(pacote.glob(f"*/{nome}.min.js"))
        copy2(arquivo, vendor / arquivo.name)
        licenca = next(pacote.glob("LICENSE*"))
        copy2(licenca, vendor / f"{nome}-LICENSE.txt")
    (destino / ".nojekyll").touch()


def exportar(painel, destino):
    html = Html()
    semanas = painel.semanas(None)
    amostra = painel.teste.loc[painel.teste["semana_inicio"].eq(semanas[0])]
    primeiro_caso = painel.consultar(amostra.iloc[0].municipio, semanas[0])
    seguinte_amostra = semanas[0] + pd.Timedelta(weeks=1)
    indicadores = []
    with patch.object(app, "st", html):
        avaliacao = html.renderizar(app.avaliar, painel)
        municipios, por_nome = extrair_municipios(painel, html)
        with patch.object(app, "indicadores", lambda *, key, data: indicadores.extend(data)):
            app.cabecalho(painel)
        modelos = {"historico": app.grafico_historico(painel, None, semanas[0], seguinte_amostra).to_dict()}
        html.renderizar(app.resultado_observado, amostra, semanas[0], seguinte_amostra, primeiro_caso)
        modelos["classes"] = html.graficos[0].to_dict()
        for nome, funcao, args in (
            ("estado", app.comparacao_estado, (amostra, seguinte_amostra)),
            ("municipio", app.comparacao_municipio, (primeiro_caso,)),
        ):
            html.renderizar(funcao, *args)
            modelos[nome] = html.graficos[0].to_dict()

        por_semana = {semana: [] for semana in semanas}
        for codigo, caso in casos_do_teste(painel):
            por_semana[caso.semana_referencia].append((codigo, caso))

        pasta_semanas = destino / "semanas"
        pasta_semanas.mkdir()
        with patch.multiple(app, grafico_classes=lambda *_: None, grafico_comparativo=lambda *_: None):
            for referencia, semana in painel.teste.groupby("semana_inicio", sort=True):
                seguinte = referencia + pd.Timedelta(weeks=1)
                cidades = {}
                for codigo, caso in por_semana[referencia]:
                    cidades[codigo] = {
                        "contagem": caso.notificacoes_semana_atual, "seguinte": caso.notificacoes_semana_seguinte,
                        "prevista": caso.classe_prevista, "observada": caso.classe_observada,
                        "resultado": html.renderizar(resultado_html, html, caso, semana, referencia, seguinte),
                        "classes": html.renderizar(app.resultado_observado, semana, referencia, seguinte, caso, slot="classes"),
                        "comparacao": html.renderizar(app.comparacao_municipio, caso, slot="comparacao"),
                        "regras": html.renderizar(regras_html, html, caso),
                    }
                gravar_json(pasta_semanas / f"{iso(referencia)}.json", {
                    "cidades": cidades,
                    "estado": {
                        "resultado": html.renderizar(resultado_html, html, None, semana, referencia, seguinte),
                        "classes": html.renderizar(app.resultado_observado, semana, referencia, seguinte, None, slot="classes"),
                        "comparacao": html.renderizar(app.comparacao_estado, semana, seguinte, slot="comparacao"),
                    },
                })

    historico = {}
    intervalo = painel.historico["semana_inicio"].between(semanas[0] - pd.Timedelta(weeks=12), semanas[-1] + pd.Timedelta(weeks=1))
    for codigo, registros in painel.historico.loc[intervalo].groupby("codigo_municipio"):
        historico[str(codigo)] = [
            [iso(linha.semana_inicio), int(linha.notificacoes_semana_atual)]
            for linha in registros.itertuples(index=False)
        ]
    curiosidades = []
    for titulo, municipio, semana, icone in app.casos_e_curiosidades(painel):
        caso = painel.consultar(municipio, semana)
        futura = "—" if caso.notificacoes_semana_seguinte is None else app.inteiro(caso.notificacoes_semana_seguinte)
        curiosidades.append({
            "titulo": titulo, "codigo": por_nome[municipio], "semana": iso(semana),
            "periodo": app.periodo_semana(semana),
            "contagens": f"{app.inteiro(caso.notificacoes_semana_atual)} → {futura} notificações",
        })
    formas, limites = app.geografia()
    gravar_json(destino / "painel.json", {
        "estado": app.ESTADO_GOIAS, "municipios": municipios, "rotulos": app.ROTULOS,
        "semanas": [{"valor": iso(dia), "rotulo": app.periodo_semana(dia)} for dia in semanas],
        "inicio": iso(app.SEMANA_EXEMPLO if app.SEMANA_EXEMPLO in semanas else semanas[-1]),
        "formas": formas, "limites": limites, "historico": historico, "curiosidades": curiosidades,
        "indicadores": indicadores, "modelos": modelos,
    })
    pagina = (PAGES / "index.html").read_text(encoding="utf-8")
    for nome in ("indicadores", "busca", "mapa"):
        pagina = pagina.replace(f"%%{nome.upper()}%%", (app.INTERFACE / f"{nome}.html").read_text(encoding="utf-8"))
    (destino / "index.html").write_text(pagina.replace("%%AVALIACAO%%", avaliacao), encoding="utf-8")
    copiar_recursos(destino)
    gerar_script(painel, destino / "downloads" / "testar_dengue.py")
    print(f"{len(municipios)} municípios · {len(semanas)} semanas · {len(painel.teste)} resultados exportados")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dados", type=Path, required=True, help="CSV didático mantido localmente")
    parser.add_argument("--saida", type=Path, required=True, help="Diretório novo de publicação")
    args = parser.parse_args()
    args.saida.mkdir(parents=True, exist_ok=False)
    exportar(carregar_painel(args.dados), args.saida)
