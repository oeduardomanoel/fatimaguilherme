import React from "react";
import { AbsoluteFill, Audio, getInputProps, Img, OffthreadVideo, staticFile, useCurrentFrame, useVideoConfig } from "remotion";
import mascaras from "../mascaras.json";
import projeto from "../projeto.json";
import { cabecaEm, camera, Pal, Plano } from "./camera";
import { Borra, Fotos, Gigante, GiganteDef, ItemDW, Lista, Miudas, Notificacao } from "./pecas";
import { doPapel, picoDe, Som, temSom } from "./som";
import { carregarFontes, definirFPS, FPS, H, INTER, larguraPalavra, PALETA, PaletaProvider, paletaDe, SEGURA, W, ZONA } from "./tema";

// ======================================================================
// A EDIÇÃO (não precisa mexer aqui). O Video.tsx só diz O QUE aparece e QUANDO; a posição e o tamanho de cada peça
// saem daqui, medidos na cabeça da pessoa (src/cabeca.json, do ./editor recortar) e no enquadramento de cada plano.
// Camadas, de baixo para cima: vídeo → fotos e palavras ATRÁS da cabeça → a pessoa recortada → palavras na frente,
// palavrinhas, listas, notificação. Tudo dentro do mesmo grupo de câmera (o chicote borra tudo junto).
// ======================================================================
const PJ = projeto as { video: string; audio?: string; cor?: string; nome?: string; fps: number };
// O render final tira o som numa passada separada (./editor render): nela não precisa desenhar nada, só tocar a voz e os efeitos.
const SO_SOM = (() => {
  try {
    return (getInputProps() as { soSom?: boolean }).soSom === true;
  } catch {
    return false;
  }
})();

// ---------- o que o Video.tsx passa ----------
/** palavra gigante: atrás da cabeça (lista `atras`) ou em contorno no peito (lista `frente`) */
export type Palavra = Omit<GiganteDef, "cx" | "y" | "tam"> & {
  cx?: number; // centro em x (padrão: o meio do quadro; só acompanha a pessoa o quanto precisar para a cabeça ficar atrás das letras)
  y?: number; // topo da caixa da palavra (padrão: calculado pela cabeça)
  tam?: number; // tamanho da letra (padrão: sai do comprimento da palavra, até 260 atrás e até 175 em contorno)
  forte?: boolean; // impacto: tremida de câmera + efeito de batida
  som?: string | false; // efeito automático: outro nome, ou false para nenhum
};
/** linha de palavrinhas soltas (frase sem palavra gigante) */
export type Solta = { lista: Pal[]; ate: number; onde?: "cima" | "peito"; y?: number; tam?: number };
/** checklist de vidro: cada item entra em `a` e marca (✓ ou ✕) em `m` */
export type ListaDef = { itens: ItemDW[]; ate: number; onde?: "cima" | "peito"; y?: number; cx?: number; larg?: number; alt?: number; gap?: number; tam?: number; som?: false };
/** fileira de fotos acima da cabeça, atrás da pessoa (arquivos em public/fotos) */
export type FotosDef = { srcs: string[]; em: number; ate: number; y?: number; alt?: number; larg?: number; leque?: boolean; som?: false };
/** a mensagem do fim + a pílula de ação */
export type NotificacaoDef = { em: number; ate?: number; titulo: string; sub?: string; avatar?: string; botao?: { txt: string; em: number }; onde?: "cima" | "peito"; y?: number; som?: false };

export type EdicaoProps = {
  planos: Plano[];
  batidas?: [number, number][]; // tremidas a mais [tempo, força 6–10] (as palavras `forte` já tremem sozinhas)
  atras?: Palavra[];
  frente?: Palavra[];
  soltas?: Solta[];
  listas?: ListaDef[];
  fotos?: FotosDef[];
  notificacao?: NotificacaoDef;
  som?: React.ReactNode; // <Som/> a mais, além dos automáticos
  sonsAutomaticos?: boolean; // padrão: sim (um efeito por acontecimento, da paleta preparada)
  guia?: boolean; // mostra a área de segurança (só para conferir; nunca no render final)
  semVoz?: boolean;
};

// ---------- máscaras (a pessoa recortada) ----------
const M = mascaras as { fps: number; trechos: number[][] };
const quadroMascara = (t: number) => Math.round(t * (M.fps || PJ.fps));
const temMascara = (t: number) => {
  const q = quadroMascara(t);
  return M.trechos.some(([a, b]) => q >= a && q < b);
};
const VIDEO = staticFile(PJ.video);
const estiloVideo: React.CSSProperties = { position: "absolute", left: 0, top: 0, width: W, height: H, objectFit: "cover" };

const Pessoa: React.FC<{ t: number; video: React.CSSProperties }> = ({ t, video }) => {
  if (!temMascara(t)) return null;
  const src = staticFile(`mask/${quadroMascara(t)}.png`);
  return (
    <AbsoluteFill style={{ overflow: "hidden" }}>
      <Img src={src} style={{ position: "absolute", width: 2, height: 2, opacity: 0 }} />
      <AbsoluteFill style={{ ...video, WebkitMaskImage: `url(${src})`, WebkitMaskSize: "100% 100%", maskImage: `url(${src})`, maskSize: "100% 100%" }}>
        <OffthreadVideo src={VIDEO} muted style={estiloVideo} />
      </AbsoluteFill>
    </AbsoluteFill>
  );
};

// ---------- posições automáticas ----------
type Cam = ReturnType<typeof camera>;
const limita = (v: number, a: number, b: number) => Math.max(a, Math.min(b, v));
const LARG_UTIL = W - 2 * ZONA.lado - 10; // 1000 px
// Medidas tiradas da edição de referência (posicionada à mão, plano por plano):
// tamanho da palavra gigante ATRÁS da cabeça: até 260 (palavra curta: "TWO", "Black."), ocupando uns 880 px de largura
// ("showroom" 200, "banqueta" 190); palavra comprida ("obra de arte") não desce de 150 enquanto couber em 980 px
const tamAtras = (em: number) => Math.min(260, Math.max(880 / em, Math.min(150, 980 / em)));
// a palavra em CONTORNO no peito é menor: até 175, ocupando uns 800 px ("encantado?" 150, "atenção," 170)
const tamContorno = (em: number) => Math.min(175, 800 / em);
const PE_NA_CABECA = 0.13; // o pé das letras passa só um pouco abaixo do topo da cabeça (0,13 do tamanho): a cabeça não tapa o meio da palavra
const Y_CONTORNO = 1130; // pessoa de meio corpo: a palavra em contorno fica no meio do tronco, não colada no queixo
const Y_SOLTA_PEITO = 1250; // idem para a linha de palavrinhas no peito
const Y_LISTA_PEITO = 1100; // idem para a lista
const Y_NOTIF_PEITO = 1190; // idem para a notificação
// centro em x: o MEIO DO QUADRO; só anda para o lado da pessoa o quanto precisar para a cabeça não sair de trás das letras
const centroX = (cabX: number, larg: number, folga = 110) => {
  const meia = Math.max(0, larg / 2 - folga);
  return limita(W / 2, cabX - meia, cabX + meia);
};
// largura da linha de palavrinhas (cada palavra é uma caixa; o espaço entre elas é 0,27 do tamanho)
const largMiudas = (lista: Pal[], tam: number) => lista.reduce((s, p) => s + larguraPalavra(p[0], 400, -0.01) * tam, 0) + 0.27 * tam * Math.max(0, lista.length - 1);

const naCabeca = (cam: Cam, t: number) => {
  const c = cabecaEm(t);
  const topo = cam.naTela(t, c.cx, c.topo);
  const queixo = cam.naTela(t, c.cx, c.queixo);
  return { topo: topo.y, queixo: queixo.y, cx: topo.x };
};

const posAtras = (cam: Cam, g: Palavra): GiganteDef => {
  const t0 = g.em + 0.05;
  const cab = naCabeca(cam, t0);
  const larg1 = larguraPalavra(g.palavra);
  let tam = g.tam !== undefined ? Math.min(g.tam, LARG_UTIL / larg1) : tamAtras(larg1);
  let miuda = g.miuda ?? limita(Math.round(tam * 0.2) + 6, 44, 50);
  const cimaL = g.cima?.length ? largMiudas(g.cima, miuda) : 0;
  if (cimaL > LARG_UTIL - 0.05 * tam) miuda = Math.max(30, Math.floor((miuda * (LARG_UTIL - 0.05 * tam)) / cimaL));
  // o pé das letras (0,86 do tamanho abaixo do topo da caixa) passa um pouco abaixo do topo da cabeça: a palavra fica
  // ATRÁS dela, mas quase inteira à mostra (na referência: "showroom", "luminária", "TWO")
  let y = g.y ?? cab.topo - (0.86 - PE_NA_CABECA) * tam;
  if (g.y === undefined) {
    const yMin = Math.max(ZONA.topo - 0.13 * tam, g.cima?.length ? ZONA.topo + 12 + 1.15 * miuda - 0.14 * tam : -1e9);
    y = Math.max(y, yMin);
  }
  const larg = larg1 * tam;
  const cimaW = g.cima?.length ? largMiudas(g.cima, miuda) : 0;
  let cx = g.cx ?? centroX(cab.cx, larg);
  if (g.cx === undefined) {
    // a palavra (e as palavrinhas de cima, que começam no canto esquerdo dela) dentro da tela
    const maxCx = Math.min(W - ZONA.lado - larg / 2, W - ZONA.lado - cimaW - 0.05 * tam + larg / 2);
    cx = limita(cx, ZONA.lado + larg / 2, Math.max(ZONA.lado + larg / 2, maxCx));
  }
  return { ...g, tam, miuda, y, cx };
};

const posFrente = (cam: Cam, g: Palavra): GiganteDef => {
  const t0 = g.em + 0.05;
  const cab = naCabeca(cam, t0);
  const larg1 = larguraPalavra(g.palavra);
  let tam = g.tam !== undefined ? Math.min(g.tam, LARG_UTIL / larg1) : g.tipo === "contorno" ? tamContorno(larg1) : Math.min(200, 880 / larg1);
  const miuda = g.miuda ?? limita(Math.round(tam * 0.27), 42, 46);
  const temCima = Boolean(g.cima?.length);
  // no peito: as palavrinhas de cima começam abaixo do queixo; as letras não descem da zona segura
  const yDe = (tm: number) => cab.queixo + 14 + (temCima ? 1.15 * miuda : 0) - (temCima ? 0.14 : 0.1) * tm;
  const yAte = (tm: number) => SEGURA.base - 1.06 * tm;
  if (g.y === undefined && yDe(tam) > yAte(tam)) {
    // peito pequeno: diminui a palavra até caber (mínimo 100)
    const caixa = SEGURA.base - cab.queixo - 14 - (temCima ? 1.15 * miuda : 0);
    tam = Math.max(100, Math.min(tam, caixa / (1.06 - (temCima ? 0.14 : 0.1))));
  }
  // meio corpo: no meio do tronco (Y_CONTORNO); pessoa perto: logo abaixo do queixo, até onde a área segura deixa
  const y = g.y ?? Math.min(Math.max(yDe(tam) + 8, Y_CONTORNO - (g.baixo?.length ? 0.6 * miuda : 0)), yAte(tam) - (g.baixo?.length ? 1.2 * miuda : 0));
  const larg = larg1 * tam;
  // no MEIO DO QUADRO (não segue a pessoa: ela pode estar num canto), dentro da área segura e fora da coluna de botões
  const cx = g.cx ?? limita(W / 2, ZONA.lado + larg / 2, Math.max(ZONA.lado + larg / 2, Math.min(SEGURA.botoesX - larg / 2, W - ZONA.lado - larg / 2)));
  return { ...g, tam, miuda, y, cx };
};

// a linha de palavrinhas vai para CIMA da cabeça, a não ser que lá já tenha outra peça (palavra gigante, fotos,
// lista ou a notificação) no mesmo momento: aí ela desce para o PEITO ("virando a NOITE · pra terminar um vídeo")
type Ocupado = (de: number, ate: number) => boolean;
const posSolta = (cam: Cam, s: Solta, ocupado: Ocupado) => {
  const cab = naCabeca(cam, s.lista[0]?.[1] ?? 0);
  let tam = s.tam ?? 50;
  const w = largMiudas(s.lista, tam);
  if (w > LARG_UTIL) tam = Math.floor((tam * LARG_UTIL) / w);
  const altura = 1.15 * tam;
  const cima = Math.max(SEGURA.topo, cab.topo - altura - 46);
  const peito = limita(Math.max(cab.queixo + 40, Y_SOLTA_PEITO), SEGURA.topo, SEGURA.base - altura - 10);
  const t0 = s.lista[0]?.[1] ?? 0;
  const onde = s.onde ?? (cab.topo - altura - 46 >= SEGURA.topo && !ocupado(t0, s.ate) ? "cima" : "peito");
  return { tam, y: s.y ?? (onde === "cima" ? cima : peito) };
};

const posLista = (cam: Cam, l: ListaDef, ocupado: Ocupado = () => false) => {
  const cab = naCabeca(cam, l.itens[0]?.a ?? 0);
  const tam = l.tam ?? 31;
  const alt = l.alt ?? 70;
  const gap = l.gap ?? 12;
  const larg = l.larg ?? limita(Math.ceil(Math.max(...l.itens.map((i) => larguraPalavra(i.txt, 600, -0.01) * tam)) + 44 + 38 + 16 + 14), 480, LARG_UTIL);
  const h = l.itens.length * alt + (l.itens.length - 1) * gap;
  const yCima = Math.max(SEGURA.topo + 10, cab.topo - h - 44);
  const cabeCima = yCima + h <= cab.topo - 6;
  const yPeito = limita(Math.max(cab.queixo + 30, Y_LISTA_PEITO), SEGURA.topo, SEGURA.base - h);
  // em cima se couber e não tiver uma palavra gigante, fotos ou a notificação lá no mesmo momento
  const onde = l.onde ?? (cabeCima && !ocupado(l.itens[0]?.a ?? 0, l.ate) ? "cima" : "peito");
  // em cima acompanha a cabeça (fica sobre ela); no peito fica no meio do quadro
  const cx = l.cx ?? limita(onde === "cima" ? centroX(cab.cx, larg, larg / 2 - 60) : W / 2, ZONA.lado + larg / 2, W - ZONA.lado - larg / 2);
  return { tam, alt, gap, larg, cx, y: l.y ?? (onde === "cima" ? yCima : yPeito) };
};

const posFotos = (cam: Cam, f: FotosDef) => {
  const cab = naCabeca(cam, f.em);
  const y = f.y ?? SEGURA.topo;
  const alt = f.alt ?? limita(cab.topo - y + 60, 220, 330);
  const larg = f.larg ?? Math.round(alt * 0.8);
  return { y, alt, larg };
};

const posNotificacao = (cam: Cam, n: NotificacaoDef) => {
  const cab = naCabeca(cam, n.em);
  const h = 118 + (n.botao ? 84 : 0);
  const cima = Math.max(SEGURA.topo + 10, cab.topo - h - 40);
  const peito = limita(Math.max(cab.queixo + 30, Y_NOTIF_PEITO), SEGURA.topo, SEGURA.base - h);
  const onde = n.onde ?? (cab.topo - h - 40 >= SEGURA.topo ? "cima" : "peito");
  return { y: n.y ?? (onde === "cima" ? cima : peito) };
};

/** onde cada palavra gigante fica (centro x, topo, tamanho) e onde está a cabeça naquele momento: para conferir sem abrir o Studio */
export const posicoesDe = (p: EdicaoProps) => {
  const fortes = [...(p.atras || []), ...(p.frente || [])].filter((g) => g.forte).map((g): [number, number] => [g.em, 9]);
  const cam = camera(p.planos.length ? p.planos : [{ em: 0, z: 1 }], [...fortes, ...(p.batidas || [])]);
  const linha = (onde: string, g: Palavra, q: GiganteDef) => {
    const cab = naCabeca(cam, g.em + 0.05);
    return { onde, palavra: g.palavra, em: g.em, tam: Math.round(q.tam), cx: Math.round(q.cx), y: Math.round(q.y), larg: Math.round(larguraPalavra(g.palavra) * q.tam), cabecaTopo: Math.round(cab.topo), queixo: Math.round(cab.queixo), cabecaX: Math.round(cab.cx) };
  };
  return [...(p.atras || []).map((g) => linha("atras", g, posAtras(cam, g))), ...(p.frente || []).map((g) => linha("frente", g, posFrente(cam, g)))].sort((a, b) => a.em - b.em);
};

// ---------- efeitos automáticos (TODOS os efeitos da Editing SFX preparados em public/sons; ./editor sons lista) ----------
// Cada acontecimento tem um papel; a <Edicao> sorteia entre TODOS os efeitos daquele papel, sem repetir até usar todos,
// numa ordem que muda de vídeo para vídeo. Quanto tempo cada um toca: MAX (corta a cauda com fade, sem eco "atrasado").
// O corte nunca cai antes do pico: efeito que demora para "chegar" (fast-whoosh, writing-2…) toca até CAUDA s depois dele.
export type Ev = { nome: string; em: number; db?: number; max?: number; papel?: string };
const CAUDA = 0.35;
const MAX: Record<string, number> = { chicote: 0.75, entra: 0.6, impacto: 1.5, brilho: 1.0, marca: 0.7, risco: 0.7, foto: 0.6, notificacao: 1.3, botao: 0.5, abre: 0.6, dinheiro: 1.4, tempo: 1.3, acerto: 1.1, ideia: 1.4 };
// palavra gigante que fala de dinheiro, tempo, "pronto" ou ideia ganha o som do assunto (no lugar do pop)
const ASSUNTO: [string, RegExp][] = [
  ["dinheiro", /(r\$|\breais\b|\breal\b|dinheiro|\bpix\b|grana|\bpre[cç]o|\bcaro\b|barato|\bpag(a|o|ou|ar)\b|lucro|fatur)/],
  ["tempo", /(\bhoras?\b|\bminutos?\b|\bsegundos?\b|\bnoite\b|madrugada|\btempo\b|rel[oó]gio|\bdias?\b|\bsemanas?\b|\bm[eê]s(es)?\b|\banos?\b)/],
  ["acerto", /(\bpronto\b|\bfeito\b|consegui|\bcerto\b|aprovad|funcion)/],
  ["ideia", /\bideia/],
];
const semente = (p: EdicaoProps) => {
  const txt = [...(p.atras || []).map((g) => g.palavra), ...p.planos.map((pl) => pl.em.toFixed(2))].join("|");
  let h = 2166136261;
  for (let i = 0; i < txt.length; i++) h = Math.imul(h ^ txt.charCodeAt(i), 16777619);
  return h >>> 0;
};
/** os efeitos que entram sozinhos nesta edição, em ordem (./editor sons onde <projeto> mostra a lista) */
export const sonsDe = (p: EdicaoProps): Ev[] => {
  const ev: Ev[] = [];
  let s = semente(p) || 7;
  const rnd = () => ((s = Math.imul(s ^ (s >>> 15), 2246822507) ^ Math.imul(s ^ (s >>> 13), 3266489909)) >>> 0) / 4294967296;
  const filas: Record<string, string[]> = {};
  const ultimo: Record<string, string> = {};
  // próximo efeito do papel: embaralha todos, usa um por um, embaralha de novo quando acabar (sem repetir o último)
  const de = (papel: string): string => {
    const todos = doPapel(papel);
    if (!todos.length) return "";
    let f = filas[papel];
    if (!f || !f.length) {
      f = [...todos];
      for (let i = f.length - 1; i > 0; i--) {
        const j = Math.floor(rnd() * (i + 1));
        [f[i], f[j]] = [f[j], f[i]];
      }
      if (f.length > 1 && f[0] === ultimo[papel]) f.push(f.shift() as string);
      filas[papel] = f;
    }
    const n = f.shift() as string;
    ultimo[papel] = n;
    return n;
  };
  const add = (nome: string | false | undefined, em: number, papel?: string, db = 0) => {
    if (nome && temSom(nome) && em >= 0) ev.push({ nome, em, db, papel, max: papel ? Math.max(MAX[papel], picoDe(nome) + CAUDA) : undefined });
  };
  const papel = (pp: string, em: number, db = 0) => add(de(pp), em, pp, db);
  papel("abre", 0.02, -3);
  p.planos.forEach((pl, i) => {
    if (i === 0 || pl.chicote === "nao" || pl.som === false) return;
    if (pl.som) add(pl.som, pl.em - 0.03);
    else papel("chicote", pl.em - 0.03, i % 2 ? -2 : 0);
  });
  for (const g of [...(p.atras || []), ...(p.frente || [])]) {
    if (g.som === false) continue;
    if (g.som) add(g.som, g.em);
    else if (g.forte) papel("impacto", g.em);
    else {
      const txt = g.palavra.toLowerCase();
      const assunto = ASSUNTO.find(([pp, rx]) => rx.test(txt) && doPapel(pp).length)?.[0];
      papel(assunto || "entra", g.em);
    }
    for (const r of g.raios || []) papel("brilho", r + 0.02);
  }
  for (const l of p.listas || []) {
    if (l.som === false) continue;
    for (const it of l.itens) {
      if (it.m === undefined) continue;
      if (it.tipo === "x") papel("risco", it.m - 0.04);
      else papel("marca", it.m);
    }
  }
  for (const f of p.fotos || []) {
    if (f.som === false) continue;
    f.srcs.forEach((_, i) => papel("foto", f.em + 0.06 + i * 0.11, -1));
  }
  const n = p.notificacao;
  if (n && n.som !== false) {
    papel("notificacao", n.em + 0.06);
    if (n.botao) papel("botao", n.botao.em);
  }
  return ev.sort((a, b) => a.em - b.em);
};

// ---------- guia da área de segurança ----------
const Guia: React.FC = () => {
  const risca = "repeating-linear-gradient(135deg, rgba(255,60,60,0.34) 0 3px, rgba(255,60,60,0) 3px 16px)";
  const etiqueta: React.CSSProperties = { position: "absolute", left: 44, padding: "6px 18px", borderRadius: 99, background: "rgba(0,0,0,0.55)", color: "#fff", fontFamily: INTER, fontWeight: 600, fontSize: 22, letterSpacing: "0.06em" };
  return (
    <AbsoluteFill style={{ pointerEvents: "none" }}>
      <div style={{ position: "absolute", left: 0, right: 0, top: 0, height: ZONA.topo, background: risca }} />
      <div style={{ position: "absolute", left: 0, right: 0, bottom: 0, height: ZONA.base, background: risca }} />
      <div style={{ position: "absolute", left: SEGURA.botoesX, right: 0, top: SEGURA.botoesY, height: SEGURA.base - SEGURA.botoesY, background: risca }} />
      <div style={{ position: "absolute", left: ZONA.lado, right: ZONA.lado, top: ZONA.topo, height: SEGURA.base - ZONA.topo, border: "3px dashed rgba(255,255,255,0.85)" }} />
      <div style={{ ...etiqueta, top: ZONA.topo - 52 }}>↑ ZONA MORTA · {ZONA.topo} PX</div>
      <div style={{ ...etiqueta, top: SEGURA.base + 14 }}>↓ ZONA MORTA · {ZONA.base} PX</div>
    </AbsoluteFill>
  );
};

// ---------- a edição ----------
export const Edicao: React.FC<EdicaoProps & { cor?: string }> = (p) => {
  definirFPS(useVideoConfig().fps); // antes de qualquer conta de tempo
  carregarFontes();
  const t = useCurrentFrame() / FPS;
  const fortes = [...(p.atras || []), ...(p.frente || [])].filter((g) => g.forte).map((g): [number, number] => [g.em, 9]);
  const cam = camera(p.planos.length ? p.planos : [{ em: 0, z: 1 }], [...fortes, ...(p.batidas || [])]);
  const c = cam.em(t);
  const atras = (p.atras || []).map((g) => posAtras(cam, g));
  const frente = (p.frente || []).map((g) => posFrente(cam, g));
  // a pessoa recortada por cima só quando tem algo atrás dela (é a 2ª camada de vídeo: o que pesa no Studio)
  const algoAtras = atras.some((g) => t >= (g.cima?.[0]?.[1] ?? g.em) - 0.05 && t < g.ate + 0.18) || (p.fotos || []).some((f) => t >= f.em - 0.02 && t < f.ate + 0.5);
  const sons = p.sonsAutomaticos === false ? [] : sonsDe(p);
  // o que ocupa o espaço acima da cabeça, e quando
  const sobrepoe = (l: [number, number][]): Ocupado => (de, ate) => l.some(([a, b]) => a < ate - 0.02 && b > de + 0.02);
  const base: [number, number][] = [
    ...atras.map((g): [number, number] => [g.cima?.[0]?.[1] ?? g.em, g.ate]),
    ...(p.fotos || []).map((f): [number, number] => [f.em, f.ate]),
    ...(p.notificacao && posNotificacao(cam, p.notificacao).y < naCabeca(cam, p.notificacao.em).topo ? [[p.notificacao.em, p.notificacao.ate ?? 1e9] as [number, number]] : []),
  ];
  const listas = (p.listas || []).map((l) => ({ l, q: posLista(cam, l, sobrepoe(base)) }));
  const emCima: [number, number][] = [
    ...base,
    ...listas.filter(({ l, q }) => q.y < naCabeca(cam, l.itens[0]?.a ?? 0).topo).map(({ l }): [number, number] => [l.itens[0]?.a ?? 0, l.ate]),
  ];
  const ocupado = sobrepoe(emCima);
  const voz = PJ.audio;
  if (SO_SOM)
    return (
      <AbsoluteFill style={{ background: "#000" }}>
        {voz && !p.semVoz ? <Audio src={staticFile(voz)} /> : null}
        {sons.map((x, i) => (
          <Som key={i} nome={x.nome} em={x.em} db={x.db} max={x.max} />
        ))}
        {p.som}
      </AbsoluteFill>
    );
  return (
    <PaletaProvider value={p.cor ? paletaDe(p.cor) : PALETA}>
      <AbsoluteFill style={{ background: "#000", overflow: "hidden" }}>
        <Borra x={c.bx} y={c.by} style={c.grupo}>
          <OffthreadVideo src={VIDEO} muted style={{ ...estiloVideo, ...c.video }} />
          {(p.fotos || []).map((f, i) => {
            const q = posFotos(cam, f);
            return <Fotos key={i} t={t} srcs={f.srcs.map((s) => (/^(https?:|data:)/.test(s) ? s : staticFile(s)))} em={f.em} ate={f.ate} y={q.y} alt={q.alt} larg={q.larg} leque={f.leque} />;
          })}
          {atras.map((g, i) => (
            <Gigante key={i} t={t} g={g} />
          ))}
          {algoAtras && <Pessoa t={t} video={c.video} />}
          {frente.map((g, i) => (
            <Gigante key={i} t={t} g={g} />
          ))}
          {(p.soltas || []).map((s, i) => {
            const q = posSolta(cam, s, ocupado);
            return (
              <div key={i} style={{ position: "absolute", left: ZONA.lado, right: ZONA.lado, top: q.y }}>
                <Miudas t={t} lista={s.lista} ate={s.ate} tam={q.tam} alinha="center" />
              </div>
            );
          })}
          {listas.map(({ l, q }, i) => (
            <Lista key={i} t={t} itens={l.itens} ate={l.ate} {...q} />
          ))}
          {p.notificacao && (
            <Notificacao
              t={t}
              em={p.notificacao.em}
              ate={p.notificacao.ate ?? 1e9}
              titulo={p.notificacao.titulo}
              sub={p.notificacao.sub ?? `${PJ.nome || ""}${PJ.nome ? " · " : ""}agora`}
              avatar={p.notificacao.avatar ? staticFile(p.notificacao.avatar) : undefined}
              inicial={PJ.nome}
              botao={p.notificacao.botao}
              y={posNotificacao(cam, p.notificacao).y}
            />
          )}
        </Borra>
        {p.guia && <Guia />}
        {voz && !p.semVoz ? <Audio src={staticFile(voz)} /> : null}
        {sons.map((s, i) => (
          <Som key={i} nome={s.nome} em={s.em} db={s.db} max={s.max} />
        ))}
        {p.som}
      </AbsoluteFill>
    </PaletaProvider>
  );
};
