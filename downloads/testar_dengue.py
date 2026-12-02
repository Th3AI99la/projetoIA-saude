"""Teste executável da árvore de decisão do projeto Dengue em Goiás."""

import argparse
from datetime import date, timedelta
import json
import math
import struct
import unicodedata
from urllib.request import urlopen


SITE = "https://th3ai99la.github.io/projetoIA-saude/"
ROTULOS = {0: "Sem aumento relevante", 1: "Aumento relevante"}
MODELO = {'entradas': ['notificacoes_semana_atual',
              'notificacoes_semana_menos_1',
              'notificacoes_semana_menos_2',
              'notificacoes_semana_menos_3',
              'notificacoes_semana_menos_4',
              'semana_ano',
              'notificacoes_ultimas_4_semanas',
              'diferenca_semanal',
              'razao_media_anterior'],
 'rotulos': ['Notificações na semana analisada',
             'Notificações de 1 semana atrás',
             'Notificações de 2 semanas atrás',
             'Notificações de 3 semanas atrás',
             'Notificações de 4 semanas atrás',
             'Número da semana ISO',
             'Soma das últimas 4 semanas',
             'Diferença para a semana anterior',
             'Notificações da semana analisada ÷ (média das 4 semanas '
             'anteriores + 1)'],
 'nos': [(6, 4.5, 1, 182),
         (6, 1.5, 2, 85),
         (5, 19.5, 3, 40),
         (6, 0.5, 4, 19),
         (4, 2.5, 5, 18),
         (5, 3.5, 6, 11),
         (5, 1.5, 7, 8),
         0,
         (4, 0.5, 9, 10),
         0,
         0,
         (5, 13.5, 12, 15),
         (5, 4.5, 13, 14),
         0,
         0,
         (5, 15.5, 16, 17),
         0,
         0,
         1,
         (4, 1.5, 20, 35),
         (2, 0.5, 21, 28),
         (5, 16.5, 22, 25),
         (5, 14.5, 23, 24),
         0,
         0,
         (5, 18.5, 26, 27),
         0,
         0,
         (5, 6.5, 29, 32),
         (5, 3.5, 30, 31),
         0,
         0,
         (5, 10.5, 33, 34),
         0,
         0,
         (3, 0.5, 36, 39),
         (4, 2.5, 37, 38),
         0,
         0,
         1,
         (6, 0.5, 41, 60),
         (5, 45.5, 42, 53),
         (4, 1.5, 43, 48),
         (5, 20.5, 44, 45),
         0,
         (4, 0.5, 46, 47),
         0,
         0,
         (5, 37.5, 49, 52),
         (5, 33.5, 50, 51),
         0,
         0,
         0,
         (5, 52.5, 54, 59),
         (5, 51.5, 55, 58),
         (5, 49.5, 56, 57),
         0,
         0,
         0,
         0,
         (5, 45.5, 61, 76),
         (4, 0.5, 62, 69),
         (7, -0.5, 63, 66),
         (5, 23.5, 64, 65),
         0,
         0,
         (5, 36.5, 67, 68),
         0,
         0,
         (5, 37.5, 70, 73),
         (5, 28.5, 71, 72),
         0,
         0,
         (7, -0.5, 74, 75),
         0,
         0,
         (4, 1.5, 77, 84),
         (5, 51.5, 78, 81),
         (5, 48.5, 79, 80),
         0,
         0,
         (2, 0.5, 82, 83),
         0,
         0,
         1,
         (5, 12.5, 86, 127),
         (4, 0.5, 87, 106),
         (6, 2.5, 88, 97),
         (3, 1.5, 89, 96),
         (5, 3.5, 90, 93),
         (8, 0.4000000059604645, 91, 92),
         1,
         0,
         (5, 9.5, 94, 95),
         0,
         0,
         1,
         (8, 2.700000047683716, 98, 105),
         (5, 5.5, 99, 102),
         (8, 0.6190476417541504, 100, 101),
         0,
         0,
         (2, 0.5, 103, 104),
         1,
         1,
         0,
         (7, 0.5, 107, 120),
         (6, 3.5, 108, 115),
         (4, 1.5, 109, 112),
         (2, 0.5, 110, 111),
         0,
         1,
         (5, 7.5, 113, 114),
         1,
         1,
         (3, 1.5, 116, 119),
         (8, 0.42222222685813904, 117, 118),
         1,
         1,
         0,
         (4, 2.5, 121, 126),
         (5, 5.5, 122, 123),
         1,
         (3, 0.5, 124, 125),
         0,
         0,
         1,
         (5, 41.5, 128, 159),
         (5, 25.5, 129, 144),
         (8, 0.4722222238779068, 130, 137),
         (3, 0.5, 131, 134),
         (4, 0.5, 132, 133),
         0,
         1,
         (6, 3.5, 135, 136),
         0,
         0,
         (6, 3.5, 138, 141),
         (5, 19.5, 139, 140),
         0,
         0,
         (3, 0.5, 142, 143),
         0,
         0,
         (1, 0.5, 145, 152),
         (4, 3.5, 146, 149),
         (5, 26.5, 147, 148),
         0,
         0,
         (3, 1.5, 150, 151),
         0,
         0,
         (7, 0.5, 153, 156),
         (5, 40.5, 154, 155),
         0,
         0,
         (5, 34.5, 157, 158),
         0,
         0,
         (7, -0.5, 160, 167),
         (5, 51.5, 161, 166),
         (5, 50.5, 162, 165),
         (5, 47.5, 163, 164),
         0,
         1,
         0,
         1,
         (6, 2.5, 168, 175),
         (5, 50.5, 169, 172),
         (5, 45.5, 170, 171),
         0,
         0,
         (2, 0.5, 173, 174),
         1,
         0,
         (8, 0.3818181902170181, 176, 179),
         (5, 47.5, 177, 178),
         1,
         0,
         (6, 3.5, 180, 181),
         0,
         0,
         (7, -2.5, 183, 262),
         (5, 16.5, 184, 217),
         (6, 11.5, 185, 194),
         (3, 0.5, 186, 189),
         (8, 0.27619048953056335, 187, 188),
         1,
         1,
         (8, 0.22875817120075226, 190, 193),
         (3, 1.5, 191, 192),
         1,
         1,
         1,
         (8, 0.9259029924869537, 195, 208),
         (6, 31.5, 196, 201),
         (4, 0.5, 197, 198),
         1,
         (0, 2.5, 199, 200),
         1,
         1,
         (8, 0.42206478118896484, 202, 205),
         (8, 0.21680375933647156, 203, 204),
         1,
         1,
         (4, 22.5, 206, 207),
         1,
         1,
         (6, 779.5, 209, 216),
         (5, 12.5, 210, 213),
         (7, -4.5, 211, 212),
         1,
         1,
         (8, 1.0462585091590881, 214, 215),
         1,
         1,
         1,
         (0, 71.5, 218, 249),
         (7, -5.5, 219, 234),
         (0, 12.5, 220, 227),
         (7, -10.5, 221, 224),
         (8, 0.45113420486450195, 222, 223),
         1,
         1,
         (5, 28.5, 225, 226),
         1,
         1,
         (5, 30.5, 228, 231),
         (7, -24.5, 229, 230),
         1,
         1,
         (3, 20.5, 232, 233),
         1,
         1,
         (5, 40.5, 235, 242),
         (8, 0.8155706822872162, 236, 239),
         (6, 7.5, 237, 238),
         1,
         1,
         (3, 7.5, 240, 241),
         0,
         1,
         (4, 4.5, 243, 246),
         (5, 48.5, 244, 245),
         1,
         1,
         (8, 0.606617659330368, 247, 248),
         1,
         1,
         (5, 29.5, 250, 259),
         (0, 115.5, 251, 254),
         (8, 0.7502242922782898, 252, 253),
         1,
         0,
         (2, 351.5, 255, 258),
         (4, 184.5, 256, 257),
         0,
         0,
         0,
         (1, 184.0, 260, 261),
         1,
         1,
         (6, 10.5, 263, 318),
         (5, 18.5, 264, 291),
         (8, 0.8730158805847168, 265, 278),
         (5, 4.5, 266, 271),
         (8, 0.3205128312110901, 267, 268),
         1,
         (8, 0.4722222238779068, 269, 270),
         1,
         1,
         (7, -1.5, 272, 275),
         (6, 7.5, 273, 274),
         1,
         1,
         (2, 4.5, 276, 277),
         1,
         1,
         (5, 14.5, 279, 286),
         (4, 1.5, 280, 283),
         (3, 2.5, 281, 282),
         1,
         0,
         (3, 0.5, 284, 285),
         1,
         1,
         (8, 1.1168831586837769, 287, 288),
         1,
         (6, 7.5, 289, 290),
         0,
         0,
         (5, 42.5, 292, 305),
         (8, 0.9059829115867615, 293, 300),
         (5, 32.5, 294, 297),
         (2, 0.5, 295, 296),
         0,
         0,
         (4, 1.5, 298, 299),
         0,
         1,
         (3, 2.5, 301, 304),
         (2, 2.5, 302, 303),
         0,
         0,
         0,
         (8, 0.5523809790611267, 306, 311),
         (5, 51.5, 307, 310),
         (5, 48.5, 308, 309),
         1,
         1,
         1,
         (1, 1.5, 312, 315),
         (8, 2.253968358039856, 313, 314),
         0,
         1,
         (5, 45.5, 316, 317),
         1,
         0,
         (5, 18.5, 319, 344),
         (7, 7.5, 320, 335),
         (2, 3.5, 321, 328),
         (7, 3.5, 322, 325),
         (1, 4.5, 323, 324),
         1,
         1,
         (0, 6.5, 326, 327),
         0,
         1,
         (8, 0.9759001135826111, 329, 332),
         (6, 88.0, 330, 331),
         1,
         1,
         (6, 16.5, 333, 334),
         0,
         1,
         (1, 374.5, 336, 343),
         (2, 5.5, 337, 340),
         (8, 3.542483687400818, 338, 339),
         1,
         0,
         (5, 12.5, 341, 342),
         1,
         1,
         0,
         (5, 43.5, 345, 360),
         (8, 0.6439364850521088, 346, 353),
         (3, 8.5, 347, 350),
         (7, -0.5, 348, 349),
         1,
         1,
         (7, 4.5, 351, 352),
         1,
         0,
         (3, 151.0, 354, 357),
         (5, 33.5, 355, 356),
         0,
         1,
         (8, 1.072376787662506, 358, 359),
         0,
         0,
         (8, 0.9102416634559631, 361, 368),
         (3, 4.5, 362, 365),
         (5, 49.5, 363, 364),
         1,
         1,
         (8, 0.739935576915741, 366, 367),
         1,
         1,
         (8, 1.2815093994140625, 369, 372),
         (8, 1.1261363625526428, 370, 371),
         1,
         1,
         (1, 5.5, 373, 374),
         1,
         1]}
DEMONSTRACAO = {'nome': 'Trindade · exemplo do teste histórico',
 'municipio': 'Trindade',
 'semana': '2025-01-13',
 'notificacoes': [53, 50, 47, 37, 48],
 'seguinte': 70,
 'prevista': 1,
 'observada': 1}


def segunda_feira(texto):
    try:
        dia = date.fromisoformat(texto)
        if dia.isoformat() != texto or dia.weekday() != 0:
            raise ValueError()
        dia + timedelta(days=13)
    except (ValueError, OverflowError):
        raise argparse.ArgumentTypeError("informe uma segunda-feira válida no formato AAAA-MM-DD") from None
    return dia


def contagem(texto):
    try:
        valor = int(texto)
        if valor < 0:
            raise ValueError()
    except ValueError:
        raise argparse.ArgumentTypeError("a contagem deve ser um número inteiro maior ou igual a zero") from None
    return valor


def calcular_entradas(semana, notificacoes):
    atual, *anteriores = notificacoes
    media_anterior = sum(anteriores) / 4
    return {
        "notificacoes_semana_atual": atual,
        **{f"notificacoes_semana_menos_{i}": total for i, total in enumerate(anteriores, 1)},
        "semana_ano": semana.isocalendar().week,
        "notificacoes_ultimas_4_semanas": atual + sum(anteriores[:3]),
        "diferenca_semanal": atual - anteriores[0],
        "razao_media_anterior": atual / (media_anterior + 1),
    }


def prever(semana, notificacoes):
    entradas = calcular_entradas(semana, notificacoes)
    # O scikit-learn converte as entradas em float32 antes de percorrer a árvore.
    valores = [struct.unpack("=f", struct.pack("=f", float(entradas[nome])))[0] for nome in MODELO["entradas"]]
    if not all(math.isfinite(valor) for valor in valores):
        raise ValueError("a contagem ultrapassa o limite numérico da árvore")
    no = 0
    caminho = []
    while isinstance(MODELO["nos"][no], tuple):
        entrada, limite, esquerda, direita = MODELO["nos"][no]
        esquerda_escolhida = valores[entrada] <= limite
        caminho.append((
            MODELO["rotulos"][entrada],
            entradas[MODELO["entradas"][entrada]],
            "≤" if esquerda_escolhida else ">",
            limite,
        ))
        no = esquerda if esquerda_escolhida else direita
    return MODELO["nos"][no], caminho


def observar(atual, seguinte):
    diferenca = seguinte - atual
    return int(diferenca >= 3 and 4 * diferenca >= max(atual, 1))


def intervalo(inicio):
    fim = inicio + timedelta(days=6)
    return f"{inicio:%d/%m/%Y} a {fim:%d/%m/%Y}"


def numero(valor):
    return f"{valor:.4f}".rstrip("0").rstrip(".").replace(".", ",")


def mostrar(cidade, semana, notificacoes, seguinte=None, observado=None):
    prevista, caminho = prever(semana, notificacoes)
    print(f"\n{cidade}")
    print(f"Semana analisada  {intervalo(semana)}")
    print(f"Semana prevista  {intervalo(semana + timedelta(days=7))}")
    print(f"Notificações da semana analisada: {notificacoes[0]}")
    print("Quatro semanas anteriores, da mais recente à mais antiga: " + ", ".join(map(str, notificacoes[1:])))
    print(f"\nPrevisão da árvore: {ROTULOS[prevista]}")
    print("\nCaminho da árvore")
    for i, (entrada, valor, operador, limite) in enumerate(caminho, 1):
        print(f"  {i}. {entrada} ({numero(valor)} {operador} {numero(limite)})")
    if seguinte is not None:
        print(f"\nNotificações da semana seguinte: {seguinte}")
        observado = observar(notificacoes[0], seguinte) if observado is None else observado
    if observado is not None:
        print(f"Resultado observado: {ROTULOS[observado]}")
        status = "Acerto" if prevista == observado else "Falso negativo" if observado == 1 else "Falso positivo"
        print(f"Comparação com a observação: {status}")
    return prevista


def normalizar(texto):
    limpo = unicodedata.normalize("NFD", texto.casefold())
    return "".join(letra for letra in limpo if not unicodedata.combining(letra)).strip()


def ler_site(arquivo):
    with urlopen(SITE + arquivo, timeout=15) as resposta:
        return json.load(resposta)


def conferir_previsao(calculada, publicada):
    if calculada == publicada:
        print(f"\nConferência concluída. A previsão coincide com a do painel ({ROTULOS[publicada]}).")
        return 0
    print(f"\nDivergência. O painel prevê {ROTULOS[publicada]}.")
    return 1


def conferir_site(nome, semana):
    painel = ler_site("painel.json")
    consulta = normalizar(nome)
    municipios = painel["municipios"]
    codigo = next(
        (id_ibge for id_ibge, cidade in municipios.items()
         if consulta in (id_ibge, normalizar(cidade["nome"]), normalizar(cidade["bruto"]))),
        None,
    )
    if codigo is None:
        raise ValueError(f"município desconhecido no painel: {nome}")
    cidade = municipios[codigo]
    if semana.isoformat() not in cidade["semanas"]:
        raise ValueError(f"a semana {semana} está fora do recorte publicado para {cidade['nome']}")
    serie = dict(painel["historico"][codigo])
    try:
        notificacoes = [serie[(semana - timedelta(weeks=i)).isoformat()] for i in range(5)]
    except KeyError:
        raise ValueError("o painel não tem as cinco semanas de histórico desse caso") from None
    caso = ler_site(f"semanas/{semana.isoformat()}.json")["cidades"][codigo]
    if notificacoes[0] != caso["contagem"]:
        raise ValueError("a contagem da semana analisada diverge entre os arquivos publicados")
    calculada = mostrar(cidade["nome"], semana, notificacoes, caso["seguinte"], caso["observada"])
    return conferir_previsao(calculada, caso["prevista"])


def perguntar(mensagem, converter):
    while True:
        try:
            return converter(input(mensagem).strip())
        except argparse.ArgumentTypeError as erro:
            print(erro)


def criar_parser():
    parser = argparse.ArgumentParser(description=__doc__)
    comandos = parser.add_subparsers(dest="comando")
    comandos.add_parser("demo", help="executa um caso histórico sem internet")
    simulacao = comandos.add_parser("simular", help="executa a árvore com contagens informadas por você")
    simulacao.add_argument("--semana", type=segunda_feira, metavar="AAAA-MM-DD", help="segunda-feira da semana analisada")
    simulacao.add_argument(
        "--notificacoes", nargs=5, type=contagem, metavar=("ATUAL", "ANT1", "ANT2", "ANT3", "ANT4"),
        help="contagem atual e as quatro anteriores, da mais recente à mais antiga",
    )
    simulacao.add_argument("--observado", type=contagem, help="informe a contagem da semana seguinte para comparar")
    online = comandos.add_parser("conferir-site", help="busca o caso publicado e recalcula sua previsão")
    online.add_argument("--municipio", default=DEMONSTRACAO["municipio"], help="nome ou código IBGE de seis dígitos")
    online.add_argument("--semana", type=segunda_feira, default=DEMONSTRACAO["semana"], metavar="AAAA-MM-DD")
    return parser


def main():
    parser = criar_parser()
    args = parser.parse_args()
    try:
        if args.comando == "simular":
            semana = args.semana or perguntar("Segunda-feira da semana analisada (AAAA-MM-DD): ", segunda_feira)
            notificacoes = args.notificacoes
            if notificacoes is None:
                notificacoes = [perguntar("Notificações na semana analisada: ", contagem)]
                for i in range(1, 5):
                    notificacoes.append(perguntar(f"Notificações na semana -{i}: ", contagem))
                if args.observado is None:
                    args.observado = perguntar(
                        "Notificações da semana seguinte (Enter para pular): ",
                        lambda texto: contagem(texto) if texto else None,
                    )
            mostrar("Simulação acadêmica", semana, notificacoes, args.observado)
            return 0
        if args.comando == "conferir-site":
            return conferir_site(args.municipio, args.semana)
        caso = DEMONSTRACAO
        prevista = mostrar(
            caso["nome"], segunda_feira(caso["semana"]), caso["notificacoes"], caso["seguinte"], caso["observada"],
        )
        return conferir_previsao(prevista, caso["prevista"])
    except OSError as erro:
        parser.exit(1, f"Não foi possível consultar o painel publicado: {getattr(erro, 'reason', erro)}\n")
    except (ValueError, OverflowError) as erro:
        parser.exit(1, f"Não foi possível executar o teste: {erro}\n")
    except (EOFError, KeyboardInterrupt):
        parser.exit(1, "\nTeste encerrado.\n")


if __name__ == "__main__":
    raise SystemExit(main())
