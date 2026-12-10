#!/usr/bin/env bash
# Instala o Editor DENTRO desta pasta (nada fora dela, sem senha de administrador).
# Rode pelo comando único:  ./editor instalar      (no Windows, pelo Git Bash do Claude Code)
# Pode rodar de novo quantas vezes quiser: o que já está pronto é pulado.
AQUI="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
M="$AQUI/.motor"
cd "$AQUI" || exit 1
case "$(uname -s)" in MINGW* | MSYS* | CYGWIN*) WIN=1 ;; *) WIN= ;; esac
mkdir -p "$M/bin"
ok=() ; falhou=()
passo() { echo; echo "== $1"; }
marca() { if [ "$2" = 0 ]; then ok+=("$1"); echo "  ✅ $1"; else falhou+=("$1"); echo "  ❌ $1"; fi; }
w() { if [ -n "$WIN" ]; then cygpath -w "$1"; else echo "$1"; fi; }

passo "1/6 Node.js (motor do editor) → .motor/node"
NODE="$M/node/bin/node"; [ -n "$WIN" ] && NODE="$M/node/node.exe"
if [ -x "$NODE" ] && "$NODE" -e 'const [a,b]=process.versions.node.split(".").map(Number);process.exit(a>20||(a===20&&b>=19)?0:1)' 2>/dev/null; then
  echo "  já instalado: $("$NODE" --version)"
else
  if [ -n "$WIN" ]; then
    powershell -NoProfile -ExecutionPolicy Bypass -File "$(w "$AQUI/ferramentas/instalar-node.ps1")" -Destino "$(w "$M/node")"
  else
    bash ferramentas/instalar-node.sh "$M/node"
  fi
fi
[ -x "$NODE" ]; marca "Node.js" $?

passo "2/6 uv (roda as ferramentas em Python; baixa o Python certo sozinho) → .motor/bin"
UV="$M/bin/uv"; [ -n "$WIN" ] && UV="$M/bin/uv.exe"
if [ -x "$UV" ]; then
  echo "  já instalado: $("$UV" --version)"
elif [ -n "$WIN" ]; then
  powershell -NoProfile -ExecutionPolicy Bypass -Command "\$env:UV_INSTALL_DIR='$(w "$M/bin")'; \$env:UV_NO_MODIFY_PATH='1'; irm https://astral.sh/uv/install.ps1 | iex"
else
  curl -LsSf https://astral.sh/uv/install.sh | env UV_INSTALL_DIR="$M/bin" UV_NO_MODIFY_PATH=1 sh
fi
[ -x "$UV" ]; marca "uv" $?
# Mac sem as "ferramentas de linha de comando" da Apple: ao instalar o Python, o uv chama o install_name_tool e o macOS
# abre a janela "The install_name_tool command requires the command line developer tools". A Editor não precisa delas:
# este substituto (que fica na frente no PATH do comando único) evita a janela e usa a ferramenta de verdade quando ela existe.
if [ "$(uname -s)" = Darwin ]; then
  printf '%s\n' '#!/bin/sh' 'if /usr/bin/xcode-select -p >/dev/null 2>&1; then exec /usr/bin/install_name_tool "$@"; fi' 'exit 0' > "$M/bin/install_name_tool"
  chmod +x "$M/bin/install_name_tool"
fi

passo "3/6 Remotion (o editor) → node_modules"
./editor npm install --no-audit --no-fund --loglevel=error
[ -d node_modules/@remotion/renderer ]; marca "Remotion" $?

passo "4/6 Navegador interno do Remotion (desenha os quadros) → node_modules/.remotion"
./editor npx remotion browser ensure >/dev/null 2>&1
s=$?; marca "Navegador do Remotion" $s

passo "5/6 Transcrição (modelo ~1,6 GB, uma vez só) → .motor/modelos"
if ! ./editor transcrever --preparar; then
  echo "  o modelo grande falhou; tentando o menor (~0,5 GB)..."
  ./editor transcrever --preparar --modelo small
fi
marca "Transcrição" $?

passo "6/6 Recorte da pessoa (texto atrás da cabeça) e efeitos"
./editor recortar --preparar && ./editor sons lista >/dev/null
marca "Recorte e efeitos" $?

echo
echo "=============================================="
echo "  Editor: ${#ok[@]} de $(( ${#ok[@]} + ${#falhou[@]} )) itens prontos"
[ ${#falhou[@]} -gt 0 ] && echo "  Falhou: ${falhou[*]} (rode ./editor instalar de novo; veja .claude/skills/editor/referencias/problemas.md)"
echo "  Tudo instalado DENTRO de: $AQUI"
echo "=============================================="
[ ${#falhou[@]} -eq 0 ]
