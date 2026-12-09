#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")"
ROOT="$PWD"
export TEXINPUTS="$ROOT:${TEXINPUTS:-}"

for cmd in latexmk pdftoppm; do
  if ! command -v "$cmd" >/dev/null 2>&1; then
    echo "Missing required tool: $cmd" >&2
    echo "Install on Debian/Ubuntu: sudo apt install latexmk poppler-utils texlive-xetex texlive-lang-arabic" >&2
    exit 1
  fi
done

ENGINE="${1:-xelatex}"
TARGET="${2:-main.tex}"
HTML_FLAG="${3:-}"
HTML_OUT="${4:-}"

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
  rm -f out/"${BASENAME}"-*.png
  pdftoppm -r 100 -png "out/${BASENAME}.pdf" "out/${BASENAME}"
fi

if [ "$HTML_FLAG" = "--html" ] || [ "${ONENOTE_HTML:-0}" = "1" ]; then
  if [ -n "$HTML_OUT" ]; then
    python3 "$ROOT/tex_to_onenote.py" "$TARGET" -o "$HTML_OUT"
  else
    python3 "$ROOT/tex_to_onenote.py" "$TARGET"
  fi
fi
