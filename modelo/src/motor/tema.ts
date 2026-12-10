import React from "react";
import { continueRender, delayRender, Easing, interpolate, spring, staticFile } from "remotion";
import projeto from "../projeto.json";

// ======================================================================
// Tema do Editor v3 (Dynamic Word). Não precisa mexer aqui.
// A cor da palavra gigante vem de src/projeto.json → "cor": "limao" (padrão), "champanhe", "dourado" ou uma cor "#RRGGBB".
// Fonte única: Inter (400 nas palavrinhas, 600 nos cartões, 700 na palavra gigante), arquivos em public/fonts.
// ======================================================================
const P = projeto as { fps: number; cor?: string; nome?: string };

// FPS acompanha o render (a Edicao chama definirFPS com o fps da composição antes de desenhar)
export let FPS = P.fps || 30;
export const definirFPS = (f: number) => {
  FPS = f;
};
export const W = 1080;
export const H = 1920;
export const sec = (s: number) => Math.round(s * FPS);
export const clamp = { extrapolateLeft: "clamp", extrapolateRight: "clamp" } as const;
export const r2 = (v: number) => Math.round(v * 100) / 100; // nada de números minúsculos no transform (derruba o render)
export const c01 = (x: number) => Math.max(0, Math.min(1, x));
export const lerp = (a: number, b: number, p: number) => a + (b - a) * p;

// ---------- curvas com nome (nada linear, nada entrando junto) ----------
export const CURVA = {
  entraFreia: Easing.bezier(0.16, 1, 0.3, 1), // entra rápido e freia no final (entrada padrão)
  aceleraSai: Easing.bezier(0.7, 0, 0.84, 0), // saídas
  vaiEVem: Easing.bezier(0.65, 0, 0.35, 1), // de um ponto a outro, traços se desenhando
  passaDoPonto: Easing.bezier(0.34, 1.56, 0.64, 1), // pop de pílula, botão
  suave: Easing.bezier(0.4, 0, 0.2, 1),
};
export type Curva = (x: number) => number;
export const tw = (t: number, a: number, b: number, de = 0, ate = 1, curva: Curva = CURVA.entraFreia) => interpolate(t, [a, b], [de, ate], { ...clamp, easing: curva });
export const mola = (t: number, em: number, damping = 13, stiffness = 190, mass = 0.7) => spring({ frame: Math.max(0, (t - em) * FPS), fps: FPS, config: { damping, stiffness, mass } });

// ---------- área de segurança (1080×1920) ----------
// 285 px em cima (o feed corta o Reels em 4:5), 450 px embaixo (legenda e botões do app), 35 px dos lados
// e a coluna de botões da direita (x > 940 a partir de y 980). Texto, cartão e botão: tudo DENTRO.
export const ZONA = { topo: 285, base: 450, lado: 35 };
export const SEGURA = { topo: 300, base: H - ZONA.base, esquerda: ZONA.lado, direita: W - ZONA.lado, botoesX: 940, botoesY: 980 };

// ---------- paleta da palavra gigante ----------
export type Paleta = { cheia: string; clara: string; funda: string; brilho: string; contorno: string; botao: string; tinta: string };
export const PALETAS = {
  // a cor das referências, medida nos quadros: assentada #CED083–#E3E790, entrando quase branca
  limao: { cheia: "#E2E68C", clara: "#F8FACB", funda: "#C6CA68", brilho: "rgba(236,243,140,0.95)", contorno: "#E6EA92", botao: "#E4EA8A", tinta: "#1B1D0C" },
  champanhe: { cheia: "#E8C994", clara: "#FCEED6", funda: "#C8A267", brilho: "rgba(244,208,150,0.95)", contorno: "#EDCF9C", botao: "#EBD0A0", tinta: "#22180C" },
  dourado: { cheia: "#F6C453", clara: "#FFE9B0", funda: "#D69C34", brilho: "rgba(255,192,72,0.95)", contorno: "#F7C75C", botao: "#F6C453", tinta: "#261904" },
} satisfies Record<string, Paleta>;
export type NomePaleta = keyof typeof PALETAS;

const rgb = (h: string): [number, number, number] | null => {
  const m = /^#?([0-9a-f]{6})$/i.exec(h.trim());
  if (!m) return null;
  const v = parseInt(m[1], 16);
  return [(v >> 16) & 255, (v >> 8) & 255, v & 255];
};
const mistura = ([r, g, b]: number[], [r2_, g2, b2]: number[], k: number) =>
  `#${[r + (r2_ - r) * k, g + (g2 - g) * k, b + (b2 - b) * k].map((x) => Math.round(x).toString(16).padStart(2, "0")).join("")}`;
/** paleta a partir de um nome ("limao") ou de uma cor "#RRGGBB" */
export const paletaDe = (cor?: string): Paleta => {
  const c = (cor || "limao").trim();
  if (c in PALETAS) return PALETAS[c as NomePaleta];
  const x = rgb(c);
  if (!x) return PALETAS.limao;
  const branco = [255, 255, 255];
  const preto = [0, 0, 0];
  return {
    cheia: mistura(x, x, 0),
    clara: mistura(x, branco, 0.68),
    funda: mistura(x, preto, 0.16),
    brilho: `rgba(${x[0]},${x[1]},${x[2]},0.95)`,
    contorno: mistura(x, branco, 0.12),
    botao: mistura(x, branco, 0.06),
    tinta: mistura(x, preto, 0.88),
  };
};
export const PALETA = paletaDe(P.cor);
const Ctx = React.createContext<Paleta>(PALETA);
export const PaletaProvider = Ctx.Provider;
export const usePaleta = () => React.useContext(Ctx);

// ---------- fonte ----------
// "InterDW" = os arquivos Inter da pasta public/fonts do projeto: não depende do Inter instalado no computador.
export const INTER = '"InterDW", Inter, sans-serif';
const PESOS = ["400", "600", "700"];
let pedidas = false;
let prontas = false;
export const fontesProntas = () => prontas;
export const carregarFontes = () => {
  if (pedidas || typeof document === "undefined") return;
  pedidas = true;
  if (typeof FontFace === "undefined") return;
  const h = delayRender("fontes");
  Promise.all(PESOS.map((w) => new FontFace("InterDW", `url(${staticFile(`fonts/inter-latin-${w}-normal.woff2`)})`, { weight: w }).load().then((x) => document.fonts.add(x))))
    .then(() => {
      prontas = true;
    })
    .catch((e) => console.error(e))
    .then(() => continueRender(h));
};

// largura de um texto na fonte da palavra gigante (Inter 700, espaçamento −0,045 em), em px, para tam = 1
const cacheLarg = new Map<string, number>();
let ctx2d: CanvasRenderingContext2D | null = null;
export const larguraPalavra = (texto: string, peso = 700, espaco = -0.045): number => {
  const k = `${peso}|${espaco}|${texto}`;
  const c = cacheLarg.get(k);
  if (c !== undefined) return c;
  let w = texto.length * 0.58 + espaco * texto.length; // estimativa (antes da fonte carregar)
  if (typeof document !== "undefined") {
    ctx2d = ctx2d || document.createElement("canvas").getContext("2d");
    if (ctx2d) {
      ctx2d.font = `${peso} 100px ${INTER}`;
      w = ctx2d.measureText(texto).width / 100 + espaco * texto.length;
    }
  }
  if (prontas) cacheLarg.set(k, w); // só guarda a medida feita com a fonte certa
  return w;
};
