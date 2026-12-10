import React from "react";
import { Img } from "remotion";
import type { Pal } from "./camera";
import { c01, CURVA, INTER, mola, r2, tw, usePaleta } from "./tema";

// ======================================================================
// AS PEÇAS do Dynamic Word (não precisa mexer aqui; o Video.tsx só passa os dados para a <Edicao>).
// Tudo por tempo t (s). Posições em px do quadro 1080×1920 (a <Edicao> calcula sozinha quando não vêm no Video.tsx).
//  · Miudas      palavras pequenas brancas entrando UMA POR UMA, na hora em que são faladas (desliza + desfoque)
//  · Gigante     palavra-chave enorme, minúscula, na cor da paleta, com brilho; entra num RASTRO horizontal
//                (borrão esticado + linhas de luz), pisca 1–2 vezes como neon, clarão de raios opcional;
//                tipo "contorno" = vazada (a segunda palavra, no peito), "branca" = sem cor
//  · Fotos       até 3 cartões arredondados em fila acima da cabeça, atrás da pessoa, base dissolvendo
//  · Lista       checklist de vidro branco: item entra cinza, a bolinha estala e marca ✓ ou ✕ (com risco no texto)
//  · Notificacao cartão tipo mensagem com foto redonda + pílula de ação que estala na frente
//  · Borra       borrão direcional (o do chicote)
// ======================================================================
const SOMBRA_MIUDA = "0 2px 12px rgba(0,0,0,0.55), 0 1px 3px rgba(0,0,0,0.45)";

// borrão DIRECIONAL (o CSS só faz borrão redondo): filtro SVG com desvio só em x ou só em y
export const Borra: React.FC<{ x: number; y?: number; solto?: boolean; style?: React.CSSProperties; children: React.ReactNode }> = ({ x, y = 0, solto, style, children }) => {
  const id = "dw" + React.useId().replace(/[^a-zA-Z0-9]/g, "");
  const on = x > 0.4 || y > 0.4;
  // solto = peça no fluxo (a palavra): a região do filtro precisa ser bem maior que a caixa, o rastro estica 90% para os lados
  const caixa: React.CSSProperties = solto ? { position: "relative" } : { position: "absolute", left: 0, top: 0, width: "100%", height: "100%" };
  return (
    <div style={{ ...caixa, ...style }}>
      {on && (
        <svg width="0" height="0" style={{ position: "absolute" }}>
          <defs>
            <filter id={id} x={solto ? "-120%" : "-30%"} y="-40%" width={solto ? "340%" : "160%"} height="180%" colorInterpolationFilters="sRGB">
              <feGaussianBlur stdDeviation={`${r2(x)} ${r2(y)}`} />
            </filter>
          </defs>
        </svg>
      )}
      <div style={{ ...caixa, filter: on ? `url(#${id})` : undefined }}>{children}</div>
    </div>
  );
};

// ---------------- palavras pequenas, uma por uma ----------------
export const Miudas: React.FC<{ t: number; lista: Pal[]; ate: number; tam?: number; alinha?: "flex-start" | "flex-end" | "center"; style?: React.CSSProperties }> = ({ t, lista, ate, tam = 44, alinha = "flex-start", style }) => {
  if (!lista.length || t < lista[0][1] - 0.02 || t > ate + 0.14) return null;
  const sai = tw(t, ate, ate + 0.12);
  return (
    <div style={{ display: "flex", gap: r2(tam * 0.27), justifyContent: alinha, whiteSpace: "nowrap", fontFamily: INTER, fontWeight: 400, fontSize: tam, lineHeight: 1.15, letterSpacing: "-0.01em", color: "#fff", textShadow: SOMBRA_MIUDA, opacity: r2(1 - sai), ...style }}>
      {lista.map(([w, at], i) => {
        const p = tw(t, at, at + 0.14);
        return (
          <span key={i} style={{ display: "inline-block", opacity: r2(p), transform: `translateX(${r2(18 * (1 - p))}px)`, filter: p > 0.02 && p < 0.98 ? `blur(${r2(5 * (1 - p))}px)` : undefined }}>
            {w}
          </span>
        );
      })}
    </div>
  );
};

// ---------------- a palavra gigante ----------------
export type GiganteDef = {
  palavra: string;
  em: number; // entra (rastro) — o começo da palavra na fala
  ate: number; // sai
  cx: number; // centro em x
  y: number; // topo da caixa da palavra
  tam: number;
  tipo?: "cheia" | "contorno" | "branca";
  cima?: Pal[]; // palavrinhas coladas no canto de cima-esquerda (a frase que leva até ela)
  cimaAte?: number;
  baixo?: Pal[]; // palavrinhas embaixo (o resto da frase)
  baixoAlinha?: "esq" | "dir" | "centro";
  miuda?: number; // tamanho das palavrinhas
  raios?: number[]; // clarões de raios (ênfase)
  pisca?: boolean;
  saida?: "some" | "letras" | "contorno";
  dir?: 1 | -1; // de onde vem o rastro (1 = da esquerda)
  atras?: boolean; // só documenta: a camada vai atrás da pessoa
};
export const Gigante: React.FC<{ t: number; g: GiganteDef }> = ({ t, g }) => {
  const P = usePaleta();
  const { tam, tipo = "cheia", dir = 1, pisca = true, saida = "some", miuda = Math.round(tam * 0.24) } = g;
  const d = t - g.em;
  const temCima = g.cima && g.cima.length && t >= g.cima[0][1] - 0.02;
  if ((d < -0.001 && !temCima) || t > g.ate + 0.16) return null;
  // entrada em rastro: 0,2 s de borrão esticado vindo de lado, com linhas de luz
  const k = CURVA.entraFreia(c01(d / 0.2));
  const entrou = d >= 0;
  const op0 = entrou ? c01(d / 0.035) : 0;
  const quente = entrou ? 1 - c01((d - 0.04) / 0.75) : 0; // brilho forte que vai baixando
  let m = 1;
  if (pisca && d > 0.34 && d < 0.39) m = 0.36; // neon falhando
  else if (pisca && d > 0.5 && d < 0.535) m = 0.58;
  // saída
  let sai = 0;
  let contornoSaida = 0;
  if (saida === "some") sai = tw(t, g.ate, g.ate + 0.12);
  if (saida === "contorno") {
    contornoSaida = tw(t, g.ate - 0.42, g.ate - 0.2);
    sai = tw(t, g.ate - 0.08, g.ate + 0.1);
  }
  const letras = [...g.palavra];
  // saída "letras": somem da DIREITA para a esquerda, uma a cada 0,05 s (como o "selling" da referência)
  const opLetra = (i: number) => (saida === "letras" ? 1 - tw(t, g.ate - 0.05 * (i + 1), g.ate - 0.05 * i) : 1);
  const raio = (g.raios || []).reduce((acc, r) => {
    const e = t - r;
    return e >= 0 && e < 0.5 ? Math.max(acc, Math.sin((Math.PI * e) / 0.5)) : acc;
  }, 0);
  const op = op0 * m * (1 - sai);
  const fonte: React.CSSProperties = { fontFamily: INTER, fontWeight: 700, fontSize: tam, lineHeight: 1, letterSpacing: "-0.045em", whiteSpace: "nowrap" };
  const stroke = Math.max(3, tam * 0.024);
  const cheia = tipo === "cheia" && contornoSaida < 1;
  // o degradê (background-clip: text) vai em CADA letra: no pai, o Chrome ignora a opacidade das letras e a saída
  // "letras" não acontecia. O degradê é vertical, então por letra fica idêntico.
  const texto = (estilo: React.CSSProperties) => {
    const { background, WebkitBackgroundClip, backgroundClip, ...resto } = estilo;
    const porLetra: React.CSSProperties = background ? { background, WebkitBackgroundClip, backgroundClip, color: "transparent" } : {};
    return (
      <div style={{ ...fonte, ...resto }}>
        {letras.map((c, i) => (
          <span key={i} style={{ ...porLetra, opacity: r2(opLetra(i)) }}>
            {c}
          </span>
        ))}
      </div>
    );
  };
  // texto vazado: SVG <text> com traço. A caixa da palavra vem de um texto invisível
  // com a mesma fonte, e o SVG por cima desenha só a borda; 0,8633 = linha de base do Inter com line-height 1.
  const vazado = (w: number, cor: string) => (
    <div style={{ position: "relative" }}>
      <div style={{ ...fonte, color: "transparent" }}>{g.palavra}</div>
      <svg width="100%" height="100%" style={{ position: "absolute", left: 0, top: 0, overflow: "visible" }}>
        <text x={0} y={r2(tam * 0.8633)} fontFamily={INTER} fontWeight={700} fontSize={tam} letterSpacing={r2(-0.045 * tam)} fill="none" stroke={cor} strokeWidth={r2(w)}>
          {letras.map((c, i) => (
            <tspan key={i} strokeOpacity={r2(opLetra(i))}>
              {c}
            </tspan>
          ))}
        </text>
      </svg>
    </div>
  );
  const blurX = entrou ? 46 * (1 - k) : 0;
  return (
    <div style={{ position: "absolute", left: g.cx, top: g.y, transform: "translateX(-50%)" }}>
      <div style={{ position: "relative" }}>
        {/* palavrinhas de cima (a frase que leva até a palavra) */}
        {g.cima && (
          <div style={{ position: "absolute", left: tam * 0.05, bottom: r2(tam * 0.86) }}>
            <Miudas t={t} lista={g.cima} ate={g.cimaAte ?? g.ate} tam={miuda} />
          </div>
        )}
        {entrou && (
          <Borra x={blurX} solto style={{ opacity: r2(op) }}>
            <div style={{ position: "relative", transformOrigin: dir > 0 ? "100% 50%" : "0% 50%", transform: `translateX(${r2(-dir * 240 * (1 - k))}px) scaleX(${r2(1 + 0.9 * (1 - k))})` }}>
              {/* clarão de raios atrás */}
              {raio > 0.01 && (
                <>
                  <div style={{ position: "absolute", left: "-22%", right: "-22%", top: "8%", height: "80%", borderRadius: "50%", background: `radial-gradient(ellipse at center, ${P.brilho} 0%, rgba(0,0,0,0) 68%)`, opacity: r2(raio * 0.75), filter: "blur(12px)" }} />
                  {[0.08, 0.2, 0.31, 0.43, 0.55, 0.66, 0.78, 0.9].map((x, i) => (
                    <div key={i} style={{ position: "absolute", left: `${x * 100}%`, bottom: "45%", width: r2(tam * (0.05 + 0.03 * (i % 3))), height: r2(tam * (0.9 + 0.5 * ((i * 37) % 5) / 5) * (0.55 + 0.45 * raio)), background: `linear-gradient(to top, ${P.brilho}, rgba(0,0,0,0))`, opacity: r2(raio * (0.35 + 0.25 * (i % 2))), filter: "blur(7px)", transform: `rotate(${(i - 3.5) * 4}deg)`, transformOrigin: "50% 100%" }} />
                  ))}
                </>
              )}
              {/* sombra escura suave por baixo: em fundo claro (loja, parede de madeira) o verde-limão sumia; nas referências o fundo é cinza-azulado */}
              <div style={{ position: "absolute", left: 0, top: r2(tam * 0.02), opacity: tipo === "branca" ? 0.35 : 0.62, filter: `blur(${r2(tam * 0.085)}px)` }}>
                {tipo === "contorno" ? vazado(stroke * 3.4, "rgba(22,20,12,0.85)") : texto({ color: "rgba(22,20,12,0.8)" })}
              </div>
              {/* brilho */}
              <div style={{ position: "absolute", left: 0, top: 0, opacity: r2(Math.min(1, 0.32 + 0.68 * quente + 0.5 * raio)), filter: `blur(${r2(10 + 18 * quente + 10 * raio)}px)` }}>
                {tipo === "contorno" ? vazado(stroke * 2.2, P.brilho) : texto({ color: tipo === "branca" ? "rgba(255,255,255,0.55)" : P.brilho })}
              </div>
              {/* a palavra */}
              {tipo === "branca" ? (
                texto({ position: "relative", color: "rgba(255,255,255,0.9)" })
              ) : (
                <div style={{ position: "relative" }}>
                  {cheia && texto({ background: `linear-gradient(180deg, ${P.clara} 0%, ${P.cheia} 42%, ${P.funda} 100%)`, WebkitBackgroundClip: "text", backgroundClip: "text", color: "transparent", opacity: r2(1 - contornoSaida) })}
                  {(tipo === "contorno" || contornoSaida > 0) && (
                    <div style={{ position: cheia ? "absolute" : "relative", left: 0, top: 0, opacity: r2(tipo === "contorno" ? 1 : contornoSaida) }}>{vazado(stroke, P.contorno)}</div>
                  )}
                  {/* entrando quase branca */}
                  {quente > 0.02 && tipo === "cheia" && (
                    <div style={{ position: "absolute", left: 0, top: 0, opacity: r2(0.75 * quente * quente) }}>{texto({ color: P.clara })}</div>
                  )}
                </div>
              )}
              {/* linhas de luz do rastro */}
              {k < 0.98 &&
                [0.24, 0.38, 0.52, 0.64, 0.78].map((yy, i) => (
                  <div key={i} style={{ position: "absolute", left: "-15%", width: "130%", top: `${yy * 100}%`, height: r2(3 + (i % 2) * 3), background: `linear-gradient(90deg, rgba(0,0,0,0), ${P.clara}, rgba(0,0,0,0))`, opacity: r2((1 - k) * 0.9) }} />
                ))}
            </div>
          </Borra>
        )}
        {!entrou && <div style={{ ...fonte, visibility: "hidden" }}>{g.palavra}</div>}
        {/* palavrinhas de baixo */}
        {g.baixo && (
          <div style={{ position: "absolute", top: r2(tam * 1.02), ...(g.baixoAlinha === "dir" ? { right: tam * 0.04 } : g.baixoAlinha === "centro" ? { left: 0, right: 0 } : { left: tam * 0.05 }) }}>
            <Miudas t={t} lista={g.baixo} ate={g.ate} tam={miuda} alinha={g.baixoAlinha === "centro" ? "center" : "flex-start"} />
          </div>
        )}
      </div>
    </div>
  );
};

// ---------------- fileira de fotos ----------------
export const Fotos: React.FC<{ t: number; srcs: string[]; em: number; ate: number; y: number; cx?: number; larg?: number; alt?: number; gap?: number; passo?: number; leque?: boolean }> = ({ t, srcs, em, ate, y, cx = 540, larg = 264, alt = 330, gap = 16, passo = 0.11, leque }) => {
  if (t < em - 0.01 || t > ate + 0.45) return null;
  const total = srcs.length * larg + (srcs.length - 1) * gap;
  return (
    <div style={{ position: "absolute", left: cx - total / 2, top: y, width: total, height: alt, perspective: 1100 }}>
      {srcs.map((s, i) => {
        const a = em + i * passo;
        const p = mola(t, a, 15, 210, 0.7);
        const op = c01((t - a) / 0.12);
        const bl = 10 * (1 - c01((t - a) / 0.2));
        const sx = tw(t, ate - 0.18 + i * 0.07, ate + 0.02 + i * 0.07);
        const meio = (srcs.length - 1) / 2;
        const giro = leque ? (meio - i) * 24 : 0;
        return (
          <div
            key={i}
            style={{
              position: "absolute",
              left: i * (larg + gap),
              top: 0,
              width: larg,
              height: alt,
              borderRadius: 24,
              overflow: "hidden",
              opacity: r2(op * (1 - sx)),
              filter: bl + 8 * sx > 0.2 ? `blur(${r2(bl + 8 * sx)}px)` : undefined,
              transform: `translate(${r2(-50 * sx)}px, ${r2(56 * (1 - p))}px) rotateY(${r2(giro)}deg) scale(${r2(0.9 + 0.1 * p)})`,
              boxShadow: "0 14px 34px rgba(0,0,0,0.28)",
              WebkitMaskImage: "linear-gradient(to bottom, #000 56%, rgba(0,0,0,0) 100%)",
              maskImage: "linear-gradient(to bottom, #000 56%, rgba(0,0,0,0) 100%)",
            }}
          >
            <Img src={s} style={{ width: "100%", height: "100%", objectFit: "cover" }} />
            <div style={{ position: "absolute", inset: 0, borderRadius: 24, boxShadow: "inset 0 0 0 1.5px rgba(255,255,255,0.35)" }} />
          </div>
        );
      })}
    </div>
  );
};

// ---------------- checklist ----------------
export type ItemDW = { txt: string; a: number; m?: number; tipo?: "v" | "x" | "nada" };
export const Lista: React.FC<{ t: number; itens: ItemDW[]; ate: number; y: number; cx?: number; larg?: number; alt?: number; gap?: number; tam?: number }> = ({ t, itens, ate, y, cx = 540, larg = 560, alt = 68, gap = 12, tam = 31 }) => {
  const P = usePaleta();
  if (!itens.length || t < itens[0].a - 0.01 || t > ate + 0.2) return null;
  const sai = tw(t, ate, ate + 0.16);
  return (
    <div style={{ position: "absolute", left: cx - larg / 2, top: y, width: larg, opacity: r2(1 - sai), filter: sai > 0.02 ? `blur(${r2(8 * sai)}px)` : undefined }}>
      {itens.map((it, i) => {
        if (t < it.a - 0.01) return null;
        const p = mola(t, it.a, 14, 230, 0.6);
        const op = c01((t - it.a) / 0.12);
        const mk = it.m != null ? c01((t - it.m) / 0.16) : 0;
        const pop = it.m != null && t >= it.m ? mola(t, it.m, 9, 320, 0.5) : 0;
        const tipo = it.tipo ?? "v";
        const escuro = tipo === "nada" ? tw(t, it.a + 0.1, it.a + 0.3) : tipo === "v" ? mk : 0;
        return (
          <div
            key={i}
            style={{
              position: "absolute",
              left: 0,
              top: i * (alt + gap),
              width: larg,
              height: alt,
              borderRadius: 17,
              background: "rgba(250,250,246,0.9)",
              boxShadow: "0 10px 28px rgba(0,0,0,0.24), inset 0 0 0 1px rgba(255,255,255,0.9)",
              display: "flex",
              alignItems: "center",
              gap: 16,
              padding: "0 22px",
              boxSizing: "border-box",
              opacity: r2(op),
              transform: `translateY(${r2(24 * (1 - p))}px)`,
              filter: op < 0.98 ? `blur(${r2(6 * (1 - op))}px)` : undefined,
            }}
          >
            {tipo !== "nada" && (
              <div style={{ width: 38, height: 38, borderRadius: 19, flexShrink: 0, background: mk > 0 ? P.botao : "rgba(214,218,160,0.45)", transform: `scale(${r2(mk > 0 ? 0.7 + 0.3 * pop : 0.85)})`, display: "flex", alignItems: "center", justifyContent: "center" }}>
                {mk > 0 && (
                  <svg width="24" height="24" viewBox="0 0 24 24">
                    <path d={tipo === "v" ? "M6 12.6l4 4L18 8.4" : "M7.5 7.5l9 9M16.5 7.5l-9 9"} fill="none" stroke={P.tinta} strokeWidth={2.8} strokeLinecap="round" strokeLinejoin="round" pathLength={1} strokeDasharray={1} strokeDashoffset={r2(1 - mk)} />
                  </svg>
                )}
              </div>
            )}
            <div style={{ position: "relative", fontFamily: INTER, fontWeight: 600, fontSize: tam, letterSpacing: "-0.01em", whiteSpace: "nowrap", color: `rgba(24,24,22,${r2(0.42 + 0.5 * escuro)})` }}>
              {it.txt}
              {tipo === "x" && mk > 0 && <div style={{ position: "absolute", left: -2, top: "54%", height: 3, width: `${r2(mk * 104)}%`, background: "rgba(30,30,28,0.75)", borderRadius: 2 }} />}
            </div>
          </div>
        );
      })}
    </div>
  );
};

// ---------------- notificação + pílula de ação ----------------
export const Notificacao: React.FC<{ t: number; em: number; ate: number; titulo: string; sub: string; avatar?: string; inicial?: string; y: number; cx?: number; larg?: number; botao?: { txt: string; em: number } }> = ({ t, em, ate, titulo, sub, avatar, inicial, y, cx = 540, larg = 640, botao }) => {
  const P = usePaleta();
  if (t < em - 0.01 || t > ate + 0.2) return null;
  const p = mola(t, em, 14, 210, 0.7);
  const op = c01((t - em) / 0.14);
  const sai = tw(t, ate, ate + 0.15);
  const b = botao && t >= botao.em ? mola(t, botao.em, 9, 280, 0.55) : 0;
  const bop = botao ? c01((t - botao.em) / 0.06) * (t - botao.em < 0.1 ? 0.55 : 1) : 0;
  return (
    <div style={{ position: "absolute", left: cx - larg / 2, top: y, width: larg, opacity: r2(1 - sai) }}>
      <div
        style={{
          height: 118,
          borderRadius: 30,
          background: "rgba(250,250,247,0.93)",
          boxShadow: "0 16px 40px rgba(0,0,0,0.28), inset 0 0 0 1px rgba(255,255,255,0.9)",
          display: "flex",
          alignItems: "center",
          gap: 20,
          padding: "0 26px",
          boxSizing: "border-box",
          opacity: r2(op),
          transform: `translateY(${r2(44 * (1 - p))}px) scale(${r2(0.94 + 0.06 * p)})`,
          filter: op < 0.98 ? `blur(${r2(8 * (1 - op))}px)` : undefined,
        }}
      >
        {avatar ? (
          <Img src={avatar} style={{ width: 68, height: 68, borderRadius: 34, objectFit: "cover", flexShrink: 0 }} />
        ) : (
          <div style={{ width: 68, height: 68, borderRadius: 34, flexShrink: 0, background: P.botao, color: P.tinta, display: "flex", alignItems: "center", justifyContent: "center", fontFamily: INTER, fontWeight: 700, fontSize: 32 }}>{(inicial || titulo || "•").trim().slice(0, 1).toUpperCase()}</div>
        )}
        <div style={{ display: "flex", flexDirection: "column", gap: 4, minWidth: 0 }}>
          <div style={{ fontFamily: INTER, fontWeight: 600, fontSize: 33, letterSpacing: "-0.015em", color: "#141414", whiteSpace: "nowrap" }}>{titulo}</div>
          <div style={{ fontFamily: INTER, fontWeight: 400, fontSize: 23, color: "rgba(0,0,0,0.45)", whiteSpace: "nowrap" }}>{sub}</div>
        </div>
      </div>
      {botao && b > 0 && (
        <div style={{ display: "flex", justifyContent: "flex-end", marginTop: 18 }}>
          <div style={{ height: 66, borderRadius: 33, padding: "0 30px", background: P.botao, boxShadow: "0 10px 26px rgba(0,0,0,0.25)", display: "flex", alignItems: "center", gap: 12, fontFamily: INTER, fontWeight: 600, fontSize: 31, letterSpacing: "-0.01em", color: P.tinta, opacity: r2(bop), transform: `scale(${r2(0.55 + 0.45 * b)})`, transformOrigin: "100% 50%" }}>
            {botao.txt}
            <svg width="20" height="22" viewBox="0 0 20 22">
              <path d="M3 2.5L17 11 3 19.5z" fill={P.tinta} />
            </svg>
          </div>
        </div>
      )}
    </div>
  );
};
