#!/usr/bin/env bash
set -euo pipefail

cd "$(dirname "$0")"
ROOT="$PWD"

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

if [ ! -f "$TARGET" ]; then
  echo "Target file not found: $TARGET" >&2
  exit 1
fi

TARGET_DIR_RAW="$(dirname "$TARGET")"
BASENAME="$(basename "$TARGET" .tex)"
TEXFILE="$(basename "$TARGET")"

if [ "$TARGET_DIR_RAW" = "." ] || [ "$TARGET_DIR_RAW" = "tests" ]; then
  WORK_DIR="$ROOT"
  TEX_ARG="$TARGET"
else
  WORK_DIR="$(cd "$TARGET_DIR_RAW" && pwd)"
  TEX_ARG="$TEXFILE"
fi

if [ "$(basename "$ROOT")" = "core" ]; then
  CORE_DIR="$ROOT"
  LATEX_PARENT="$(dirname "$ROOT")"
else
  CORE_DIR="$ROOT/core"
  LATEX_PARENT="$ROOT"
fi

OUT_DIR="$WORK_DIR/out"
export TEXINPUTS="$WORK_DIR:$ROOT:$CORE_DIR:$LATEX_PARENT:${TEXINPUTS:-}"

if [ -n "$HTML_OUT" ]; then
  case "$HTML_OUT" in
    /*) HTML_OUT_RESOLVED="$HTML_OUT" ;;
    "$TARGET_DIR_RAW"/*) HTML_OUT_RESOLVED="$ROOT/$HTML_OUT" ;;
    *) HTML_OUT_RESOLVED="$WORK_DIR/$HTML_OUT" ;;
  esac
else
  HTML_OUT_RESOLVED=""
fi

cd "$WORK_DIR"
mkdir -p "$OUT_DIR"

latexmk "$ENGINE_FLAG" -synctex=1 -interaction=nonstopmode -file-line-error -outdir="$OUT_DIR" "$TEX_ARG"

if [ -f "$OUT_DIR/${BASENAME}.pdf" ]; then
  rm -f "$OUT_DIR/${BASENAME}"-*.png
  pdftoppm -r 100 -png "$OUT_DIR/${BASENAME}.pdf" "$OUT_DIR/${BASENAME}"
fi

if [ "$HTML_FLAG" = "--html" ] || [ "${ONENOTE_HTML:-0}" = "1" ]; then
  if [ -n "$HTML_OUT_RESOLVED" ]; then
    python3 "$ROOT/tex_to_onenote.py" "$TEX_ARG" -o "$HTML_OUT_RESOLVED"
  else
    python3 "$ROOT/tex_to_onenote.py" "$TEX_ARG"
  fi
fi
