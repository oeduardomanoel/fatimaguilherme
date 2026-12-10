import React from "react";
import { Edicao, m, plano } from "./motor";
import type { FotosDef, ListaDef, NotificacaoDef, Palavra, Plano, Solta } from "./motor";

// ======================================================================
// A EDIÇÃO DESTE VÍDEO (Dynamic Word) — é o único arquivo que muda de um vídeo para o outro.
// Guia: .claude/skills/editor/SKILL.md (na pasta do Editor) · exemplo completo: .claude/skills/editor/referencias/exemplo-Video.tsx
// Tudo em SEGUNDOS do vídeo (o tempo de cada palavra está em src/palavras.json). Aqui só se diz O QUE aparece e QUANDO:
// a posição e o tamanho de cada peça saem sozinhos da cabeça medida (src/cabeca.json) e do zoom de cada plano.
// Os efeitos sonoros também saem sozinhos (um por acontecimento, da Editing SFX). Sem música.
// ======================================================================

// câmera: um plano por frase, com chicote em toda troca. plano(início, zoom, de onde vem o chicote)
// zoom 1,0 = aberto · 1,06–1,1 = médio · 1,36 = fechado (ele aproxima menos sozinho se a cabeça for subir demais)
const PLANOS: Plano[] = [plano(0, 1, "nao")]; // PLANOS_AUTOMATICOS

// a palavra GIGANTE na cor da paleta, ATRÁS da cabeça. cima = as palavrinhas que levam até ela (palavra por palavra).
// { palavra: "2011.", em: 1.25, ate: 1.91, cima: m(["eu", 0.59], ["editei", 0.83], ["em", 1.15]), forte: true, raios: [1.47] }
const ATRAS: Palavra[] = []; // ATRAS_AUTOMATICAS

// a palavra em CONTORNO no peito (a segunda palavra da frase). Mesmo formato do ATRAS, com tipo: "contorno".
const FRENTE: Palavra[] = [];

// palavrinhas brancas uma por uma, sem palavra gigante (vão sozinhas para cima da cabeça ou para o peito)
const SOLTAS: Solta[] = []; // SOLTAS_AUTOMATICAS

// checklist de vidro: cada item entra em `a` e marca em `m` (✓; tipo: "x" = ✕ com risco, "nada" = sem marca)
// { itens: [{ txt: "cortando", a: 6.11, m: 6.29 }, { txt: "editar", a: 11.99, m: 12.17, tipo: "x" }], ate: 9.18 }
const LISTAS: ListaDef[] = [];

// até 3 fotos acima da cabeça, atrás da pessoa (arquivos em public/fotos; só fotos da pessoa ou que ela mandou)
// { srcs: ["fotos/1.jpg", "fotos/2.jpg", "fotos/3.jpg"], em: 14.25, ate: 15.15 }
const FOTOS: FotosDef[] = [];

// a mensagem do fim + a pílula de ação ("comenta …")
const NOTIFICACAO: NotificacaoDef | undefined = undefined; // NOTIFICACAO_AUTOMATICA

export const Video: React.FC<{ guia?: boolean }> = ({ guia }) => (
  <Edicao
    planos={PLANOS}
    atras={ATRAS}
    frente={FRENTE}
    soltas={SOLTAS}
    listas={LISTAS}
    fotos={FOTOS}
    notificacao={NOTIFICACAO}
    guia={guia}
    som={<>{/* efeitos a mais, além dos automáticos: <Som nome="kids-cheering" em={…} /> (os 198 nomes: ./editor sons lista) */}</>}
  />
);

void m; // m([palavra, tempo], …) monta as palavrinhas
