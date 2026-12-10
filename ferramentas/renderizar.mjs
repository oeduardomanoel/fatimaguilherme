// Renderiza o vídeo final. Rodar dentro da pasta do projeto (ou dois cliques no Renderizar.command / Renderizar.bat).
//
//   node ../../ferramentas/renderizar.mjs [--resolucao auto|720|1080|1440|4k] [--fps auto|24|25|30|50|60]
//                                         [--qualidade maxima|alta|leve] [--saida caminho.mp4] [--de 0 --ate 5]
//
// Padrão (auto): sai igual ao que foi gravado — gravou em 4K 60, sai 4K 60; gravou em 1080p 30, sai 1080p 30.
// As escolhas podem ficar salvas em trabalho/render.json, ex.: { "resolucao": "1080", "fps": 60, "qualidade": "maxima" }
// O vídeo pronto vai para a pasta "prontos" do Editor (a prévia leve fica em trabalho/previa.mp4).
import { spawn, spawnSync } from "node:child_process";
import fs from "node:fs";
import { createRequire } from "node:module";
import os from "node:os";
import path from "node:path";
import { fileURLToPath } from "node:url";
import { navegador } from "./navegador.mjs";
import { evento } from "./progresso.mjs";
import { garantirVideo } from "./video_cortado.mjs";

const FERRAMENTAS = path.dirname(fileURLToPath(import.meta.url));

const args = process.argv.slice(2);
const opt = (nome) => {
  const i = args.indexOf(nome);
  return i >= 0 ? args[i + 1] : undefined;
};
if (!fs.existsSync("src/projeto.json")) {
  console.error("erro: rode dentro da pasta do projeto (onde fica a pasta src).");
  process.exit(1);
}
if (!garantirVideo()) process.exit(1); // o modo limpeza pode ter apagado o vídeo cortado: refaz
const lerJson = (p) => (fs.existsSync(p) ? JSON.parse(fs.readFileSync(p, "utf8")) : {});
const projeto = lerJson("src/projeto.json");
const salvo = lerJson("trabalho/render.json");
const nome = path.basename(process.cwd());

const qualidade = String(opt("--qualidade") ?? salvo.qualidade ?? "maxima").toLowerCase();
let resolucao = String(opt("--resolucao") ?? salvo.resolucao ?? "auto").toLowerCase().replace("p", "");
let fps = String(opt("--fps") ?? salvo.fps ?? "auto").toLowerCase();

// ---- resolução: altura do vídeo vertical final
const alturaOriginal = Math.max(projeto.altura_original ?? 1920, projeto.largura_original ?? 1080);
if (resolucao === "auto") resolucao = alturaOriginal >= 3200 ? "4k" : alturaOriginal >= 2400 ? "1440" : alturaOriginal >= 1700 ? "1080" : "720";
const ALTURAS = { 720: 1280, 1080: 1920, 1440: 2560, "4k": 3840, 2160: 3840 };
let altura = ALTURAS[resolucao];
if (!altura) {
  console.error(`erro: resolução "${resolucao}" não existe. Use 720, 1080, 1440 ou 4k.`);
  process.exit(1);
}
if (qualidade === "leve") altura = Math.min(altura, 1280);
const escala = altura / 1920;
const rotuloRes = altura >= 3840 ? "4k" : `${Math.round((altura * 9) / 16)}p`;
if (alturaOriginal < altura - 100 && qualidade !== "leve") {
  console.log(`aviso: o vídeo foi gravado em ${Math.round((alturaOriginal * 9) / 16)}p e vai sair em ${rotuloRes}. Os textos ficam mais nítidos, mas a imagem da câmera não melhora e o arquivo fica maior.`);
}
// ---- fps
if (fps === "auto") fps = String(projeto.fps ?? 30);
const fpsNum = Number(fps);
if (![24, 25, 30, 48, 50, 60].includes(fpsNum)) {
  console.error(`erro: fps "${fps}" não suportado. Use 24, 25, 30, 48, 50 ou 60.`);
  process.exit(1);
}
// ---- qualidade
const Q = {
  maxima: { crf: altura >= 3840 ? 12 : 14, preset: "slow", img: "png", audio: "320k" },
  alta: { crf: 18, preset: "medium", img: "jpeg", audio: "256k" },
  leve: { crf: 23, preset: "veryfast", img: "jpeg", audio: "192k" },
}[qualidade];
if (!Q) {
  console.error(`erro: qualidade "${qualidade}" não existe. Use maxima, alta ou leve.`);
  process.exit(1);
}
// ---- saída
const raizEditor = path.resolve("..", "..");
const pastaProntos = fs.existsSync(path.join(raizEditor, "ferramentas")) ? path.join(raizEditor, "prontos") : path.resolve("out");
const saida = path.resolve(opt("--saida") ?? (qualidade === "leve" ? path.join("trabalho", "previa.mp4") : path.join(pastaProntos, `${nome}_${rotuloRes}${fpsNum}.mp4`)));
fs.mkdirSync(path.dirname(saida), { recursive: true });

// ---- Remotion (o da pasta do Editor)
const require = createRequire(path.join(process.cwd(), "package.json"));
const pkgCli = require.resolve("@remotion/cli/package.json");
const binCli = JSON.parse(fs.readFileSync(pkgCli, "utf8")).bin;
const cli = path.join(path.dirname(pkgCli), typeof binCli === "string" ? binCli : binCli.remotion);
const gl = process.platform === "linux" ? "swangle" : "angle";
// computador com pouca memória (até 8 GB): menos abas ao mesmo tempo e cache de vídeo menor, para não travar
const memGB = os.totalmem() / 1e9;
const nucleos = os.cpus().length;
let abas = memGB <= 9 ? Math.max(1, Math.min(3, Math.floor(nucleos / 2))) : Math.max(1, Math.round(nucleos * 0.6));
const de = opt("--de");
const ate = opt("--ate");
const totalComp = Math.max(1, Math.round(Number(projeto.duracao) * fpsNum));
const q0 = Math.max(0, Math.min(totalComp - 1, de !== undefined ? Math.round(Number(de) * fpsNum) : 0));
const q1 = Math.max(q0, Math.min(totalComp - 1, ate !== undefined ? Math.round(Number(ate) * fpsNum) - 1 : totalComp - 1));
const totalQ = q1 - q0 + 1;
// navegador interno do Remotion: o da pasta do Editor (não baixa um por projeto)
const nav = await navegador();

console.log("==============================================");
console.log(`  Editor · renderizando "${nome}"`);
console.log(`  ${rotuloRes} · ${fpsNum} fps · qualidade ${qualidade}`);
console.log("==============================================");
const ff = (a) => spawnSync(process.execPath, [cli, "ffmpeg", "-hide_banner", "-nostdin", ...a], { encoding: "utf8", maxBuffer: 64 * 1024 * 1024 });
// ---- masterização do som: deixa no volume do Instagram (−14 LUFS, picos até −1,5 dB), sem mexer no vídeo
// (loudnorm em duas passadas, com o ffmpeg que vem junto com o Remotion)
function masterizar(arquivo) {
  try {
    const alvo = "I=-14:TP=-1.5:LRA=11";
    const m = ff(["-i", arquivo, "-vn", "-af", `loudnorm=${alvo}:print_format=json`, "-f", "null", "-"]);
    const js = /\{[^{}]*"input_i"[^{}]*\}/.exec((m.stderr || "") + (m.stdout || ""));
    if (!js) throw new Error("sem medição");
    const v = JSON.parse(js[0]);
    if (!isFinite(Number(v.input_i)) || Number(v.input_i) < -60) return; // sem som
    const tmp = arquivo.replace(/\.mp4$/i, ".master.mp4");
    const filtro = `loudnorm=${alvo}:measured_I=${v.input_i}:measured_TP=${v.input_tp}:measured_LRA=${v.input_lra}:measured_thresh=${v.input_thresh}:offset=${v.target_offset}:linear=true`;
    const r = ff(["-y", "-i", arquivo, "-map", "0:v:0", "-map", "0:a:0", "-c:v", "copy", "-af", `${filtro},aresample=48000`, "-c:a", "aac", "-b:a", Q.audio, "-movflags", "+faststart", tmp]);
    if (r.status !== 0 || !fs.existsSync(tmp) || fs.statSync(tmp).size < 1000) throw new Error(r.stderr?.slice(-400));
    fs.renameSync(tmp, arquivo);
    console.log(`som masterizado: ${Number(v.input_i).toFixed(1)} → −14 LUFS`);
  } catch (e) {
    console.log("aviso: não consegui masterizar o som (o vídeo está pronto do mesmo jeito).");
  }
}

// painel de progresso: a prévia é uma etapa da edição; o render final é uma etapa própria ("Vídeo final")
const ETAPA = qualidade === "leve" ? "previa" : "render";
const TIPO = qualidade === "leve" ? "edicao" : "render";
const prog = (estado, dados) => evento(nome, ETAPA, estado, dados, TIPO);
prog("andando", { p: 0, detalhe: "preparando" });
const inicio = Date.now();

// ======================================================================
// O RENDER EM BLOCOS (com vigia). Em 4K, ou com o computador ocupado, o navegador do Remotion às vezes cai no meio
// e o render ficava parado para sempre, sem erro. Agora: o projeto é empacotado UMA vez; o vídeo sai em blocos de
// alguns segundos; se um bloco cai ou fica mais de 2 min e meio sem andar, só ele é refeito (com menos abas e,
// se insistir, dividido ao meio). O som é tirado inteiro de uma vez e juntado no fim, então não existe emenda no áudio.
// ======================================================================
const PARTES = path.resolve("trabalho", "render-partes");
const PARADO_MS = (Number(process.env.CAPSULA_VIGIA_S) || 150) * 1000; // sem nenhum sinal de vida por 2 min e meio = travou
const BLOCO = altura >= 3840 ? 240 : altura >= 2560 ? 360 : 900; // quadros por bloco (em 4K, blocos menores: é onde o navegador mais cai)
let pacote = null;
let filhoAtual = null;
const matar = (f) => {
  if (!f || f.exitCode !== null || f.signalCode !== null) return;
  try {
    if (process.platform === "win32") spawnSync("taskkill", ["/pid", String(f.pid), "/T", "/F"], { stdio: "ignore" });
    else process.kill(-f.pid, "SIGKILL"); // o grupo inteiro (navegador e leitor de vídeo juntos)
  } catch {
    try {
      f.kill("SIGKILL");
    } catch {
      /* já terminou */
    }
  }
};
const limpar = () => {
  matar(filhoAtual);
  for (const p of [pacote, PARTES]) {
    try {
      if (p) fs.rmSync(p, { recursive: true, force: true });
    } catch {
      /* sem problema */
    }
  }
};
for (const sinal of ["SIGINT", "SIGTERM", "SIGHUP"]) {
  process.on(sinal, () => {
    limpar();
    prog("erro", { detalhe: "o render foi interrompido" });
    process.exit(130);
  });
}
const falhar = (msg) => {
  limpar();
  prog("erro", { detalhe: "o render parou: o Claude está vendo o que houve" });
  console.log(`\nERRO: ${msg}`);
  console.log("Copie as mensagens acima e mostre para a sua IA.");
  process.exit(1);
};

// roda o Remotion uma vez (um bloco de vídeo, ou o som) com vigia. Devolve { ok, motivo, fim }.
// "Vivo" = os quadros estão AVANÇANDO (não basta sair texto: travado, o Remotion às vezes continua escrevendo).
// Quando o navegador cai, o Remotion tenta abrir outro sozinho e costuma ficar parado para sempre: aqui a queda
// encerra a tentativa na hora e o bloco é refeito do zero.
const rodar = (args, aoAndar) =>
  new Promise((resolve) => {
    const filho = spawn(process.execPath, [cli, ...args], { stdio: ["ignore", "pipe", "pipe"], detached: process.platform !== "win32" });
    filhoAtual = filho;
    let vivo = Date.now();
    let motivo = "";
    let fim = "";
    let andou = "";
    const le = (buf) => {
      for (const linha of buf.toString().split(/\r?\n|\r/)) {
        const m = /(Render|Encod|Stitch)\w*\D*?(\d+)\s*\/\s*(\d+)/i.exec(linha);
        if (m) {
          const chave = m[1].slice(0, 3).toLowerCase() + m[2];
          if (chave !== andou) {
            andou = chave;
            vivo = Date.now();
          }
          if (m[1].toLowerCase().startsWith("render")) aoAndar?.(Number(m[2]));
          continue;
        }
        if (!linha.trim() || /^\s*[━─▇█]+/.test(linha)) continue;
        if (!andou) vivo = Date.now(); // antes do primeiro quadro (abrindo o navegador), qualquer linha conta
        if (/browser crashed|Target closed|Session closed|Page crashed|Request closed/i.test(linha) && !motivo) {
          motivo = "caiu (o navegador fechou sozinho)";
          setTimeout(() => matar(filho), 200);
        }
        if (!/^\s*(Bundl|Getting comp|Composition|Codec|Output|Concurrency|\+\s|at )/.test(linha)) fim = (fim + linha + "\n").slice(-1500);
      }
    };
    filho.stdout.on("data", le);
    filho.stderr.on("data", le);
    const vigia = setInterval(() => {
      if (Date.now() - vivo > PARADO_MS && !motivo) {
        motivo = "ficou parado (o navegador travou)";
        matar(filho);
      }
    }, 3000);
    filho.on("error", (e) => {
      clearInterval(vigia);
      filhoAtual = null;
      resolve({ ok: false, motivo: "não conseguiu começar", fim: String(e?.message || e) });
    });
    filho.on("exit", (codigo) => {
      clearInterval(vigia);
      filhoAtual = null;
      resolve({ ok: codigo === 0 && !motivo, motivo: motivo || `parou com erro (código ${codigo ?? "?"})`, fim });
    });
  });

const comuns = () => [
  `--props=${JSON.stringify({ fps: fpsNum })}`,
  `--gl=${gl}`,
  "--timeout=120000",
  "--log=info",
  ...(nav.executavel ? [`--browser-executable=${nav.executavel}`, `--chrome-mode=${nav.modo}`] : []),
];
const argsBloco = (a, b, arq) => [
  "render", pacote, "Edicao", arq,
  ...comuns(),
  `--frames=${a}-${b}`,
  "--muted",
  `--scale=${escala}`,
  `--image-format=${Q.img}`,
  ...(Q.img === "jpeg" ? ["--jpeg-quality=90"] : []),
  "--codec=h264", `--crf=${Q.crf}`, `--x264-preset=${Q.preset}`, "--pixel-format=yuv420p", "--color-space=bt709",
  `--concurrency=${abas}`,
  ...(memGB <= 9 || abas <= 2 ? ["--offthreadvideo-cache-size-in-bytes=1000000000"] : []),
];

const abasNormal = abas;
let feitos = 0; // quadros de blocos já prontos
let quedas = 0;
const passos = {};
const anda = (n) => {
  const q = Math.min(totalQ, feitos + n);
  prog("andando", { feito: q, total: totalQ, unidade: "quadros desenhados", p: 0.9 * (q / totalQ) });
  const pct = Math.floor((q / totalQ) * 10) * 10;
  if (pct > (passos.quadros ?? -1)) {
    passos.quadros = pct;
    console.log(`  quadros: ${pct}%`);
  }
};
const lista = [];
// um bloco [a, b]: duas tentativas; se cair nas duas, divide ao meio (até pedaços de ~1 s)
async function bloco(a, b) {
  for (let t = 1; t <= 2; t++) {
    const arq = path.join(PARTES, `v${String(lista.length).padStart(4, "0")}_${a}-${b}.mp4`);
    fs.rmSync(arq, { force: true });
    const r = await rodar(argsBloco(a, b, arq), (n) => anda(n));
    if (r.ok && fs.existsSync(arq) && fs.statSync(arq).size > 1000) {
      lista.push(arq);
      feitos += b - a + 1;
      anda(0);
      if (quedas <= 1) abas = abasNormal; // uma queda só: foi azar, volta à velocidade normal; mais de uma: segue leve
      return;
    }
    quedas++;
    if (quedas > 14) falhar(`o render caiu vezes demais (${quedas}). Feche outros programas e tente de novo; se continuar, use uma resolução menor (--resolucao 1080).\n${r.fim}`);
    const menos = Math.max(1, Math.floor(abas / 2));
    console.log(`  o trecho ${(a / fpsNum).toFixed(1)}–${((b + 1) / fpsNum).toFixed(1)} s ${r.motivo}: refazendo só ele${menos < abas ? ` (com ${menos} aba${menos > 1 ? "s" : ""} em vez de ${abas}, mais leve)` : ""}...`);
    abas = menos;
    await new Promise((x) => setTimeout(x, 2500));
  }
  if (b - a + 1 <= Math.max(30, Math.round(fpsNum))) falhar(`não consegui renderizar o trecho ${(a / fpsNum).toFixed(2)}–${((b + 1) / fpsNum).toFixed(2)} s. Tire quadros desse trecho (./editor quadros ${nome} ${(a / fpsNum).toFixed(1)}) para ver se a edição tem algum erro ali.`);
  const meio = a + Math.floor((b - a + 1) / 2);
  console.log("  dividindo esse trecho ao meio...");
  await bloco(a, meio - 1);
  await bloco(meio, b);
}

try {
  fs.rmSync(PARTES, { recursive: true, force: true });
  fs.mkdirSync(PARTES, { recursive: true });
  const { bundle } = await import("@remotion/bundler");
  pacote = await bundle({ entryPoint: path.resolve("src/index.ts"), enableCaching: false });
  console.log("  quadros: 0%");
  passos.quadros = 0;
  for (let a = q0; a <= q1; a += BLOCO) await bloco(a, Math.min(q1, a + BLOCO - 1));

  // ---- o som inteiro de uma vez (voz + efeitos), sem imagem
  prog("andando", { p: 0.91, detalhe: "juntando o som", forcar: true });
  const wav = path.join(PARTES, "som.wav");
  // soSom: a edição não desenha o vídeo nessa passada (só toca a voz e os efeitos), então ela leva segundos
  const argsSom = ["render", pacote, "Edicao", wav, ...comuns().filter((x) => !x.startsWith("--props=")), `--props=${JSON.stringify({ fps: fpsNum, soSom: true })}`, `--frames=${q0}-${q1}`, "--codec=wav", `--concurrency=${Math.max(1, Math.min(4, abasNormal))}`];
  let som = await rodar(argsSom);
  if (!som.ok || !fs.existsSync(wav)) som = await rodar(argsSom);
  if (!som.ok || !fs.existsSync(wav)) falhar(`o vídeo foi desenhado, mas não consegui montar o som.\n${som.fim}`);

  // ---- junta os blocos (sem recomprimir) e põe o som
  prog("andando", { p: 0.94, detalhe: "juntando o vídeo", forcar: true });
  console.log("  vídeo: juntando");
  const txt = path.join(PARTES, "lista.txt");
  fs.writeFileSync(txt, lista.map((f) => `file '${f.split(path.sep).join("/").replace(/'/g, "'\\''")}'`).join("\n") + "\n");
  fs.mkdirSync(path.dirname(saida), { recursive: true });
  const tmpSaida = saida.replace(/\.mp4$/i, "") + ".montando.mp4";
  const j = ff(["-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", txt, "-i", wav, "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy", "-c:a", "aac", "-b:a", Q.audio, "-shortest", "-movflags", "+faststart", tmpSaida]);
  if (j.status !== 0 || !fs.existsSync(tmpSaida) || fs.statSync(tmpSaida).size < 1000) falhar(`não consegui juntar os blocos do vídeo.\n${(j.stderr || "").slice(-600)}`);
  // confere se saíram todos os quadros (nenhum bloco faltando ou repetido)
  const conta = spawnSync(process.execPath, [cli, "ffprobe", "-v", "error", "-select_streams", "v:0", "-count_packets", "-show_entries", "stream=nb_read_packets", "-of", "csv=p=0", tmpSaida], { encoding: "utf8" });
  const nq = Number((conta.stdout || "").trim().split(/\s+/)[0]);
  if (conta.status === 0 && Number.isFinite(nq) && nq > 0 && Math.abs(nq - totalQ) > 1) {
    fs.rmSync(tmpSaida, { force: true });
    falhar(`o vídeo saiu com ${nq} quadros e devia ter ${totalQ}. Rode o render de novo.`);
  }
  fs.rmSync(saida, { force: true });
  fs.renameSync(tmpSaida, saida);
} catch (e) {
  falhar(`o render parou: ${String(e?.message || e).slice(0, 600)}`);
}
limpar();

prog("andando", { p: 0.96, detalhe: "acertando o volume do som", forcar: true });
masterizar(saida);
// confere se os efeitos estão no som (não para o render se não der). O uv é o da pasta do Editor, mesmo quando o
// render vem dos dois cliques no Renderizar.bat (que só põe o Node no caminho).
try {
  const M = path.join(raizEditor, ".motor");
  const uvLocal = path.join(M, "bin", process.platform === "win32" ? "uv.exe" : "uv");
  const env = {
    ...process.env,
    UV_CACHE_DIR: process.env.UV_CACHE_DIR || path.join(M, "cache-uv"),
    UV_PYTHON_INSTALL_DIR: process.env.UV_PYTHON_INSTALL_DIR || path.join(M, "python"),
    UV_TOOL_DIR: process.env.UV_TOOL_DIR || path.join(M, "uv-ferramentas"),
    UV_PYTHON_PREFERENCE: "only-managed",
    UV_NO_MODIFY_PATH: "1",
    PYTHONUTF8: "1",
    PYTHONIOENCODING: "utf-8",
  };
  spawnSync(fs.existsSync(uvLocal) ? uvLocal : "uv", ["run", "-q", path.join(FERRAMENTAS, "conferir_som.py"), saida, process.cwd()], { stdio: "inherit", env });
} catch {
  /* sem uv aqui: tudo bem */
}
prog("feito", { pronto: ETAPA === "render" ? path.relative(raizEditor, saida).split(path.sep).join("/") : undefined });
const seg = Math.round((Date.now() - inicio) / 1000);
const mb = (fs.statSync(saida).size / 1e6).toFixed(0);
console.log("\n==============================================");
console.log(`  PRONTO em ${Math.floor(seg / 60)} min ${seg % 60} s · ${mb} MB` + (quedas ? ` · ${quedas} trecho(s) refeito(s) sozinho(s)` : ""));
console.log(`  ${saida}`);
console.log("==============================================");
if (process.env.CAPSULA_RUN !== "teste") {
  // o teste da instalação não abre janela
  if (process.platform === "darwin") spawnSync("open", ["-R", saida]);
  else if (process.platform === "win32") spawnSync("explorer", ["/select,", saida]);
}
process.exit(0);
