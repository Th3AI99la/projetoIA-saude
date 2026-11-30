import buscaMunicipal from "./interface/busca.js";
import indicadores from "./interface/indicadores.js";
import mapaGoias from "./interface/mapa.js";

const porId = id => document.getElementById(id);
const inteiro = new Intl.NumberFormat("pt-BR");
const percentual = new Intl.NumberFormat("pt-BR", { style: "percent", minimumFractionDigits: 2, maximumFractionDigits: 2 });

async function carregarJson(caminho) {
  const resposta = await fetch(caminho);
  if (!resposta.ok) throw new Error(caminho + " (" + resposta.status + ")");
  return resposta.json();
}

function deslocar(data, dias) {
  const instante = new Date(data + "T12:00:00Z");
  instante.setUTCDate(instante.getUTCDate() + dias);
  return instante.toISOString().slice(0, 10);
}

function historicoEstadual(historico) {
  const totais = new Map();
  for (const serie of Object.values(historico)) {
    for (const [dia, total] of serie) totais.set(dia, (totais.get(dia) ?? 0) + total);
  }
  return Array.from(totais).sort(([a], [b]) => a.localeCompare(b));
}

function dadosHistoricos(serie, referencia, seguinte) {
  const inicio = deslocar(referencia, -12 * 7);
  return serie.filter(([dia]) => dia >= inicio && dia <= seguinte).map(([dia, total]) => ({
    Semana: dia + "T00:00:00",
    Notificações: total,
    Papel: dia === referencia ? "Semana analisada" : dia === seguinte ? "Semana seguinte" : "Histórico",
    Data: dia.slice(8) + "/" + dia.slice(5, 7),
  }));
}

function specGrafico(modelo, linhas, centro) {
  const spec = structuredClone(modelo);
  spec.width = "container";
  spec.autosize = { type: "fit-x", contains: "padding", resize: true };
  for (const [chave, base] of Object.entries(spec.datasets)) {
    spec.datasets[chave] = "Total" in base[0] ? centro : linhas;
  }
  for (const camada of [spec, ...(spec.layer ?? [])]) {
    const { x, y } = camada.encoding ?? {};
    if (x?.field === "Data") x.sort = linhas.map(linha => linha.Data);
    if (y?.field === "Série") {
      y.sort = linhas.map(linha => linha.Série);
      x.scale.domain = [0, Math.max(1, ...linhas.map(linha => linha[x.field])) * 1.22];
    }
  }
  return spec;
}

function montarAbas() {
  const abas = [...document.querySelectorAll('[role="tab"]')];
  function mostrar(ativa, focar) {
    for (const aba of abas) {
      aba.setAttribute("aria-selected", String(aba === ativa));
      aba.tabIndex = aba === ativa ? 0 : -1;
      porId(aba.getAttribute("aria-controls")).hidden = aba !== ativa;
    }
    if (focar) ativa.focus();
  }
  for (const [indice, aba] of abas.entries()) {
    aba.onclick = () => mostrar(aba);
    aba.onkeydown = evento => {
      const teclas = { ArrowRight: abas[(indice + 1) % abas.length], ArrowLeft: abas.at(indice - 1), Home: abas[0], End: abas.at(-1) };
      if (!teclas[evento.key]) return;
      evento.preventDefault();
      mostrar(teclas[evento.key], true);
    };
  }
  mostrar(abas[0]);
}

function montarCuriosidades(dados, selecionar) {
  for (const { titulo, codigo, semana, periodo, contagens } of dados.curiosidades) {
    const caixa = document.createElement("div");
    caixa.className = "caso";
    const botao = document.createElement("button");
    botao.type = "button";
    botao.textContent = titulo;
    botao.onclick = () => selecionar(codigo, semana);
    const legenda = document.createElement("small");
    legenda.append(dados.municipios[codigo].nome + " · " + periodo, document.createElement("br"), contagens);
    caixa.append(botao, legenda);
    porId("curiosidades").append(caixa);
  }
}

async function iniciar() {
  const dados = await carregarJson("painel.json");
  const codigosPorNome = new Map(Object.entries(dados.municipios).map(([id, cidade]) => [cidade.bruto, id]));
  const seletor = Object.values(dados.municipios).map(cidade => ({ valor: cidade.bruto, rotulo: cidade.nome }));
  const semanas = new Map(dados.semanas.map(semana => [semana.valor, semana]));
  const estadual = historicoEstadual(dados.historico);
  const pacotes = new Map();
  const graficos = [];
  const carregamento = porId("estado-carregamento");
  let limparMapa;
  let codigo = null;
  let semana = dados.inicio;
  let revisao = 0;

  async function desenhar(grafico, modelo, linhas, centro, versao) {
    const destino = document.querySelector('[data-grafico="' + grafico + '"]');
    const camada = document.createElement("div");
    destino.replaceChildren(camada);
    const resultado = await window.vegaEmbed(camada, specGrafico(dados.modelos[modelo], linhas, centro), {
      renderer: "svg",
      actions: { export: true, source: false, editor: false, compiled: false },
      i18n: { PNG_ACTION: "Salvar como PNG", SVG_ACTION: "Salvar como SVG" },
      formatLocale: { decimal: ",", thousands: ".", grouping: [3], currency: ["R$ ", ""] },
    });
    if (versao === revisao) graficos.push(resultado);
    else resultado.finalize();
  }

  async function selecionar(novoCodigo, pedida = semana) {
    const cidade = dados.municipios[novoCodigo];
    const disponiveis = cidade?.semanas ?? dados.semanas.map(item => item.valor);
    semana = disponiveis.includes(pedida) ? pedida : disponiveis.includes(dados.inicio) ? dados.inicio : disponiveis.at(-1);
    codigo = novoCodigo;
    const referencia = semana;
    const versao = ++revisao;
    try {
      if (!pacotes.has(referencia)) {
        pacotes.set(referencia, carregarJson("semanas/" + referencia + ".json").catch(erro => {
          pacotes.delete(referencia);
          throw erro;
        }));
      }
      const pacote = await pacotes.get(referencia);
      if (versao !== revisao) return;
      for (const resultado of graficos.splice(0)) resultado.finalize();
      const caso = pacote.cidades[novoCodigo];
      const painel = caso ?? pacote.estado;
      const resultados = Object.values(pacote.cidades);
      const aumentos = resultados.reduce((total, item) => total + item.observada, 0);
      const sinais = resultados.reduce((total, item) => total + item.prevista, 0);
      const total = resultados.length;

      porId("abrir-estado").setAttribute("aria-pressed", String(!cidade));
      buscaMunicipal({
        parentElement: porId("busca"),
        data: { municipios: seletor, selecionado: cidade?.nome ?? "" },
        setTriggerValue: (_tipo, valor) => selecionar(codigosPorNome.get(valor)),
      });
      limparMapa?.();
      limparMapa = mapaGoias({
        parentElement: porId("mapa"),
        data: {
          formas: dados.formas, limites: dados.limites, codigo: novoCodigo, foco: Boolean(cidade),
          estado: dados.estado, brasao: cidade?.brasao, semana: referencia,
          semanas: disponiveis.map(dia => semanas.get(dia)),
          municipios: Object.fromEntries(Object.entries(dados.municipios).map(([id, item]) =>
            [id, { nome: item.nome, total: pacote.cidades[id]?.contagem }])),
          total_estado: resultados.reduce((soma, item) => soma + item.contagem, 0),
        },
        setTriggerValue: (_tipo, acao) => {
          if (acao.tipo === "semana") selecionar(codigo, acao.valor);
          if (acao.tipo === "municipio") selecionar(acao.valor);
          if (acao.tipo === "goias") selecionar(null);
        },
      });
      porId("ficha").innerHTML = cidade?.ficha ?? "";
      porId("resultado").innerHTML = painel.resultado;
      porId("observado").innerHTML = painel.classes;
      porId("comparacao").innerHTML = painel.comparacao;
      const regras = porId("regras");
      const manterAberto = regras.querySelector("details")?.open;
      regras.innerHTML = caso?.regras ?? "";
      if (manterAberto && caso) regras.querySelector("details").open = true;

      const classes = [total - aumentos, aumentos].map((quantidade, ordem) => ({
        Ordem: ordem, Classe: dados.rotulos[ordem], Municípios: quantidade,
        Percentual: percentual.format(quantidade / total), Selecionada: caso?.observada === ordem,
      }));
      const comparacao = caso
        ? [{ Série: "Semana analisada", Notificações: caso.contagem }, { Série: "Semana seguinte", Notificações: caso.seguinte }]
          .filter(item => item.Notificações !== null)
        : [{ Série: "Sinalizados", Municípios: sinais }, { Série: "Com aumento", Municípios: aumentos }];
      const historico = dadosHistoricos(cidade ? dados.historico[novoCodigo] : estadual, referencia, deslocar(referencia, 7));
      await Promise.all([
        desenhar("historico", "historico", historico, null, versao),
        desenhar("classes", "classes", classes, [{ Total: inteiro.format(total), Unidade: "municípios" }], versao),
        desenhar("comparacao", cidade ? "municipio" : "estado", comparacao, null, versao),
      ]);
      if (versao === revisao) carregamento.hidden = true;
    } catch (erro) {
      if (versao !== revisao) return;
      carregamento.hidden = false;
      carregamento.textContent = "Não foi possível abrir os resultados. Tente selecionar a semana novamente.";
      console.error(erro);
    }
  }

  indicadores({ parentElement: porId("indicadores"), data: dados.indicadores });
  montarAbas();
  montarCuriosidades(dados, selecionar);
  porId("abrir-estado").onclick = () => selecionar(null);
  await selecionar(null);
}

iniciar().catch(erro => {
  porId("estado-carregamento").textContent = "Não foi possível carregar o painel. Atualize a página para tentar novamente.";
  console.error(erro);
});
