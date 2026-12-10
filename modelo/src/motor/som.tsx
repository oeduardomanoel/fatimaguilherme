import React from "react";
import { Audio, interpolate, Sequence, staticFile, useVideoConfig } from "remotion";
import SONS from "./sons.json";
import { clamp } from "./tema";

// ======================================================================
// SOM — tudo em SEGUNDOS da edição. SEM MÚSICA: só a voz e os efeitos da pasta Editing SFX.
//  <Som nome="cash-register-sound" em={3.59} /> efeito; o PICO do som cai exatamente em `em` (ajuste fino: db={-3})
//  <Digitacao de={2.9} ate={3.5} />         teclas sendo digitadas nesse trecho (usa o efeito `tecla`, ou nome="…")
// Todo efeito vem da Editing SFX: os 198 já vêm preparados em public/sons (./editor sons lista mostra o nome de cada um,
// por papel e por assunto). A <Edicao> sorteia sozinha entre todos do papel de cada acontecimento; nos momentos especiais
// (riso, suspense, erro, festa…) use o nome direto: <Som nome="cash-register-sound" em={12.4} />.
// Um pedaço de um arquivo longo: ./editor sons usar <projeto> "<arquivo>" <nome> --de 3.2 --ate 4.0
// Os efeitos preparados já vêm com o volume certo (normalizados por tipo). db sobe/baixa (−6 = metade).
// ======================================================================
type InfoSom = { pico: number; dur: number; g: number; tipo: string; origem?: string; max?: number; db?: number; arq?: string; papeis?: string[]; tag?: string };
const INFO = SONS as Record<string, InfoSom>;
const ganho = (db: number) => Math.pow(10, db / 20);
export const temSom = (nome: string) => Boolean(INFO[nome]);
/** em que segundo do arquivo fica o PICO do efeito (é ele que cai no `em`) */
export const picoDe = (nome: string) => INFO[nome]?.pico ?? 0;
/** todos os efeitos preparados que servem para um papel (chicote, entra, impacto, brilho, marca, risco, foto, notificacao, botao, abre, tecla, dinheiro, tempo, acerto, ideia) */
export const doPapel = (papel: string) => Object.keys(INFO).filter((k) => INFO[k].papeis?.includes(papel)).sort();

// max = corta o som depois de X s (com fade curto), ex.: um boom só como "batida": <Som nome="boom-big" em={4.6} max={0.45} />
export const Som: React.FC<{ nome: string; em: number; db?: number; velocidade?: number; inicio?: boolean; max?: number }> = ({ nome, em, db = 0, velocidade = 1, inicio, max }) => {
  const { fps } = useVideoConfig();
  const info = INFO[nome];
  const arquivo = info?.arq ?? (nome.includes(".") ? (nome.includes("/") ? nome : `sons/${nome}`) : `sons/${nome}.wav`);
  const pico = inicio ? 0 : (info?.pico ?? 0) / velocidade; // alinha pelo PICO do som (padrão) ou pelo começo do arquivo
  const from = Math.round((em - pico) * fps);
  const corte = from < 0 ? -from : 0; // som que começaria antes do 0: corta o começo
  const vol = Math.min(1, ganho((info?.g ?? -12) + (info?.db ?? 0) + db));
  const lim = max ?? info?.max;
  const durQ = lim ? Math.max(1, Math.round(lim * fps)) : undefined;
  const fadeQ = Math.round(0.08 * fps);
  return (
    <Sequence from={Math.max(0, from)} durationInFrames={durQ} layout="none" name={`som ${nome} @${em.toFixed(2)}`}>
      <Audio
        src={staticFile(arquivo)}
        volume={durQ ? (f) => vol * interpolate(f, [durQ - fadeQ, durQ], [1, 0], clamp) : vol}
        playbackRate={velocidade}
        trimBefore={corte ? Math.round(corte * velocidade) : undefined}
      />
    </Sequence>
  );
};

// teclas sendo digitadas (uma tecla a cada `passo` s, com leve variação)
export const Digitacao: React.FC<{ de: number; ate: number; passo?: number; db?: number; nome?: string }> = ({ de, ate, passo = 0.055, db = 0, nome = doPapel("tecla")[0] ?? "keyboard-press" }) => {
  const teclas: number[] = [];
  let s = 7;
  const rnd = () => ((s = (s * 9301 + 49297) % 233280) / 233280);
  for (let x = de; x < ate; x += passo) teclas.push(x + (rnd() - 0.5) * 0.02);
  return (
    <>
      {teclas.map((x, i) => (
        <Som key={i} nome={nome} em={x} db={db - rnd() * 4} max={0.25} />
      ))}
    </>
  );
};
