// Renderiza quadros (JPG) da edição para conferir sem renderizar o vídeo inteiro, e monta um painel.
// Pela pasta do Editor:
//   ./editor quadros <projeto> 0.5 1.7 3.2 8.0     (segundos da edição)
//   ./editor quadros <projeto> --a-cada 1          (um quadro por segundo, o vídeo todo)
// Opções: --escala 0.4 (tamanho, 1 = 1080×1920) · --comp Edicao
// Saída: trabalho/quadros/q_<segundo>.jpg e trabalho/quadros/painel.jpg (+ cópia em trabalho/paineis/, que não é apagada)
import { bundle } from "@remotion/bundler";
import { renderStill, selectComposition } from "@remotion/renderer";
import { spawnSync } from "node:child_process";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { navegador } from "./navegador.mjs";
import { evento } from "./progresso.mjs";
import { garantirVideo } from "./video_cortado.mjs";

const AQUI = path.dirname(fileURLToPath(import.meta.url));
const args = process.argv.slice(2);
const opt = (nome, padrao) => {
  const i = args.indexOf(nome);
  if (i < 0) return padrao;
  const v = args[i + 1];
  args.splice(i, 2);
  return v;
};
const flag = (nome) => {
  const i = args.indexOf(nome);
  if (i < 0) return false;
  args.splice(i, 1);
  return true;
};
const catalogo = false;
const escala = Number(opt("--escala", "0.4"));
const aCada = opt("--a-cada", null);
const comp = opt("--comp", catalogo ? "Catalogo" : "Edicao");
const pasta = path.resolve(opt("--pasta", "trabalho/quadros"));
let tempos = args.map(Number).filter((x) => !Number.isNaN(x));

if (!fs.existsSync("src/index.ts")) {
  console.error("erro: rode dentro da pasta do projeto (onde fica a pasta src).");
  process.exit(1);
}
fs.mkdirSync(pasta, { recursive: true });

const gl = process.platform === "linux" ? "swangle" : "angle";
const chromiumOptions = { gl };
const nav = await navegador();
const extra = nav.executavel ? { browserExecutable: nav.executavel, chromeMode: nav.modo } : {};

const PROJ = path.basename(process.cwd());
let terminou = false;
process.on("exit", (c) => {
  if (c !== 0 && !terminou) evento(PROJ, "conferir", "erro", { detalhe: "deu erro: o Claude está vendo o que houve" });
});
evento(PROJ, "conferir", "andando", { detalhe: "preparando o projeto" });
console.log("> preparando o projeto...");
if (!garantirVideo()) process.exit(1); // o modo limpeza pode ter apagado o vídeo cortado: refaz
const serveUrl = await bundle({ entryPoint: path.resolve("src/index.ts"), enableCaching: false });
try {
  const composition = await selectComposition({ serveUrl, id: comp, chromiumOptions, ...extra });
  const dur = composition.durationInFrames / composition.fps;
  if (catalogo) {
    const SLOT = 2.6;
    tempos = [];
    for (let t = 1.7; t < dur; t += SLOT) tempos.push(Number(t.toFixed(2)));
  } else if (aCada) {
    tempos = [];
    for (let t = 0.1; t < dur; t += Number(aCada)) tempos.push(Number(t.toFixed(2)));
  }
  if (!tempos.length) {
    console.error("informe os segundos, ex.: ./editor quadros <projeto> 0.5 2 3.5   (ou --a-cada 1)");
    process.exit(1);
  }
  const arquivos = [];
  let limpou = false;
  for (const t of tempos) {
    const frame = Math.min(composition.durationInFrames - 1, Math.max(0, Math.round(t * composition.fps)));
    const out = path.join(pasta, `q_${t.toFixed(2)}.jpg`);
    const tmp = path.join(pasta, `novo_${t.toFixed(2)}.jpg`);
    await renderStill({ composition, serveUrl, frame, output: tmp, imageFormat: "jpeg", jpegQuality: 82, scale: escala, chromiumOptions, ...extra });
    if (!limpou) {
      // só apaga os quadros antigos depois que o primeiro quadro novo deu certo
      for (const f of fs.readdirSync(pasta)) if (/^q_.*\.jpg$/.test(f) || f === "painel.jpg") fs.rmSync(path.join(pasta, f));
      limpou = true;
    }
    fs.renameSync(tmp, out);
    arquivos.push(out);
    console.log(`  ${t.toFixed(2)} s ok`);
    evento(PROJ, "conferir", "andando", { feito: arquivos.length, total: tempos.length, unidade: "quadros" });
  }
  const painel = path.join(pasta, "painel.jpg");
  const r = spawnSync("uv", ["run", "-q", path.join(AQUI, "painel.py"), "imagens", painel, ...arquivos], { stdio: "inherit" });
  if (r.status !== 0) console.log("(sem painel: confira os quadros soltos na pasta)");
  else {
    // guarda também uma cópia com data e hora: um painel pequeno depois não apaga a conferência completa de antes
    const hist = path.join(path.dirname(pasta), "paineis");
    fs.mkdirSync(hist, { recursive: true });
    const d = new Date();
    const carimbo = [d.getMonth() + 1, d.getDate(), d.getHours(), d.getMinutes(), d.getSeconds()].map((n) => String(n).padStart(2, "0")).join("");
    const copia = path.join(hist, `painel_${carimbo}_${arquivos.length}q.jpg`);
    fs.copyFileSync(painel, copia);
    console.log(`cópia: ${path.relative(process.cwd(), copia)}`);
  }
  console.log(`ok: ${arquivos.length} quadros em ${path.relative(process.cwd(), pasta)}`);
  terminou = true;
  evento(PROJ, "conferir", "feito", { feito: arquivos.length, total: tempos.length, unidade: "quadros" });
} finally {
  // o empacotador deixa uma cópia do projeto numa pasta temporária: apaga
  try {
    fs.rmSync(serveUrl, { recursive: true, force: true });
  } catch {
    /* sem problema */
  }
}
