#!/bin/bash
# Instala o Node.js 24 LTS DENTRO da pasta do Editor (.motor/node), sem administrador (Mac/Linux).
# Uso: bash ferramentas/instalar-node.sh <pasta-destino>   (o ./editor instalar já chama)
set -e
DEST="${1:?informe a pasta de destino}"
case "$(uname -s)" in
  Darwin) SO=darwin ;;
  Linux) SO=linux ;;
  *) echo "erro: no Windows o instalar.sh usa o instalar-node.ps1"; exit 1 ;;
esac
case "$(uname -m)" in arm64 | aarch64) ARQ=arm64 ;; *) ARQ=x64 ;; esac
BASE=https://nodejs.org/dist/latest-v24.x
F=$(curl -fsSL "$BASE/SHASUMS256.txt" | grep -o "node-v24[0-9.]*-$SO-$ARQ.tar.gz" | head -1 || true)
if [ -z "$F" ]; then
  echo "erro: não consegui achar o Node 24 em nodejs.org (confira a internet)."
  exit 1
fi
echo "  baixando $F ..."
NOVO="$DEST.novo"
[ -d "$NOVO" ] && mv "$NOVO" "$NOVO.velho.$$"
mkdir -p "$NOVO"
curl -fsSL "$BASE/$F" | tar -xz -C "$NOVO" --strip-components 1
[ -d "$DEST" ] && mv "$DEST" "$DEST.velho.$$"
mv "$NOVO" "$DEST"
"$DEST/bin/node" --version
