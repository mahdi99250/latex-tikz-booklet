#!/usr/bin/env bash
# build.sh (v3.3.1) -- compile any topic folder .tex file (workspace root or repo tests/)
#   ./build.sh xelatex /path/to/workspace/Gear_Design_Notes/Gear_Design_Notes.tex
#   ./build.sh xelatex tests/test-v33-features.tex
# Output (PDF + PNG + logs) always goes to <folder-of-target>/out/ .
# Core libraries (styles.tex, icons.tex, icons/*.tex) are found through TEXINPUTS.
set -euo pipefail

CALL_DIR="$PWD"
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "$ROOT/../../.." 2>/dev/null && pwd || echo "$ROOT")"

if ! command -v pdftoppm >/dev/null 2>&1; then
  echo "Missing required tool: pdftoppm" >&2
  echo "Install on Debian/Ubuntu: sudo apt install poppler-utils" >&2
  exit 1
fi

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

if ! command -v "$ENGINE" >/dev/null 2>&1; then
  echo "Missing required tool: $ENGINE" >&2
  echo "Install on Debian/Ubuntu: sudo apt install texlive-xetex texlive-lang-arabic" >&2
  exit 1
fi

# Resolve target: caller-relative first, then repo-root-relative, then resources-relative
if [ -f "$TARGET" ]; then
  TARGET_ABS="$(cd "$(dirname "$TARGET")" && pwd)/$(basename "$TARGET")"
elif [ -f "$REPO_ROOT/$TARGET" ]; then
  TARGET_ABS="$(cd "$(dirname "$REPO_ROOT/$TARGET")" && pwd)/$(basename "$TARGET")"
elif [ -f "$ROOT/$TARGET" ]; then
  TARGET_ABS="$(cd "$(dirname "$ROOT/$TARGET")" && pwd)/$(basename "$TARGET")"
else
  echo "Target file not found: $TARGET" >&2
  exit 1
fi

TARGET_DIR="$(dirname "$TARGET_ABS")"
TEXFILE="$(basename "$TARGET_ABS")"
BASENAME="$(basename "$TARGET_ABS" .tex)"

WORK_DIR="$TARGET_DIR"
TEX_ARG="$TEXFILE"

if [ "$(basename "$ROOT")" = "core" ]; then
  CORE_DIR="$ROOT"
  LATEX_PARENT="$(dirname "$ROOT")"
else
  CORE_DIR="$ROOT/core"
  LATEX_PARENT="$ROOT"
fi

case "$(uname -s 2>/dev/null || echo Linux)" in
  MINGW*|MSYS*|CYGWIN*)
    TEXSEP=";"
    if command -v cygpath >/dev/null 2>&1; then
      TEX_WORK="$(cygpath -m "$WORK_DIR")"
      TEX_ROOT="$(cygpath -m "$ROOT")"
      TEX_CORE="$(cygpath -m "$CORE_DIR")"
      TEX_PARENT="$(cygpath -m "$LATEX_PARENT")"
    else
      TEX_WORK="$WORK_DIR"; TEX_ROOT="$ROOT"; TEX_CORE="$CORE_DIR"; TEX_PARENT="$LATEX_PARENT"
    fi
    ;;
  *)
    TEXSEP=":"
    TEX_WORK="$WORK_DIR"; TEX_ROOT="$ROOT"; TEX_CORE="$CORE_DIR"; TEX_PARENT="$LATEX_PARENT"
    ;;
esac

OUT_DIR="$WORK_DIR/out"
export TEXINPUTS="${TEX_WORK}${TEXSEP}${TEX_ROOT}${TEXSEP}${TEX_CORE}${TEXSEP}${TEX_PARENT}${TEXSEP}${TEXINPUTS:-}"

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

# Prefer latexmk; fall back to two direct engine passes when latexmk/perl is unavailable
if command -v latexmk >/dev/null 2>&1 && latexmk "$ENGINE_FLAG" -synctex=1 -interaction=nonstopmode -file-line-error -outdir="$OUT_DIR" "$TEX_ARG"; then
  :
else
  echo "[build.sh] latexmk unavailable or failed; falling back to 2x $ENGINE passes." >&2
  "$ENGINE" -synctex=1 -interaction=nonstopmode -file-line-error -output-directory="$OUT_DIR" "$TEX_ARG"
  "$ENGINE" -synctex=1 -interaction=nonstopmode -file-line-error -output-directory="$OUT_DIR" "$TEX_ARG"
fi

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
elif [ "$HTML_FLAG" = "--web" ]; then
  if [ -n "$HTML_OUT_RESOLVED" ]; then
    python3 "$ROOT/tex_to_onenote.py" "$TEX_ARG" --web -o "$HTML_OUT_RESOLVED"
  else
    python3 "$ROOT/tex_to_onenote.py" "$TEX_ARG" --web
  fi
fi
