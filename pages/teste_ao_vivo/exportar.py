"""Empacota a árvore treinada em um script Python independente."""

from pathlib import Path
from pprint import pformat

import pandas as pd

from app import ATRIBUTOS, nome_municipio


def gerar_script(painel, destino):
    arvore = painel._arvore
    estrutura = arvore.tree_
    nos = []
    for i, entrada in enumerate(estrutura.feature):
        if entrada < 0:
            nos.append(int(arvore.classes_[estrutura.value[i][0].argmax()]))
        else:
            nos.append((int(entrada), float(estrutura.threshold[i]),
                        int(estrutura.children_left[i]), int(estrutura.children_right[i])))
    modelo = {"entradas": painel.entradas, "rotulos": [ATRIBUTOS[e] for e in painel.entradas], "nos": nos}
    exemplo = painel.teste.loc[
        painel.teste["municipio"].eq("TRINDADE") & painel.teste["semana_inicio"].eq(pd.Timestamp("2025-01-13"))
    ]
    linha = (painel.teste if exemplo.empty else exemplo).iloc[0]
    semana = linha["semana_inicio"]
    caso = painel.consultar(linha["municipio"], semana)
    demonstracao = {
        "nome": f"{nome_municipio(caso.municipio)} · exemplo do teste histórico",
        "municipio": nome_municipio(caso.municipio),
        "semana": semana.date().isoformat(),
        "notificacoes": [caso.notificacoes_semana_atual]
        + [int(linha[f"notificacoes_semana_menos_{i}"]) for i in range(1, 5)],
        "seguinte": caso.notificacoes_semana_seguinte,
        "prevista": caso.classe_prevista,
        "observada": caso.classe_observada,
    }
    template = Path(__file__).with_name("testar_dengue.py.in").read_text(encoding="utf-8")
    programa = template.replace("__MODELO_EXPORTADO__", pformat(modelo, sort_dicts=False))
    programa = programa.replace("__CASO_EXPORTADO__", pformat(demonstracao, sort_dicts=False))
    compile(programa, str(destino), "exec")
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_text(programa, encoding="utf-8", newline="\n")
