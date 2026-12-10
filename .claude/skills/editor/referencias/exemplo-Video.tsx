import React from "react";
import { Edicao, m, plano } from "./motor";
import type { FotosDef, ListaDef, NotificacaoDef, Palavra, Plano, Solta } from "./motor";

// ======================================================================
// EXEMPLO COMPLETO do Editor v3 (Dynamic Word): a edição de referência (só o código: o vídeo dela não vem no Editor).
// Corte: 0–5,30 s + 9,683 s até o fim (a frase "Foram 15 anos…" foi dita duas vezes; ficou a segunda).
// Este arquivo só diz O QUE aparece e QUANDO. Posição e tamanho de cada peça saem sozinhos da cabeça medida
// (src/cabeca.json, do ./editor recortar) e do zoom de cada plano. Os efeitos sonoros também saem sozinhos.
// Os tempos das palavras-chave foram conferidos na voz (o começo da palavra de verdade), não só na transcrição.
// ======================================================================
const C1 = 318 / 60; // o corte (5,30 s)
const T = {
  vida: 3.59, foi: 3.95, passada: 4.53, foram: 5.31, quinze: 5.57, cortando: 6.11, legendando: 6.71, efeito: 7.71, transicoes: 8.31,
  virando: 9.18, noite: 9.41, editar: 11.93, euApenas: 12.43, gravo: 12.85, jogo: 13.35, claude: 13.77, coloco: 14.19,
  eEle: 15.35, chato: 16.47, agora: 18.05, foiEle: 18.33, editou: 19.05, montei: 19.51, passoA: 19.99, quais: 21.59,
  prompts: 21.73, se: 22.53, comenta: 23.47, passo: 24.06, fim: 1517 / 60,
};

// câmera: um plano por frase, chicote em toda troca (o corte do vídeo cai numa troca de plano e some)
const PLANOS: Plano[] = [
  plano(0, 1, "nao", { push: 0.03 }), // meu primeiro vídeo eu editei em 2011
  plano(1.91, 1.06), // e o último vídeo… na minha vida
  plano(T.foi, 1.36, "v"), // fechado: foi semana passada
  plano(C1, 1.1, "-h"), // foram 15 anos (no corte)
  plano(T.cortando, 1.0), // a lista do que eu fazia
  plano(T.virando, 1.1, "-h"), // virando a noite
  plano(11.07, 1.06, "v"), // e hoje eu não preciso mais editar
  plano(T.euApenas, 1.0), // eu apenas gravo, jogo no Claude
  plano(T.coloco, 1.06, "-h"), // coloco algumas inspirações (fotos)
  plano(T.eEle, 1.36, "v"), // fechado: e ele faz todo o trabalho chato
  plano(16.93, 1.0), // e esse vídeo que você tá vendo agora
  plano(T.foiEle, 1.1, "-h"), // foi ele que editou
  plano(T.montei, 1.0, "v"), // eu montei um passo a passo
  plano(T.quais, 1.08), // quais prompts eu usei
  plano(T.se, 1.0, "-h"), // se você quiser receber, comenta
];

// a palavra GIGANTE atrás da cabeça, com o começo da frase em palavrinhas em cima dela
const ATRAS: Palavra[] = [
  { palavra: "2011.", em: 1.25, ate: 1.91, cima: m(["eu", 0.59], ["editei", 0.83], ["em", 1.15]), forte: true, raios: [1.47] },
  { palavra: "vida", em: T.vida, ate: T.foi, cima: m(["na", 3.37], ["minha", 3.45]) },
  { palavra: "passada.", em: T.passada, ate: C1, cima: m(["foi", T.foi], ["semana", 4.17]) },
  { palavra: "15 anos", em: T.quinze, ate: T.cortando, cima: m(["Foram", T.foram]) },
  { palavra: "noite", em: T.noite, ate: 11.07, cima: m(["virando", T.virando], ["a", 9.29]) },
  { palavra: "editar.", em: T.editar, ate: T.euApenas, forte: true, cima: m(["E", 11.07], ["hoje", 11.11], ["eu", 11.25], ["não", 11.33], ["preciso", 11.39], ["mais", 11.67]) },
  { palavra: "chato.", em: T.chato, ate: 16.93, cima: m(["e", T.eEle], ["ele", 15.51], ["faz", 15.65], ["todo", 15.83], ["o", 16.13], ["trabalho", 16.23]) },
  { palavra: "agora,", em: T.agora, ate: T.foiEle, cima: m(["E", 16.93], ["esse", 16.99], ["vídeo", 17.17], ["que", 17.43], ["você", 17.57], ["tá", 17.75], ["vendo", 17.87]) },
  { palavra: "editou.", em: T.editou, ate: T.montei, forte: true, cima: m(["foi", T.foiEle], ["ele", 18.69], ["que", 18.93]), raios: [T.editou + 0.24] },
  { palavra: "passo a passo", em: T.passoA, ate: T.quais, cima: m(["Eu", T.montei], ["montei", 19.61], ["um", 19.93]) },
];

// NA FRENTE, no peito, em CONTORNO: a palavra da frase que continua o pensamento ("Eu montei um passo a passo… / quais PROMPTS eu usei").
// Aqui a pessoa grava bem perto (pouco peito): cabe uma só, e a <Edicao> diminui a palavra para caber abaixo do queixo.
const FRENTE: Palavra[] = [{ palavra: "prompts", em: T.prompts, ate: T.se, tipo: "contorno", cima: m(["quais", T.quais]), baixo: m(["eu", 21.99], ["usei.", 22.19]), baixoAlinha: "dir" }];

// palavrinhas soltas: vão para cima da cabeça, ou para o peito quando lá em cima já tem outra peça
const SOLTAS: Solta[] = [
  { lista: m(["Meu", 0.0], ["primeiro", 0.03], ["vídeo", 0.23]), ate: 0.57 },
  { lista: m(["E", 1.91], ["o", 2.07], ["último", 2.09], ["vídeo", 2.35], ["que", 2.71], ["eu", 2.95], ["editei", 3.09]), ate: 3.35 },
  { lista: m(["pra", 9.75], ["terminar", 9.93], ["um", 10.31], ["vídeo.", 10.61]), ate: 11.07 },
  { lista: m(["coloco", T.coloco], ["algumas", 14.47], ["inspirações", 14.65]), ate: T.eEle },
  { lista: m(["de", 20.69], ["tudo", 20.87], ["que", 21.01], ["eu", 21.15], ["fiz,", 21.21]), ate: T.quais },
  { lista: m(["Se", T.se], ["você", 22.67], ["quiser", 22.79], ["receber,", 23.03]), ate: T.comenta },
  { lista: m(["comenta", T.comenta], ["passo", T.passo], ["a", 24.25], ["passo", 24.41]), ate: 24.67 },
  { lista: m(["que", 24.67], ["eu", 24.75], ["te", 24.81], ["mando.", 24.87]), ate: T.fim },
];

// checklists: cada item entra em `a` e marca em `m`
const LISTAS: ListaDef[] = [
  // o que eu fiz por 15 anos: cada item marca na palavra
  { itens: [{ txt: "cortando", a: T.cortando, m: T.cortando + 0.18 }, { txt: "legendando", a: T.legendando, m: T.legendando + 0.18 }, { txt: "efeitos e transições", a: T.efeito, m: T.transicoes }], ate: T.virando },
  // "não preciso mais editar": o item leva ✕ e risco (desce para o peito sozinho: em cima está o "editar.")
  { itens: [{ txt: "editar", a: T.editar + 0.06, m: T.editar + 0.24, tipo: "x" }], ate: T.euApenas },
  // "eu apenas gravo, jogo no Claude"
  { itens: [{ txt: "gravo", a: T.gravo, m: T.gravo + 0.18 }, { txt: "jogo no Claude", a: T.jogo, m: T.claude }], ate: T.coloco },
];

// "coloco algumas inspirações": 3 quadros dos meus vídeos (Escolhô, Cancelô, Cobrô) em public/fotos
const FOTOS: FotosDef[] = [{ srcs: ["fotos/1.jpg", "fotos/2.jpg", "fotos/3.jpg"], em: T.coloco + 0.06, ate: T.eEle - 0.2 }];

// fim: a mensagem + a pílula de ação
const NOTIFICACAO: NotificacaoDef = {
  em: T.se + 0.06,
  titulo: "comenta “passo a passo”",
  sub: "@eduardosantos.ia · agora",
  avatar: "fotos/perfil.jpg",
  botao: { txt: "te mando no direct", em: T.passo },
};

export const Video: React.FC<{ guia?: boolean }> = ({ guia }) => (
  <Edicao planos={PLANOS} atras={ATRAS} frente={FRENTE} soltas={SOLTAS} listas={LISTAS} fotos={FOTOS} notificacao={NOTIFICACAO} guia={guia} />
);
