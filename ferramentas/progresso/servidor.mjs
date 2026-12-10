// Servidor do painel de progresso do Editor (http://127.0.0.1:8795, só neste computador).
// As ferramentas não falam com ele: cada uma só acrescenta uma linha em .motor/progresso.log
// ("o recorte está em 812 de 1517 quadros") e ele junta tudo num estado que a página lê a cada 2 s.
// Liga sozinho quando uma etapa demorada começa (ou com ./editor progresso) e se desliga sozinho
// depois de 20 min sem ninguém olhando e sem nada andando. Se ele falhar, a edição segue igual.
import fs from "node:fs";
import http from "node:http";
import path from "node:path";
import { fileURLToPath } from "node:url";

const AQUI = path.dirname(fileURLToPath(import.meta.url));
const RAIZ = path.resolve(AQUI, "..", "..");
const LOG = path.join(RAIZ, ".motor", "progresso.log");
const PORTA = Number(process.env.CAPSULA_PORTA_PAINEL || 8795);

// etapa → [nome que aparece, peso no total, manual (o Claude marca à mão)]
const ETAPAS = {
  "video-teste": ["Criar um vídeo de teste", 1],
  transcrever: ["Ouvir e transcrever a fala", 2],
  cortar: ["Cortar as pausas", 1],
  recortar: ["Recortar você do fundo", 3],
  montar: ["Montar a edição", 2, true],
  conferir: ["Conferir os quadros", 1],
  previa: ["Prévia com som", 2],
  render: ["Vídeo final", 4],
  repos: ["Baixar os 20 repositórios de apoio", 3],
};
const ORDEM = Object.keys(ETAPAS);
const PADRAO = {
  edicao: ["transcrever", "cortar", "recortar", "montar", "conferir"],
  render: ["render"],
  teste: ["video-teste", "transcrever", "cortar", "recortar", "conferir", "previa"],
  repos: ["repos"],
};

let estado = null;
let lido = 0;
let resto = "";

const tudoFeito = (s) => s.grupos.length > 0 && s.grupos.every((g) => g.etapas.every((e) => e.estado === "feito"));

function grupo(nome, aPartirDe) {
  let g = estado.grupos.find((x) => x.nome === nome);
  if (!g) {
    const lista = PADRAO[estado.tipo] || [];
    const i = lista.indexOf(aPartirDe);
    const chaves = i >= 0 ? lista.slice(i) : [aPartirDe];
    g = { nome, etapas: chaves.map(novaEtapa) };
    estado.grupos.push(g);
  }
  return g;
}
function novaEtapa(chave) {
  const [nome, peso, manual] = ETAPAS[chave] || [chave, 1];
  return { chave, nome, peso, manual: Boolean(manual), estado: "esperando" };
}

function aplicar(ev) {
  if (ev.limpar) {
    estado = null;
    return;
  }
  const tipo = ev.tipo || "edicao";
  const novo =
    !estado || estado.tipo !== tipo || ev.t - estado.atualizado > 6 * 3600 || (tudoFeito(estado) && ev.t - estado.atualizado > 600);
  if (novo) estado = { tipo, inicio: ev.t, atualizado: ev.t, grupos: [], prontos: [] };
  estado.atualizado = ev.t;
  if (ev.lote) {
    for (const p of ev.lote) grupo(p, (PADRAO[tipo] || [])[0]);
    return;
  }
  if (!ev.proj || !ev.etapa) return;
  const g = grupo(ev.proj, ev.etapa);
  let i = g.etapas.findIndex((e) => e.chave === ev.etapa);
  if (i < 0) {
    // etapa a mais (ex.: a prévia): entra na ordem certa
    const pos = ORDEM.indexOf(ev.etapa);
    let k = g.etapas.length;
    while (k > 0 && pos >= 0 && ORDEM.indexOf(g.etapas[k - 1].chave) > pos) k--;
    g.etapas.splice(k, 0, novaEtapa(ev.etapa));
    i = k;
  }
  const e = g.etapas[i];
  if (ev.estado === "andando" && e.estado !== "andando") {
    // a edição andou: o que ficou para trás sem marcar foi feito (o Claude esqueceu de marcar, ou não precisou)
    for (const a of g.etapas.slice(0, i)) if (a.estado === "esperando" || (a.manual && a.estado === "andando")) a.estado = "feito";
  }
  Object.assign(e, { estado: ev.estado || "andando", t: ev.t, feito: ev.feito, total: ev.total, unidade: ev.unidade, detalhe: ev.detalhe, p: ev.p });
  if (ev.pronto && !estado.prontos.includes(ev.pronto)) estado.prontos.push(ev.pronto);
}

function ler() {
  let tam = 0;
  try {
    tam = fs.statSync(LOG).size;
  } catch {
    return;
  }
  if (tam < lido) {
    // o registro foi recomeçado
    estado = null;
    lido = 0;
    resto = "";
  }
  if (tam === lido) return;
  const fd = fs.openSync(LOG, "r");
  const buf = Buffer.alloc(tam - lido);
  fs.readSync(fd, buf, 0, buf.length, lido);
  fs.closeSync(fd);
  lido = tam;
  const linhas = (resto + buf.toString("utf8")).split("\n");
  resto = linhas.pop();
  for (const l of linhas) {
    if (!l.trim()) continue;
    try {
      aplicar(JSON.parse(l));
    } catch {
      /* linha quebrada: pula */
    }
  }
}

// cores da marca da pessoa (ferramentas/marca.json, gravado por ./editor marca): o painel sai nessas cores
function cores() {
  try {
    const m = JSON.parse(fs.readFileSync(path.join(RAIZ, "ferramentas", "marca.json"), "utf8"));
    if (/^#[0-9A-Fa-f]{6}$/.test(m.cor || "")) return { cor: "marca", marca: { cor: m.cor, cor2: m.cor2 || null } };
  } catch {
    /* sem marca: cor padrão */
  }
  return {};
}

function json() {
  ler();
  if (!estado) return { vazio: true, ...cores() };
  const n = estado.grupos.length;
  const um = n === 1 ? `“${estado.grupos[0].nome}”` : `${n} vídeos`;
  const titulo = estado.tipo === "repos" ? "Baixando os repositórios de apoio" : estado.tipo === "teste" ? "Testando o Editor" : estado.tipo === "render" ? `Renderizando ${um}` : `Editando ${um}`;
  const fim =
    estado.tipo === "repos"
      ? "Os repositórios estão na pasta repos."
      : estado.tipo === "teste"
      ? "Tudo funcionando. A Editor está pronta para editar."
      : estado.tipo === "render"
        ? estado.prontos.length
          ? `o vídeo está em ${estado.prontos.join(" e ")}`
          : "o vídeo está na pasta prontos"
        : "a edição está pronta para você ver no Studio.";
  return { titulo, inicio: estado.inicio, ultimo: estado.atualizado, tipo: estado.tipo, grupos: estado.grupos, fim, ...cores() };
}

const TIPOS = { ".html": "text/html; charset=utf-8", ".woff2": "font/woff2", ".json": "application/json; charset=utf-8" };
let ultimoPedido = Date.now();
const srv = http.createServer((q, r) => {
  ultimoPedido = Date.now();
  const url = decodeURIComponent((q.url || "/").split("?")[0]);
  const manda = (cod, corpo, tipo) => {
    r.writeHead(cod, { "content-type": tipo || "text/plain; charset=utf-8", "cache-control": "no-store" });
    r.end(corpo);
  };
  if (url === "/ping") return manda(200, "editor-progresso");
  if (url === "/parar") {
    manda(200, "ok");
    return setTimeout(() => process.exit(0), 50);
  }
  if (url === "/progresso.json") return manda(200, JSON.stringify(json()), TIPOS[".json"]);
  const arq = path.join(AQUI, url === "/" ? "index.html" : url);
  if (!arq.startsWith(AQUI + path.sep) || arq.endsWith(".mjs")) return manda(404, "");
  fs.readFile(arq, (e, d) => (e ? manda(404, "") : manda(200, d, TIPOS[path.extname(arq)] || "application/octet-stream")));
});
srv.on("error", () => process.exit(0)); // porta ocupada: já tem um painel ligado (ou outra coisa nela)
srv.listen(PORTA, "127.0.0.1");

// desliga sozinho: 20 min sem ninguém olhando e sem nenhuma etapa andando
setInterval(() => {
  let mexeu = 0;
  try {
    mexeu = fs.statSync(LOG).mtimeMs;
  } catch {
    /* sem registro */
  }
  if (Date.now() - Math.max(ultimoPedido, mexeu) > 20 * 60 * 1000) process.exit(0);
}, 60 * 1000);
