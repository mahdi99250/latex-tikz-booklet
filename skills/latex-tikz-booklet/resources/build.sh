#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")"

ENGINE="${1:-xelatex}"
TARGET="${2:-main.tex}"

case "$ENGINE" in
  xelatex) ENGINE_FLAG="-xelatex" ;;
  lualatex) ENGINE_FLAG="-lualatex" ;;
  *)
    echo "Unsupported engine: $ENGINE (use xelatex or lualatex)" >&2
    exit 1
    ;;
esac

mkdir -p out

BASENAME="$(basename "$TARGET" .tex)"

latexmk "$ENGINE_FLAG" -synctex=1 -interaction=nonstopmode -file-line-error -outdir=out "$TARGET"

if [ -f "out/${BASENAME}.pdf" ]; then
  cp "out/${BASENAME}.pdf" "./${BASENAME}.pdf"
  rm -f out/"${BASENAME}"-*.png
  pdftoppm -r 100 -png "out/${BASENAME}.pdf" "out/${BASENAME}"
fi
