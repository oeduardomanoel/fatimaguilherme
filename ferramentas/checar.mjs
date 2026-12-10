// Confere o src/Video.tsx além do TypeScript (Editor v3, sem música): efeitos que não existem ou não vieram da
// Editing SFX, efeito repetido demais, música colocada por engano, recorte e medida da cabeça faltando.
// Rodar dentro da pasta do projeto (o ./editor checar já chama).
import fs from "node:fs";
import path from "node:path";
import { lerEdicao } from "./ler_edicao.mjs";

const lerJson = (p, padrao) => {
  try {
    return JSON.parse(fs.readFileSync(p, "utf8"));
  } catch {
    return padrao;
  }
};
const video = fs.readFileSync("src/Video.tsx", "utf8").replace(/\{\/\*[\s\S]*?\*\/\}|\/\*[\s\S]*?\*\/|\/\/[^\n]*/g, "");
const sons = lerJson("src/motor/sons.json", {});
const problemas = [];
const avisos = [];
const faltam = []; // peças do estilo que toda edição tem e esta ainda não

// ---- efeitos: SÓ da pasta Editing SFX (os 198 já vêm preparados em public/sons; ./editor sons lista)
const usos = {};
const conta = (nome) => (usos[nome] = (usos[nome] || 0) + 1);
for (const m of video.matchAll(/<Som\b[^>]*?\bnome=(?:["']([^"']+)["']|\{([^}]*)\})/g)) {
  if (m[1] !== undefined) conta(m[1]);
  else if (!/^\s*\w+\s*$/.test(m[2])) problemas.push(`<Som nome={${m[2]}}>: use o nome do efeito entre aspas`);
}
for (const m of video.matchAll(/<Digitacao\b([^>]*?)\/>/g)) {
  const n = (m[1].match(/\bnome=["']([^"']+)["']/) || [])[1];
  if (n) conta(n);
}
// som escolhido à mão num plano, palavra, lista, foto ou notificação: som: "nome"
for (const m of video.matchAll(/\bsom:\s*["']([^"']+)["']/g)) conta(m[1]);
for (const nome of Object.keys(usos)) {
  const info = sons[nome];
  const comando = `./editor sons lista (os nomes prontos) ou ./editor sons usar <projeto> "<arquivo da Editing SFX>" ${nome.replace(/[^a-z0-9-]/gi, "-")}`;
  if (nome.includes(".") || nome.includes("/")) problemas.push(`efeito "${nome}": use o NOME de um efeito preparado, sem extensão (${comando})`);
  else if (!info) problemas.push(`efeito "${nome}" não existe neste projeto: ${comando}`);
  else if (!String(info.origem || "").normalize("NFC").startsWith("Editing SFX/"))
    problemas.push(`efeito "${nome}" não veio da pasta Editing SFX (origem: ${info.origem || "desconhecida"})`);
  else if (!fs.existsSync(path.join("public", info.arq || path.join("sons", `${nome}.wav`)))) problemas.push(`efeito "${nome}": falta o arquivo public/${info.arq || `sons/${nome}.wav`} (./editor sons todos <projeto>)`);
}
for (const [nome, q] of Object.entries(usos)) {
  if (q > 4) avisos.push(`o efeito "${nome}" aparece ${q}× escolhido à mão: deixe a edição sortear (tire o som: "…") ou varie (./editor sons lista)`);
}

// ---- os efeitos automáticos: cada papel precisa ter efeitos preparados
const papeis = {};
for (const [k, v] of Object.entries(sons)) for (const p of v.papeis || []) (papeis[p] = papeis[p] || []).push(k);
const faltando = ["chicote", "entra", "impacto", "brilho", "marca", "risco", "foto", "notificacao", "botao"].filter((p) => !papeis[p]?.length);
if (faltando.length) problemas.push(`sem efeitos preparados para: ${faltando.join(", ")} (rode ./editor sons todos <projeto>)`);
const totalPreparados = Object.values(sons).filter((v) => String(v.origem || "").normalize("NFC").startsWith("Editing SFX/")).length;

// ---- a v3 não usa música
if (/<Trilha\b/.test(video) || /<Audio\b/.test(video)) problemas.push("o Editor v3 não usa música de fundo: só a voz e os efeitos da Editing SFX (tire o <Trilha>/<Audio>)");

// ---- recorte (palavra atrás da cabeça) e medida da cabeça (posição de tudo)
const proj = lerJson("src/projeto.json", {});
const masc = lerJson("src/mascaras.json", { trechos: [] });
const cab = lerJson("src/cabeca.json", { topo: [] });
const total = Math.round((proj.duracao || 0) * (masc.fps || proj.fps || 30));
const coberto = (masc.trechos || []).reduce((a, [x, y]) => a + Math.max(0, y - x), 0);
if (!cab.topo?.some((v) => v >= 0)) problemas.push("a cabeça ainda não foi medida (src/cabeca.json vazio): ./editor recortar <projeto>");
else if (total && coberto < total * 0.95) avisos.push(`o recorte cobre ${Math.round((coberto / total) * 100)}% do vídeo: rode ./editor recortar <projeto> (o vídeo inteiro) para a palavra passar atrás da cabeça em todo lugar`);

// ---- as peças do estilo: a edição completa usa o kit inteiro, não só palavra gigante atrás da cabeça
const ed = await lerEdicao();
if (ed) {
  const dur = proj.duracao || Math.max(0, ...ed.planos.map((x) => x.em || 0));
  const contorno = ed.frente.filter((g) => g.tipo === "contorno").length;
  const fortes = [...ed.atras, ...ed.frente].filter((g) => g.forte).length;
  const raios = [...ed.atras, ...ed.frente].reduce((n, g) => n + (g.raios?.length || 0), 0);
  // espaço no peito (mediana do queixo até o fim da área segura, em 1080×1920): decide quanto contorno cabe
  const queixos = (cab.queixo || []).filter((v) => v >= 0).sort((x, y) => x - y);
  const peito = queixos.length ? 1470 - queixos[Math.floor(queixos.length / 2)] : 0;
  console.log(
    `peças: ${ed.planos.length} planos · ${ed.atras.length} palavras atrás da cabeça · ${contorno} em contorno no peito · ${ed.soltas.length} linhas de palavrinhas · ` +
      `${ed.listas.length} lista(s) · ${ed.fotos.length} fila(s) de fotos · ${ed.notificacao ? "notificação no fim" : "SEM notificação no fim"} · ${fortes} forte(s), ${raios} raio(s)` +
      (peito ? ` · peito livre ~${Math.round(peito)} px` : ""),
  );
  const guia = "(.claude/skills/editor/referencias/roteiro.md, \"O kit completo\")";
  // TODA edição tem: palavra em contorno no peito, fila de fotos, lista, notificação no fim e palavras fortes
  const quer = peito >= 300 ? Math.max(2, Math.round(dur / 12)) : 1;
  if (contorno < quer)
    faltam.push(
      `palavra em CONTORNO no peito: tem ${contorno}, o estilo pede pelo menos ${quer} neste vídeo. Nas frases que continuam um pensamento ("que todo mundo chega e fica ENCANTADO?"), ` +
        `a palavra vai na lista FRENTE com tipo: "contorno" e o começo da frase no cima`,
    );
  if (!ed.fotos.length)
    faltam.push(`fila de FOTOS (3 imagens entrando em fila acima da cabeça, o diferencial do estilo): no momento em que a pessoa cita coisas (produtos, lugares, exemplos, resultados). Fotos dela ou quadros dos vídeos dela: ./editor preparar quadro …`);
  if (!ed.listas.length) faltam.push(`LISTA (checklist ✓/✕): quando a pessoa enumera, resume ("tudo que tá exposto") ou fala preço de/por`);
  if (!ed.notificacao) faltam.push(`NOTIFICACAO no fim (cartão + pílula): sem "comenta X", o título é o resumo (a oferta, a ideia) e a pílula é a ação ("Vem pra loja", "Chama no direct")`);
  if (!fortes && dur > 8) faltam.push(`palavras FORTES: marque 2 a 4 (o número, a virada, a oferta) com forte: true, e raios nas 2 ou 3 maiores`);
  if (faltam.length) faltam.push(`como usar cada uma: ${guia} e referencias/exemplo-meio-corpo-Video.tsx`);
  if (dur && ed.planos.length < dur / 2.6) avisos.push(`poucos planos (${ed.planos.length} em ${Math.round(dur)} s): um plano por frase, algo muda a cada 1–2 s`);
}

const manuais = Object.keys(usos);
console.log(
  `som: ${totalPreparados} efeitos da Editing SFX prontos neste projeto · a edição sorteia sozinha entre ` +
    Object.entries(papeis)
      .filter(([p]) => ["chicote", "entra", "impacto"].includes(p))
      .map(([p, l]) => `${l.length} de ${p}`)
      .join(", ") +
    (manuais.length ? ` · ${manuais.length} escolhido(s) à mão: ${manuais.join(", ")}` : "") +
    " · sem música",
);
if (faltam.length) {
  console.log("FALTANDO DO ESTILO (toda edição do Editor tem; complete antes de mostrar para a pessoa):");
  for (const a of faltam) console.log("  - " + a);
}
if (avisos.length) {
  console.log("avisos (não impedem):");
  for (const a of avisos) console.log("  - " + a);
}
if (problemas.length) {
  console.log("atenção:");
  for (const p of problemas) console.log("  - " + p);
  process.exit(1);
}
console.log("ok: efeitos e recortes conferidos");
