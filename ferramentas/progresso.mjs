// Anota o andamento de uma etapa para o painel de progresso (o mesmo do progresso.py, para as ferramentas em Node).
// Só acrescenta uma linha em .motor/progresso.log; nunca para a ferramenta se algo der errado aqui.
// Desligar o painel: variável CAPSULA_SEM_PAINEL=1.
import { spawn } from "node:child_process";
import fs from "node:fs";
import path from "node:path";
import { fileURLToPath } from "node:url";

const AQUI = path.dirname(fileURLToPath(import.meta.url));
const RAIZ = path.resolve(AQUI, "..");
const LOG = path.join(RAIZ, ".motor", "progresso.log");
export const PORTA = Number(process.env.CAPSULA_PORTA_PAINEL || 8795);
const ultimo = new Map();

const ativo = () => process.env.CAPSULA_SEM_PAINEL !== "1" && fs.existsSync(path.join(RAIZ, ".motor"));

/** etapa: transcrever · cortar · recortar · montar · conferir · previa · render
 *  estado: andando · feito · erro · esperando
 *  dados: { feito, total, unidade, detalhe, p (0–1), pronto, forcar (não pula pela regra de 1 por segundo) } */
export function evento(proj, etapa, estado = "andando", dados = {}, tipo = "edicao") {
  if (!ativo()) return;
  try {
    const agora = Date.now() / 1000;
    const k = `${proj}|${etapa}`;
    const a = ultimo.get(k);
    if (a && a.estado === estado && agora - a.t < 1 && !dados.forcar) return; // no máximo uma linha por segundo
    ultimo.set(k, { estado, t: agora });
    const ev = { t: Math.round(agora * 100) / 100, tipo: process.env.CAPSULA_RUN || tipo, proj, etapa, estado };
    for (const [c, v] of Object.entries(dados)) if (v !== undefined && v !== null && c !== "forcar") ev[c] = v;
    try {
      const s = fs.statSync(LOG);
      if (Date.now() - s.mtimeMs > 6 * 3600 * 1000 || s.size > 5e6) fs.writeFileSync(LOG, "");
    } catch {
      /* ainda não existe */
    }
    fs.appendFileSync(LOG, JSON.stringify(ev) + "\n");
    if (estado === "andando" && (!a || a.estado !== "andando")) garantirServidor();
  } catch {
    /* o painel é só para olhar: nunca atrapalha a edição */
  }
}

export async function servidorVivo() {
  try {
    const r = await fetch(`http://127.0.0.1:${PORTA}/ping`, { signal: AbortSignal.timeout(600) });
    return (await r.text()) === "editor-progresso";
  } catch {
    return false;
  }
}

let pedido = false;
export function garantirServidor() {
  if (pedido) return;
  pedido = true;
  servidorVivo().then((vivo) => {
    if (vivo) return;
    try {
      spawn(process.execPath, [path.join(AQUI, "progresso", "servidor.mjs")], { detached: true, stdio: "ignore", windowsHide: true, cwd: RAIZ }).unref();
    } catch {
      /* sem painel: tudo bem */
    }
  });
}
