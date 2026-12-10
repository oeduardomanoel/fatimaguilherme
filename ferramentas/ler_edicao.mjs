// Lê o que a edição (src/Video.tsx) passa para a <Edicao>: planos, palavras atrás, palavras na frente, listas, fotos…
// Usado pelo ./editor checar para contar as peças do estilo. Rodar dentro da pasta do projeto.
// Devolve null se não conseguir (o tsc já acusou o erro de código antes).
import { spawnSync } from "node:child_process";
import fs from "node:fs";
import path from "node:path";

export const lerEdicao = async () => {
  const pasta = path.resolve("trabalho");
  const entrada = path.join(pasta, "_ler_edicao.tsx");
  const saida = path.join(pasta, "_ler_edicao.cjs");
  try {
    fs.mkdirSync(pasta, { recursive: true });
    const { build } = await import("esbuild");
    fs.writeFileSync(
      entrada,
      `import { Video } from "../src/Video";
const p: any = (Video as any)({}).props;
const limpa = (l: any) => (Array.isArray(l) ? l : []);
process.stdout.write("@@" + JSON.stringify({ planos: limpa(p.planos), atras: limpa(p.atras), frente: limpa(p.frente), soltas: limpa(p.soltas), listas: limpa(p.listas), fotos: limpa(p.fotos), notificacao: p.notificacao || null, batidas: limpa(p.batidas) }) + "@@");
`,
    );
    await build({ entryPoints: [entrada], outfile: saida, bundle: true, platform: "node", format: "cjs", jsx: "automatic", external: ["react", "react-dom", "remotion"], logLevel: "silent" });
    const r = spawnSync(process.execPath, [saida], { encoding: "utf8", maxBuffer: 32 * 1024 * 1024 });
    const m = /@@(\{[\s\S]*\})@@/.exec(r.stdout || "");
    return m ? JSON.parse(m[1]) : null;
  } catch {
    return null;
  } finally {
    for (const f of [entrada, saida]) fs.rmSync(f, { force: true });
  }
};
