// Navegador interno do Remotion (desenha os quadros do vídeo).
// Fica UMA vez só na pasta do Editor (node_modules/.remotion) e é usado por todos os projetos.
// Plano B: a variável CAPSULA_CHROME com o caminho de um Chrome instalado.
import path from "node:path";
import { fileURLToPath } from "node:url";

const RAIZ = path.resolve(path.dirname(fileURLToPath(import.meta.url)), "..");

export async function navegador() {
  if (process.env.CAPSULA_CHROME) return { executavel: process.env.CAPSULA_CHROME, modo: "chrome-for-testing" };
  const { ensureBrowser } = await import("@remotion/renderer");
  const volta = process.cwd();
  process.chdir(RAIZ); // o Remotion procura/baixa o navegador a partir da pasta atual
  try {
    const s = await ensureBrowser();
    return { executavel: "path" in s ? s.path : null, modo: "headless-shell" };
  } finally {
    process.chdir(volta);
  }
}
