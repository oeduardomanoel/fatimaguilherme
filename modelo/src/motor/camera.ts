import React from "react";
import cabeca from "../cabeca.json";
import palavras from "../palavras.json";
import { r2 } from "./tema";

// ======================================================================
// CABEÇA E CÂMERA (não precisa mexer aqui).
//  cabecaEm(t)  → onde estão o topo da cabeça, o queixo e o centro do rosto no quadro 1080×1920 (medido pelo
//                 ./editor recortar em src/cabeca.json). É o que deixa a <Edicao> pôr cada peça no lugar sozinha.
//  plano(em, z, chicote) → um plano da câmera: começa em `em` (s), zoom `z` (1 = aberto; 1,3–1,4 = fechado),
//                 chicote = de onde vem o borrão da troca ("h", "-h", "v", "-v" ou "nao").
//  entre(de, ate) → as palavras faladas nesse trecho, com o tempo de cada uma (de src/palavras.json).
// ======================================================================
type Cab = { fps: number; topo: number[]; queixo: number[]; cx: number[] };
const C = cabeca as Cab;
const PADRAO = { topo: 620, queixo: 1250, cx: 540 };
export const cabecaMedida = C.topo.some((v) => v >= 0);

const perto = (arr: number[], q: number) => {
  if (!arr.length) return -1;
  const n = arr.length;
  const q0 = Math.max(0, Math.min(n - 1, q));
  for (let k = 0; k < Math.round(3 * (C.fps || 30)); k++) {
    if (q0 - k >= 0 && arr[q0 - k] >= 0) return arr[q0 - k];
    if (q0 + k < n && arr[q0 + k] >= 0) return arr[q0 + k];
  }
  return -1;
};
const mediana = (arr: number[], padrao: number) => {
  const v = arr.filter((x) => x >= 0).sort((a, b) => a - b);
  return v.length ? v[Math.floor(v.length / 2)] : padrao;
};
/** a cabeça na média do vídeo (onde a câmera aproxima por padrão) */
export const CABECA = { topo: mediana(C.topo, PADRAO.topo), queixo: mediana(C.queixo, PADRAO.queixo), cx: mediana(C.cx, PADRAO.cx) };
/** a cabeça no instante t (s), no quadro 1080×1920 sem zoom */
export const cabecaEm = (t: number) => {
  const q = Math.round(t * (C.fps || 30));
  const topo = perto(C.topo, q);
  const queixo = perto(C.queixo, q);
  const cx = perto(C.cx, q);
  return { topo: topo >= 0 ? topo : CABECA.topo, queixo: queixo >= 0 ? queixo : CABECA.queixo, cx: cx >= 0 ? cx : CABECA.cx };
};

// ---------- palavras faladas ----------
export type Pal = [string, number]; // [palavra, quando é falada]
const PALS = palavras as { w: string; s: number; e: number }[];
/** as palavras faladas entre `de` e `ate` (s), com o tempo de cada uma: cima: entre(0.59, 1.2) */
export const entre = (de: number, ate: number): Pal[] => PALS.filter((p) => p.s >= de - 0.02 && p.s < ate - 0.01).map((p) => [p.w.trim(), p.s]);
/** lista escrita à mão: m(["eu", 0.59], ["editei", 0.83]) */
export const m = (...l: Pal[]): Pal[] => l;

// ---------- planos e câmera ----------
export type Chicote = "h" | "-h" | "v" | "-v" | "nao";
export type Plano = { em: number; z: number; ox?: number; oy?: number; chicote?: Chicote; push?: number; som?: string | false; livre?: boolean };
// a câmera aproxima no rosto: centro do rosto em x e um pouco abaixo do meio da cabeça em y
const OX = CABECA.cx;
const OY = Math.round((CABECA.topo + CABECA.queixo) / 2 + 40);
/** um plano: plano(3.95, 1.36, "v") */
export const plano = (em: number, z = 1, chicote: Chicote = "h", extra: Partial<Plano> = {}): Plano => ({ em, z, chicote, ...extra });

// limite do zoom: o topo da cabeça não sobe acima de y 360 na tela (senão a palavra gigante não cabe atrás dela).
// Pessoa alta no quadro = o fechado aproxima menos, sozinho. livre: true desliga o limite naquele plano.
const TOPO_MIN = 360;
const zoomDe = (pl: Plano) => {
  if (pl.livre) return pl.z;
  const c = cabecaEm(pl.em + 0.15);
  const oy = pl.oy ?? OY;
  if (oy - c.topo < 40) return pl.z;
  return Math.min(pl.z, Math.max(1, (oy - TOPO_MIN) / (oy - c.topo)));
};

export const camera = (planos: Plano[], batidas: [number, number][]) => {
  const zs = planos.map(zoomDe);
  const idx = (t: number) => {
    let i = 0;
    for (let j = 0; j < planos.length; j++) if (t >= planos[j].em - 1e-6) i = j;
    return i;
  };
  const JANELA = 0.075; // ~4,5 quadros de cada lado do corte a 60 qps (3–4 quadros a 30 qps nas referências)
  const zoomEm = (t: number) => {
    const i = idx(t);
    const pl = planos[i];
    return zs[i] * (1 + (pl.push ?? 0.028) * (t - pl.em));
  };
  const origem = (t: number) => {
    const pl = planos[idx(t)];
    return { ox: pl.ox ?? OX, oy: pl.oy ?? OY };
  };
  /** um ponto do vídeo (x, y sem zoom) → onde ele aparece na tela no instante t */
  const naTela = (t: number, x: number, y: number) => {
    const z = zoomEm(t);
    const { ox, oy } = origem(t);
    return { x: ox + (x - ox) * z, y: oy + (y - oy) * z };
  };
  const em = (t: number) => {
    const i = idx(t);
    const pl = planos[i];
    const zoom = zoomEm(t);
    const { ox, oy } = origem(t);
    // chicote: o plano que sai acelera para um lado borrando, o que entra chega do outro lado freando
    let dx = 0;
    let dy = 0;
    let bx = 0;
    let by = 0;
    let esc = 1;
    const ap = (pp: Plano, e: number, sinal: number) => {
      const c = pp.chicote ?? "h";
      if (c === "nao") return;
      const s = c.startsWith("-") ? -1 : 1;
      // o deslocamento nunca passa do que a ampliação cobre (senão aparece a borda preta do quadro)
      const desl = 230 * e * e * sinal * s;
      const b = 85 * e * e;
      esc = 1 + 0.48 * e * e;
      if (c.endsWith("h")) {
        dx = desl;
        bx = b;
      } else {
        dy = desl;
        by = b;
      }
    };
    const prox = planos[i + 1];
    if (prox && t > prox.em - JANELA) ap(prox, (t - (prox.em - JANELA)) / JANELA, 1);
    else if (i > 0 && t < pl.em + JANELA) ap(pl, 1 - (t - pl.em) / JANELA, -1);
    // tremida curta nas batidas (decai em ~0,2 s)
    let tx = 0;
    let ty = 0;
    for (const [a, amp] of batidas) {
      const d = t - a;
      if (d < 0 || d > 0.3) continue;
      const kk = amp * Math.exp(-d / 0.07);
      tx += kk * Math.sin(d * 95);
      ty += kk * Math.cos(d * 77) * 0.7;
    }
    return {
      // vai em TUDO (vídeo e texto juntos borram no chicote, como nas referências)
      grupo: { transform: `translate(${r2(dx + tx)}px, ${r2(dy + ty)}px) scale(${r2(esc)})` } as React.CSSProperties,
      bx,
      by,
      // só no vídeo (e no recorte da pessoa): o enquadramento do plano + o push-in lento
      video: { transformOrigin: `${r2(ox)}px ${r2(oy)}px`, transform: `scale(${Math.round(zoom * 1000) / 1000})` } as React.CSSProperties,
    };
  };
  return { em, zoomEm, naTela, idx };
};
