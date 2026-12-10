#!/usr/bin/env bash
# Teste do Editor de ponta a ponta, SEM vídeo de pessoa nenhuma: o vídeo de teste é um fundo claro com um tom baixo.
# Roda cada ferramenta de verdade num projeto temporário (projetos/teste-da-editor), mostra ✅/❌ e apaga tudo no fim.
# Leva uns 2 minutos. Dá para acompanhar no painel de progresso (http://127.0.0.1:8795).
#   ./editor testar
AQUI="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$AQUI" || exit 1
export CAPSULA_RUN=teste
N=teste-da-editor
P="projetos/$N"
T=".motor/teste"
ok=() ; falhou=()
marca() { if [ "$2" = 0 ]; then ok+=("$1"); echo "  ✅ $1"; else falhou+=("$1"); echo "  ❌ $1"; fi; }
etapa() { ./editor progresso "$N" "$1" "$2" >/dev/null 2>&1; }
fim() {
  echo
  echo "=============================================="
  echo "  Teste do Editor: ${#ok[@]} de 6 etapas ok"
  if [ ${#falhou[@]} -eq 0 ] && [ ${#ok[@]} -eq 6 ]; then
    rm -rf "$P" "$T"
    echo "  Tudo funcionando. (o projeto de teste foi apagado)"
    echo "=============================================="
    exit 0
  fi
  echo "  Falhou: ${falhou[*]}"
  echo "  O projeto de teste ficou em $P para ver o que houve (veja .claude/skills/editor/referencias/problemas.md)."
  echo "=============================================="
  exit 1
}

rm -rf "$P" "$T"
mkdir -p "$T"
./editor progresso limpar >/dev/null 2>&1
./editor progresso lote teste "$N"

echo; echo "== 1/6 vídeo de teste (fundo claro e um tom de áudio, sem pessoa)"
etapa video-teste andando
./editor uv run -q ferramentas/teste_video.py "$T/video-teste.mp4"
s=$?; [ $s = 0 ] && etapa video-teste feito || etapa video-teste erro
marca "vídeo de teste" $s; [ $s = 0 ] || fim

echo; echo "== 2/6 transcrição (o vídeo de teste não tem fala: se aparecer uma frase inventada, é normal; aqui só confere que o modelo roda)"
./editor transcrever "$T/video-teste.mp4" "$P/trabalho/transcricao.json"
s=$?; marca "transcrição" $s; [ $s = 0 ] || fim

echo; echo "== 3/6 corte (monta o projeto e o vídeo cortado)"
./editor cortar montar "$T/video-teste.mp4" - "$P" --sem-corte --transcricao "$P/trabalho/transcricao.json"
s=$?; marca "corte e projeto" $s; [ $s = 0 ] || fim

echo; echo "== 4/6 recorte da pessoa (sem pessoa no vídeo: confere que o recorte roda)"
./editor recortar "$P"
s=$?; marca "recorte" $s; [ $s = 0 ] || fim

echo; echo "== 5/6 edição de teste: código e quadros"
etapa conferir andando
cat > "$P/src/Video.tsx" <<'TSX'
import React from "react";
import { Edicao, m, plano } from "./motor";
import type { Palavra, Plano, Solta } from "./motor";

// edição do TESTE do Editor (vídeo sem pessoa): uma palavra gigante, palavrinhas e três planos com chicote
const PLANOS: Plano[] = [plano(0, 1, "nao"), plano(1.6, 1.1), plano(2.8, 1, "-h")];
const ATRAS: Palavra[] = [{ palavra: "teste", em: 0.9, ate: 2.7, cima: m(["isso", 0.3], ["é", 0.55], ["um", 0.7]), forte: true, raios: [1.1] }];
const SOLTAS: Solta[] = [{ lista: m(["tudo", 2.8], ["funcionando", 3.05]), ate: 4 }];

export const Video: React.FC<{ guia?: boolean }> = ({ guia }) => <Edicao planos={PLANOS} atras={ATRAS} soltas={SOLTAS} guia={guia} />;
TSX
./editor npx tsc --noEmit -p "$P" && ./editor quadros "$N" 0.6 1.5 3.3
s=$?; [ $s = 0 ] || etapa conferir erro
marca "código e quadros" $s; [ $s = 0 ] || fim

echo; echo "== 6/6 prévia com som (o render, em tamanho pequeno)"
./editor previa "$N"
s=$?
if [ $s = 0 ] && [ "$(wc -c < "$P/trabalho/previa.mp4" 2>/dev/null || echo 0)" -gt 20000 ]; then s=0; else s=1; fi
marca "prévia com som" $s
fim
