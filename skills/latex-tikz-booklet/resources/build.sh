#!/usr/bin/env bash
# build.sh (v3.2) -- compile any topic folder .tex file (workspace root or plugin tests/)
#   ./build.sh xelatex /path/to/workspace/Gear_Design_Notes/Gear_Design_Notes.tex
#   ./build.sh xelatex tests/test-v28-styles.tex
# Output (PDF + PNG + logs) always goes to <folder-of-target>/out/ .
# Core libraries (styles.tex, icons.tex) are found through TEXINPUTS (this script's folder).
set -euo pipefail

CALL_DIR="$PWD"
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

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

# Resolve target: caller-relative first, then plugin-root-relative (tests/...)
if [ -f "$TARGET" ]; then
  TARGET_ABS="$(cd "$(dirname "$TARGET")" && pwd)/$(basename "$TARGET")"
elif [ -f "$ROOT/$TARGET" ]; then
  TARGET_ABS="$(cd "$(dirname "$ROOT/$TARGET")" && pwd)/$(basename "$TARGET")"
else
  echo "Target file not found: $TARGET" >&2
  exit 1
fi

TARGET_DIR="$(dirname "$TARGET_ABS")"
TEXFILE="$(basename "$TARGET_ABS")"
BASENAME="$(basename "$TARGET_ABS" .tex)"

if [ "$TARGET_DIR" = "$ROOT/tests" ]; then
  WORK_DIR="$ROOT"
  TEX_ARG="tests/$TEXFILE"
else
  WORK_DIR="$TARGET_DIR"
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

HTML_OUT_RESOLVED=""
if [ -n "$HTML_OUT" ]; then
  case "$HTML_OUT" in
    /*) HTML_OUT_RESOLVED="$HTML_OUT" ;;
    out/*) HTML_OUT_RESOLVED="$WORK_DIR/$HTML_OUT" ;;
    *) HTML_OUT_RESOLVED="$CALL_DIR/$HTML_OUT" ;;
  esac
fi

cd "$WORK_DIR"
mkdir -p "$OUT_DIR"

# latexmk reruns xelatex until references/TOC page numbers are stable (no "??")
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
