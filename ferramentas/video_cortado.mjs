// Garante que o vídeo cortado (public/video.mp4) existe antes de abrir o Studio, tirar quadros ou renderizar.
// O modo limpeza (./editor limpar) apaga esse arquivo nos vídeos já renderizados; aqui ele é refeito sozinho
// a partir do vídeo original (./editor refazer <projeto>), igual ao que era.
//   node ../../ferramentas/video_cortado.mjs     (dentro da pasta do projeto)
import { spawnSync } from "node:child_process";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const FERRAMENTAS = path.dirname(fileURLToPath(import.meta.url));
const RAIZ = path.dirname(FERRAMENTAS);

export function garantirVideo(dir = process.cwd()) {
  const ler = (p) => {
    try {
      return JSON.parse(fs.readFileSync(path.join(dir, p), "utf8"));
    } catch {
      return null;
    }
  };
  const pj = ler("src/projeto.json");
  const mapa = ler("trabalho/mapa.json");
  if (!pj || !mapa?.pedacos) return true; // projeto sem corte do Editor: nada a fazer
  if (fs.existsSync(path.join(dir, "public", pj.video || "video.mp4"))) return true;
  console.log("O vídeo cortado deste projeto foi apagado pelo modo limpeza. Refazendo a partir do original...");
  // o uv do Editor (o Renderizar.bat do Windows chama o node direto, sem o ./editor)
  const M = path.join(RAIZ, ".motor");
  const win = process.platform === "win32";
  const uvLocal = path.join(M, "bin", win ? "uv.exe" : "uv");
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
  const r = spawnSync(fs.existsSync(uvLocal) ? uvLocal : "uv", ["run", "-q", path.join(FERRAMENTAS, "cortar.py"), "refazer", dir], {
    stdio: "inherit",
    env,
    cwd: RAIZ,
  });
  const ok = r.status === 0 && fs.existsSync(path.join(dir, "public", (ler("src/projeto.json") || pj).video || "video.mp4"));
  if (!ok) console.log("ERRO: não consegui refazer o vídeo cortado. Copie as mensagens acima e mostre para a sua IA.");
  return ok;
}

if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  process.exit(garantirVideo() ? 0 : 1);
}
