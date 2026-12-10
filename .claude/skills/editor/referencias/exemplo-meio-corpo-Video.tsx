import React from "react";
import { Edicao, m, plano } from "./motor";
import type { FotosDef, ListaDef, NotificacaoDef, Palavra, Plano, Solta } from "./motor";

// ======================================================================
// EXEMPLO 2 do Editor v3: pessoa de MEIO CORPO (loja, produto, serviço), com vídeos de apoio e SEM "comenta".
// É uma loja inventada ("Casa Lume") e os tempos são de exemplo: copie a ESTRUTURA, não os números.
// Aqui aparece o KIT COMPLETO do estilo (referencias/roteiro.md, "O kit completo"):
//  · a DUPLA: 1ª frase = palavra gigante ATRÁS da cabeça · frase que continua = palavra em CONTORNO no peito
//  · vídeo de apoio com as palavrinhas por cima · fila de 3 FOTOS (quadros dos vídeos de apoio) acima da cabeça
//  · LISTA de recap (✓) e de preço (de ✕ → por ✓) · palavras fortes com raios · NOTIFICACAO + pílula fechando o vídeo
// A fala: "Sabe aquele canto da nossa loja / que todo mundo entra e fica encantado? / Aquela poltrona que você namora, /
// aquele espelho / que chama a sua atenção, / ou os vasos, as luminárias, os quadros / pra dar aquele toque especial. /
// Tá na hora de levar um pouquinho da Lume pra sua casa. / Tudo que tá exposto / com 40% off. / Poltrona de 1.380 por 828. /
// É só essa semana, / e é tudo com 40% off."
// ======================================================================
const T = {
  que: 2.3, take2: 5.2, apoio: 5.9, take3: 8.1, queChama: 8.9, ou: 10.5, pra: 12.4, take4: 14.2, um: 15.1, tudo: 17.4, com: 19.0,
  oferta: 20.6, por: 22.7, eSo: 24.3, eTudo: 26.0, fim: 28.6,
};

const PLANOS: Plano[] = [
  plano(0, 1, "nao", { push: 0.03 }), // Sabe aquele canto da nossa loja
  plano(T.que, 1.12, "h"), // que todo mundo entra e fica encantado?   (mais fechado: a palavra em contorno)
  plano(T.take2, 1.0, "-h"), // Aquela poltrona…
  plano(T.apoio, 1.04, "v", { ox: 540, oy: 900 }), // …que você namora   (vídeo de apoio já dentro do vídeo: zoom no meio do quadro)
  plano(T.take3, 1.0, "h"), // aquele espelho
  plano(T.queChama, 1.1, "-h"), // que chama a sua atenção,
  plano(T.ou, 1.0, "v"), // ou os vasos, as luminárias, os quadros   (fila de fotos)
  plano(T.pra, 1.1, "h"), // pra dar aquele toque especial
  plano(T.take4, 1.0, "-h"), // Tá na hora de levar
  plano(T.um, 1.08, "h"), // um pouquinho da Lume pra sua casa
  plano(T.tudo, 1.0, "v"), // Tudo que tá exposto   (recap em lista)
  plano(T.com, 1.1, "-h"), // com 40% off
  plano(T.oferta, 1.0, "h"), // Poltrona de 1.380
  plano(T.por, 1.08, "-h"), // por 828
  plano(T.eSo, 1.2, "v"), // fechado: é só essa semana
  plano(T.eTudo, 1.06, "h"), // e é tudo com 40% off
];

// ATRÁS da cabeça: a palavra da 1ª frase de cada pensamento
const ATRAS: Palavra[] = [
  { palavra: "loja", em: 1.7, ate: T.que, cima: m(["Sabe", 0.05], ["aquele", 0.5], ["canto", 0.8], ["da", 1.25], ["nossa", 1.4]) },
  { palavra: "poltrona", em: 5.6, ate: T.apoio, cima: m(["Aquela", T.take2]) },
  { palavra: "espelho", em: 8.4, ate: T.queChama, cima: m(["aquele", T.take3]) },
  { palavra: "especial.", em: 13.5, ate: T.take4, cima: m(["pra", T.pra], ["dar", 12.6], ["aquele", 12.8], ["toque", 13.2]) },
  { palavra: "Lume", em: 15.9, ate: 16.5, cima: m(["um", T.um], ["pouquinho", 15.25], ["da", 15.7]) },
  { palavra: "40% off", em: 19.3, ate: T.oferta, cima: m(["com", T.com]), forte: true, raios: [19.55] },
  { palavra: "R$ 828", em: 23.0, ate: T.eSo, forte: true },
  { palavra: "semana.", em: 25.2, ate: T.eTudo, cima: m(["É", T.eSo], ["só", 24.5], ["essa", 24.8]), raios: [25.45] },
  // a última palavra do vídeo fica até o fim e sai virando contorno
  { palavra: "40% off", em: 27.4, ate: T.fim, cima: m(["e", T.eTudo], ["é", 26.2], ["tudo", 26.4], ["com", 27.0]), forte: true, raios: [27.65], saida: "contorno" },
];

// NA FRENTE, no peito, em CONTORNO: a palavra da frase que CONTINUA o pensamento (o começo da frase vai no `cima`)
const FRENTE: Palavra[] = [
  { palavra: "encantado?", em: 4.1, ate: T.take2, tipo: "contorno", cima: m(["que", T.que], ["todo", 2.5], ["mundo", 2.75], ["entra", 3.0], ["e", 3.5], ["fica", 3.8]) },
  { palavra: "atenção,", em: 9.8, ate: T.ou, tipo: "contorno", cima: m(["que", T.queChama], ["chama", 9.1], ["a", 9.5], ["sua", 9.6]) },
  { palavra: "casa.", em: 16.9, ate: T.tudo, tipo: "contorno", cima: m(["pra", 16.5], ["sua", 16.7]) },
];

const SOLTAS: Solta[] = [
  { lista: m(["que", 6.0], ["você", 6.2], ["namora,", 6.5]), ate: T.take3, onde: "peito" }, // por cima do vídeo de apoio
  { lista: m(["ou", T.ou], ["os", 10.7], ["vasos,", 10.85], ["as", 11.3], ["luminárias…", 11.45]), ate: T.pra, onde: "cima" }, // embaixo das fotos, acima da cabeça
  { lista: m(["Tá", T.take4], ["na", 14.3], ["hora", 14.45], ["de", 14.7], ["levar", 14.8]), ate: T.um },
  { lista: m(["Tudo", T.tudo], ["que", 17.7], ["tá", 17.9], ["exposto", 18.1]), ate: T.com },
];

const LISTAS: ListaDef[] = [
  // recap: ela resume ("tudo que tá exposto") → o que ela citou antes, marcando ✓ um por um
  { itens: [{ txt: "poltronas", a: 17.6, m: 17.8 }, { txt: "espelhos", a: 17.9, m: 18.1 }, { txt: "luminárias", a: 18.2, m: 18.4 }], ate: T.com, onde: "peito" },
  // preço: o "de" leva ✕ e risco quando ela fala o "por"; o "por" leva ✓  (som: false = sem o som de erro no ✕, aqui ele é desconto)
  { itens: [{ txt: "de R$ 1.380", a: 21.4, m: T.por, tipo: "x" }, { txt: "por R$ 828", a: T.por, m: 23.0 }], ate: T.eSo, tam: 40, alt: 84, som: false },
];

// "os vasos, as luminárias, os quadros": 3 quadros dos vídeos de apoio que ela mandou (./editor preparar quadro …), no lugar de 3 cortes rápidos
const FOTOS: FotosDef[] = [{ srcs: ["fotos/1.jpg", "fotos/2.jpg", "fotos/3.jpg"], em: T.ou + 0.05, ate: T.pra - 0.1 }];

// O FIM: sem "comenta", a notificação é o resumo da oferta e a pílula é a ação. A foto é o rosto dela (./editor preparar rosto …)
const NOTIFICACAO: NotificacaoDef = {
  em: 27.9,
  titulo: "40% off na decoração",
  sub: "Só essa semana · Casa Lume",
  avatar: "fotos/perfil.jpg",
  botao: { txt: "Vem pra Lume", em: 28.2 },
  onde: "peito",
};

export const Video: React.FC<{ guia?: boolean }> = ({ guia }) => (
  <Edicao planos={PLANOS} atras={ATRAS} frente={FRENTE} soltas={SOLTAS} listas={LISTAS} fotos={FOTOS} notificacao={NOTIFICACAO} guia={guia} />
);
