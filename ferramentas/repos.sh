#!/usr/bin/env bash
# =====================================================================
# Os 20 repositórios de apoio do Editor (lista em repos/catalogo.json).
# Ficam em repos/<id>, DENTRO desta pasta. São consulta para a IA escolher efeitos e técnicas;
# nenhum deles é instalado nos projetos de vídeo.
#
#   ./editor repos                    → mostra quais estão aqui, quais estão em outra pasta do computador
#                                       (outra instalação do Editor) e quais faltam
#   ./editor repos instalar           → copia os que já estão no computador e baixa só os que faltam
#   ./editor repos instalar <id> …    → só esses (ex.: ./editor repos instalar three.js remotion)
#
# Baixa a versão atual de cada um (sem histórico) pelo GitHub, com curl + tar. Não precisa de git.
# O que já está pronto é pulado; se a internet cair, é só rodar de novo.
# =====================================================================
set -u
AQUI="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
CAT="$AQUI/repos/catalogo.json"
DEST="$AQUI/repos"
LOG="$AQUI/.motor/progresso.log"
[ -f "$CAT" ] || { echo "erro: não achei repos/catalogo.json" >&2; exit 1; }

# id e url de cada repositório (o catálogo tem um por linha)
lista() { sed -n 's/.*"id":"\([^"]*\)","url":"\([^"]*\)".*/\1 \2/p' "$CAT"; }

# repositório completo = pasta com arquivos de verdade (não só uma pasta vazia de um download que caiu)
pronto() { [ -d "$1" ] && [ -f "$1/.editor-ok" -o -d "$1/.git" ] && [ -n "$(ls -A "$1" 2>/dev/null)" ]; }

# outras instalações do Editor neste computador (pasta com repos/catalogo.json), até 4 níveis abaixo da pasta
# do usuário e na raiz dos discos; usadas para copiar em vez de baixar de novo
outras() {
  local base f
  for base in "$HOME" /c /d /e /Volumes/*; do
    [ -d "$base" ] || continue
    find "$base" -maxdepth 4 \( -name node_modules -o -name .git -o -name .motor -o -name 'AppData' -o -name 'Library' \
      -o -name 'Windows' -o -name 'Program Files*' -o -name '$Recycle.Bin' -o -name 'System Volume Information' \) -prune \
      -o -path "*/repos/catalogo.json" -print 2>/dev/null
  done | while read -r f; do
    f="$(cd "$(dirname "$f")" && pwd)"
    [ "$f" = "$DEST" ] || echo "$f"
  done | sort -u
}

onde_tem() {   # onde_tem <id> → pasta de outra instalação que já tem esse repositório
  local o
  for o in $OUTRAS; do pronto "$o/$1" && { echo "$o/$1"; return; }; done
}

marca_painel() {   # marca a etapa no painel de progresso (se ele estiver ligado; se não, não faz nada)
  mkdir -p "$AQUI/.motor"
  printf '{"t":%s,"tipo":"repos","proj":"repositórios","etapa":"repos","estado":"%s","feito":%s,"total":%s,"unidade":"repositórios","detalhe":"%s"}\n' \
    "$(date +%s)" "$1" "$2" "$3" "$4" >>"$LOG" 2>/dev/null || true
}

ACAO="${1:-status}"
shift 2>/dev/null
QUERO=" $* "
OUTRAS="$([ -n "${EDITOR_SEM_BUSCA:-}" ] || outras)"   # EDITOR_SEM_BUSCA=1: não procura outras instalações (teste)

tem=0 copia=0 falta=0
while read -r id url; do
  [ -n "$id" ] || continue
  if pronto "$DEST/$id"; then tem=$((tem + 1))
  elif [ -n "$(onde_tem "$id")" ]; then copia=$((copia + 1))
  else falta=$((falta + 1)); fi
done < <(lista)
total=$((tem + copia + falta))

if [ "$ACAO" = status ]; then
  echo "Repositórios de apoio ($total no catálogo):"
  while read -r id url; do
    if pronto "$DEST/$id"; then echo "  ✅ $id"
    elif o="$(onde_tem "$id")"; [ -n "$o" ]; then echo "  📁 $id  (já está no computador: $o — dá para copiar, sem baixar)"
    else echo "  ⬜ $id  (falta)"; fi
  done < <(lista)
  echo
  if [ $((copia + falta)) -eq 0 ]; then
    echo "TODOS OS $total ESTÃO AQUI"
  else
    echo "FALTAM $((copia + falta)) DE $total: $copia já estão em outra pasta do computador (cópia), $falta precisam ser baixados."
    [ "$falta" -gt 0 ] && echo "Download: uns 1,5 a 3 GB no total, 10 a 30 min (depende da internet). Fica tudo em repos/."
    echo "Para instalar: ./editor repos instalar"
  fi
  exit 0
fi

[ "$ACAO" = instalar ] || { echo "uso: ./editor repos [instalar [<id> …]]" >&2; exit 1; }
command -v curl >/dev/null || { echo "erro: falta o curl neste computador" >&2; exit 1; }
command -v tar >/dev/null || { echo "erro: falta o tar neste computador" >&2; exit 1; }

n=0 ok=0 erro=0
marca_painel andando 0 "$total" "começando"
while read -r id url; do
  [ -n "$id" ] || continue
  [ "$QUERO" = "  " ] || case "$QUERO" in *" $id "*) ;; *) continue ;; esac
  n=$((n + 1))
  d="$DEST/$id"
  if pronto "$d"; then echo "✅ $id (já estava)"; ok=$((ok + 1)); marca_painel andando "$ok" "$total" "$id"; continue; fi
  rm -rf "$d.baixando"
  if o="$(onde_tem "$id")"; [ -n "$o" ]; then
    echo "📁 $id: copiando de $o"
    if cp -R "$o" "$d.baixando" 2>/dev/null; then
      touch "$d.baixando/.editor-ok"; rm -rf "$d"; mv "$d.baixando" "$d"; echo "✅ $id"; ok=$((ok + 1))
      marca_painel andando "$ok" "$total" "$id"; continue
    fi
    echo "   a cópia falhou; vou baixar"
  fi
  dono_repo="$(printf '%s' "$url" | sed -e 's#^https://github.com/##' -e 's#\.git$##')"
  echo "⬇️  $id: baixando $dono_repo"
  mkdir -p "$d.baixando"
  if curl -fsSL --retry 3 --connect-timeout 20 "https://codeload.github.com/$dono_repo/tar.gz/HEAD" \
      | tar -xzf - -C "$d.baixando" --strip-components=1 2>/dev/null \
      && [ -n "$(ls -A "$d.baixando")" ]; then
    touch "$d.baixando/.editor-ok"; rm -rf "$d"; mv "$d.baixando" "$d"
    echo "✅ $id ($(du -sh "$d" 2>/dev/null | cut -f1))"; ok=$((ok + 1))
  else
    rm -rf "$d.baixando"; echo "❌ $id: não consegui baixar (internet? rode ./editor repos instalar de novo)"; erro=$((erro + 1))
  fi
  marca_painel andando "$ok" "$total" "$id"
done < <(lista)

echo
if [ "$erro" -eq 0 ]; then
  marca_painel feito "$ok" "$total" "pronto"
  echo "PRONTO: $ok repositório(s) em repos/ ($(du -sh "$DEST" 2>/dev/null | cut -f1) no total)"
else
  marca_painel erro "$ok" "$total" "$erro com erro"
  echo "FALTARAM $erro: rode ./editor repos instalar de novo (o que já está pronto é pulado)"
  exit 1
fi
