// Mostra QUAL efeito sonoro toca em cada momento da edição (os automáticos, que a <Edicao> sorteia, e os postos à mão).
// Serve para o pedido "não gostei do som quando eu falo X": acha o nome do efeito daquele instante, para trocar
// (som: "outro-nome" na peça) ou tirar (som: false).
//   ./editor sons onde <projeto>            a lista inteira
//   ./editor sons onde <projeto> 1.3        só o que toca perto de 1,3 s (±1,2 s)
// Rodar dentro da pasta do projeto (o ./editor sons onde já chama).
import { spawnSync } from "node:child_process";
import fs from "node:fs";
import path from "node:path";

if (!fs.existsSync("src/Video.tsx") || !fs.existsSync("src/motor/Edicao.tsx")) {
  console.error("erro: rode pela pasta do Editor: ./editor sons onde <projeto>");
  process.exit(1);
}
const perto = process.argv.slice(2).map((x) => Number(String(x).replace(",", "."))).find((x) => !Number.isNaN(x));
const { build } = await import("esbuild");
const pasta = path.resolve("trabalho");
fs.mkdirSync(pasta, { recursive: true });
const entrada = path.join(pasta, "_sons_onde.tsx");
const saida = path.join(pasta, "_sons_onde.cjs");
fs.writeFileSync(
  entrada,
  `import React from "react";
import { Video } from "../src/Video";
import { Digitacao, Som, sonsDe } from "../src/motor";
const el = (Video as any)({});
const p = el.props;
const auto = p.sonsAutomaticos === false ? [] : sonsDe(p);
const mao: any[] = [];
const anda = (n: any) =>
  React.Children.forEach(n, (c: any) => {
    if (!React.isValidElement(c)) return;
    const q: any = c.props;
    if (c.type === Som) mao.push({ nome: q.nome, em: q.em, db: q.db, max: q.max });
    else if (c.type === Digitacao) mao.push({ nome: q.nome || "tecla (digitação)", em: q.de, ate: q.ate });
    else anda(q.children);
  });
anda(p.som);
process.stdout.write("@@" + JSON.stringify({ auto, mao }) + "@@");
`,
);
let dados;
try {
  await build({ entryPoints: [entrada], outfile: saida, bundle: true, platform: "node", format: "cjs", jsx: "automatic", external: ["react", "react-dom", "remotion"], logLevel: "silent" });
  const r = spawnSync(process.execPath, [saida], { encoding: "utf8", maxBuffer: 32 * 1024 * 1024 });
  const m = /@@(\{[\s\S]*\})@@/.exec(r.stdout || "");
  if (!m) throw new Error((r.stderr || "").split("\n").slice(-6).join("\n"));
  dados = JSON.parse(m[1]);
} catch (e) {
  console.error("erro: não consegui ler os efeitos desta edição. Rode ./editor checar <projeto> e corrija o src/Video.tsx primeiro.");
  console.error(String(e?.message || e).slice(0, 600));
  process.exit(1);
} finally {
  for (const f of [entrada, saida]) fs.rmSync(f, { force: true });
}

const lerJson = (p, padrao) => {
  try {
    return JSON.parse(fs.readFileSync(p, "utf8"));
  } catch {
    return padrao;
  }
};
const palavras = lerJson("src/palavras.json", []);
const info = lerJson("src/motor/sons.json", {});
const fala = (t) => {
  // as palavras faladas em volta daquele instante
  const l = palavras.filter((w) => w.e > t - 0.35 && w.s < t + 0.35).map((w) => String(w.w).trim());
  return l.length ? `“${l.join(" ")}”` : "(pausa)";
};
const PAPEL = {
  abre: "começo do vídeo",
  chicote: "troca de plano (chicote)",
  entra: "palavra gigante entrando",
  impacto: "palavra forte",
  brilho: "raio",
  marca: "item da lista marcando ✓",
  risco: "item da lista com ✕",
  foto: "foto entrando",
  notificacao: "notificação",
  botao: "pílula do fim",
  dinheiro: "palavra gigante (dinheiro)",
  tempo: "palavra gigante (tempo)",
  acerto: "palavra gigante (pronto/feito)",
  ideia: "palavra gigante (ideia)",
};
const linhas = [
  ...dados.auto.map((e) => ({ em: e.em, nome: e.nome, o: `automático · ${PAPEL[e.papel] || e.papel || "escolhido na peça (som: \"…\")"}` })),
  ...dados.mao.map((e) => ({ em: e.em, nome: e.nome, o: "posto à mão no som={…}" + (e.ate !== undefined ? ` até ${Number(e.ate).toFixed(2)} s` : "") })),
].sort((a, b) => a.em - b.em);
const mostra = perto === undefined ? linhas : linhas.filter((l) => Math.abs(l.em - perto) <= 1.2);
console.log(perto === undefined ? `Efeitos desta edição (${linhas.length}: ${dados.auto.length} automáticos, ${dados.mao.length} à mão):` : `Efeitos perto de ${perto.toFixed(2)} s:`);
if (!mostra.length) console.log("  (nenhum)");
for (const l of mostra) {
  const origem = info[l.nome]?.origem ? ` · arquivo: ${String(info[l.nome].origem).replace(/^Editing SFX\//, "")}` : "";
  console.log(`  ${l.em.toFixed(2).padStart(6)} s  ${String(l.nome).padEnd(30)} ${l.o} · fala: ${fala(l.em)}${origem}`);
}
// efeitos amontoados: 4 ou mais em menos de 0,8 s, com pelo menos um posto à mão (os automáticos sozinhos já são pensados juntos)
const avisados = new Set();
for (let i = 0; i < linhas.length; i++) {
  const grupo = linhas.filter((l) => l.em >= linhas[i].em && l.em < linhas[i].em + 0.8);
  const maos = grupo.filter((l) => l.o.startsWith("posto à mão"));
  if (grupo.length >= 4 && maos.length && !maos.every((l) => avisados.has(l))) {
    maos.forEach((l) => avisados.add(l));
    console.log(`atenção: ${grupo.length} efeitos amontoados em ${grupo[0].em.toFixed(2)}–${grupo[grupo.length - 1].em.toFixed(2)} s (${grupo.map((l) => l.nome).join(", ")}): tire o que foi posto à mão ali (${maos.map((l) => l.nome).join(", ")}) ou mude de lugar.`);
  }
}
console.log('Trocar um automático: som: "outro-nome" na peça daquele tempo (plano, palavra, lista…). Tirar: som: false. À mão: mude ou apague o <Som>.');
