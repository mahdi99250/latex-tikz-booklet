#!/usr/bin/env python3
r"""tex_to_onenote.py — Deterministic LaTeX-to-OneNote HTML5 converter (v3.1).

Reads a bilingual Persian/English LaTeX booklet (main.tex + styles.tex + icons.tex
+ diagrams/*.tex) directly and generates a self-contained HTML5 file designed to
copy/paste cleanly into Microsoft OneNote while closely matching main.pdf:
  - Preserves 100% of prose, section numbering, lists, tables, multicols & callout boxes
  - Compiles ALL diagrams (endiagramcard/diagramcard/tikzpicture/pgfplots) and display
    math + complex inline math (\frac, \sqrt, \xrightarrow, ...) in ONE fast XeLaTeX
    standalone multi-page batch using the exact main.tex preamble (styles + icons + xepersian)
  - Renders 300 DPI PNGs trimmed with pure Python (no external Pillow dependency) at a
    uniform scale relative to the HTML container so equations and diagrams never overflow
  - Uses inline CSS only, table-based layouts, and dedicated accent <td> columns
    (avoiding border-right on <table>, flexbox, grid, <style>, and JS)
"""

from __future__ import annotations

import argparse
import base64
import html
import os
import re
import struct
import subprocess
import sys
import tempfile
import zlib
from pathlib import Path
from typing import Dict, List, Optional, Tuple


# ---------------------------------------------------------------------------
# Pure-Python 300 DPI PNG Reader + Whitespace Trimmer (no PIL needed)
# ---------------------------------------------------------------------------

def _paeth(a: int, b: int, c: int) -> int:
    p = a + b - c
    pa = abs(p - a)
    pb = abs(p - b)
    pc = abs(p - c)
    if pa <= pb and pa <= pc:
        return a
    if pb <= pc:
        return b
    return c


def trim_and_encode_png(png_path: Path, pad: int = 8, white_thresh: int = 250) -> Tuple[str, int, int]:
    """Read an 8-bit RGB/RGBA/Grayscale PNG, crop near-white margins, return (b64, w, h)."""
    data = png_path.read_bytes()
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError(f"Not a PNG file: {png_path}")

    pos = 8
    width = height = bit_depth = color_type = 0
    idat_chunks: List[bytes] = []
    while pos + 8 <= len(data):
        length = struct.unpack(">I", data[pos:pos + 4])[0]
        ctype = data[pos + 4:pos + 8]
        cdata = data[pos + 8:pos + 8 + length]
        pos += 12 + length
        if ctype == b"IHDR":
            width, height, bit_depth, color_type, _, _, _ = struct.unpack(">IIBBBBB", cdata)
        elif ctype == b"IDAT":
            idat_chunks.append(cdata)
        elif ctype == b"IEND":
            break

    # Fallback without trimming if exotic PNG format (interlaced or non-8-bit)
    if bit_depth != 8 or color_type not in (0, 2, 6):
        return base64.b64encode(data).decode("ascii"), width, height

    bpp = {0: 1, 2: 3, 6: 4}[color_type]
    stride = width * bpp
    raw = zlib.decompress(b"".join(idat_chunks))

    rows: List[bytearray] = []
    idx = 0
    prev = bytearray(stride)
    for _y in range(height):
        flt = raw[idx]
        idx += 1
        cur = bytearray(raw[idx:idx + stride])
        idx += stride
        if flt == 1:
            for i in range(bpp, stride):
                cur[i] = (cur[i] + cur[i - bpp]) & 0xFF
        elif flt == 2:
            for i in range(stride):
                cur[i] = (cur[i] + prev[i]) & 0xFF
        elif flt == 3:
            for i in range(stride):
                left = cur[i - bpp] if i >= bpp else 0
                cur[i] = (cur[i] + ((left + prev[i]) >> 1)) & 0xFF
        elif flt == 4:
            for i in range(stride):
                a = cur[i - bpp] if i >= bpp else 0
                b = prev[i]
                c = prev[i - bpp] if i >= bpp else 0
                cur[i] = (cur[i] + _paeth(a, b, c)) & 0xFF
        rows.append(cur)
        prev = cur

    min_x, min_y = width, height
    max_x, max_y = -1, -1
    for y, row in enumerate(rows):
        for x in range(width):
            off = x * bpp
            if bpp == 1:
                r = g = b = row[off]
                a = 255
            elif bpp == 3:
                r, g, b = row[off], row[off + 1], row[off + 2]
                a = 255
            else:
                r, g, b, a = row[off], row[off + 1], row[off + 2], row[off + 3]
            if a > 10 and (r < white_thresh or g < white_thresh or b < white_thresh):
                if x < min_x:
                    min_x = x
                if x > max_x:
                    max_x = x
                if y < min_y:
                    min_y = y
                if y > max_y:
                    max_y = y

    if max_x < min_x or max_y < min_y:
        return base64.b64encode(data).decode("ascii"), width, height

    x0 = max(0, min_x - pad)
    y0 = max(0, min_y - pad)
    x1 = min(width - 1, max_x + pad)
    y1 = min(height - 1, max_y + pad)
    new_w = x1 - x0 + 1
    new_h = y1 - y0 + 1

    # Rebuild RGB PNG (flatten alpha onto white so OneNote never renders black/grey alpha)
    out_raw = bytearray()
    for y in range(y0, y1 + 1):
        out_raw.append(0)  # filter 0
        row = rows[y]
        for x in range(x0, x1 + 1):
            off = x * bpp
            if bpp == 1:
                v = row[off]
                out_raw.extend((v, v, v))
            elif bpp == 3:
                out_raw.extend(row[off:off + 3])
            else:
                r, g, b, a = row[off], row[off + 1], row[off + 2], row[off + 3]
                if a == 255:
                    out_raw.extend((r, g, b))
                else:
                    inv = 255 - a
                    out_raw.extend(((r * a + 255 * inv) // 255, (g * a + 255 * inv) // 255, (b * a + 255 * inv) // 255))

    def chunk(ctype: bytes, payload: bytes) -> bytes:
        return struct.pack(">I", len(payload)) + ctype + payload + struct.pack(">I", zlib.crc32(ctype + payload) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", new_w, new_h, 8, 2, 0, 0, 0)
    idat = zlib.compress(bytes(out_raw), level=6)
    trimmed = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", idat) + chunk(b"IEND", b"")
    return base64.b64encode(trimmed).decode("ascii"), new_w, new_h


# ---------------------------------------------------------------------------
# Persian Digits & Inline Math/Text Conversion Helpers
# ---------------------------------------------------------------------------

PERSIAN_DIGITS = str.maketrans("0123456789", "۰۱۲۳۴۵۶۷۸۹")

def to_persian_digits(s: str) -> str:
    return s.translate(PERSIAN_DIGITS)


LATEX_SYMBOLS = {
    r"\alpha": "&alpha;", r"\beta": "&beta;", r"\gamma": "&gamma;", r"\delta": "&delta;",
    r"\epsilon": "&epsilon;", r"\varepsilon": "&epsilon;", r"\zeta": "&zeta;", r"\eta": "&eta;",
    r"\theta": "&theta;", r"\vartheta": "&theta;", r"\iota": "&iota;", r"\kappa": "&kappa;",
    r"\lambda": "&lambda;", r"\mu": "&mu;", r"\nu": "&nu;", r"\xi": "&xi;",
    r"\pi": "&pi;", r"\rho": "&rho;", r"\sigma": "&sigma;", r"\tau": "&tau;",
    r"\upsilon": "&upsilon;", r"\phi": "&phi;", r"\varphi": "&phi;", r"\chi": "&chi;",
    r"\psi": "&psi;", r"\omega": "&omega;",
    r"\Gamma": "&Gamma;", r"\Delta": "&Delta;", r"\Theta": "&Theta;", r"\Lambda": "&Lambda;",
    r"\Xi": "&Xi;", r"\Pi": "&Pi;", r"\Sigma": "&Sigma;", r"\Phi": "&Phi;",
    r"\Psi": "&Psi;", r"\Omega": "&Omega;",
    r"\cdot": "&middot;", r"\times": "&times;", r"\div": "&divide;", r"\pm": "&plusmn;",
    r"\mp": "&#8723;", r"\approx": "&approx;", r"\equiv": "&equiv;", r"\neq": "&ne;",
    r"\ne": "&ne;", r"\leq": "&le;", r"\le": "&le;", r"\geq": "&ge;", r"\ge": "&ge;",
    r"\ll": "&ll;", r"\gg": "&gg;", r"\infty": "&infin;", r"\partial": "&part;",
    r"\nabla": "&nabla;", r"\propto": "&prop;", r"\degree": "&deg;",
    r"\rightarrow": "&rarr;", r"\to": "&rarr;", r"\leftarrow": "&larr;",
    r"\Rightarrow": "&rArr;", r"\implies": "&rArr;", r"\iff": "&hArr;",
    r"\leftrightarrow": "&harr;", r"\in": "&isin;", r"\forall": "&forall;", r"\exists": "&exist;",
    r"\sim": "~", r"\simeq": "&simeq;", r"\cong": "&cong;", r"\circ": "&deg;",
    r"\perp": "&perp;", r"\parallel": "&#8741;", r"\angle": "&ang;",
    r"\quad": "&nbsp;&nbsp;", r"\qquad": "&nbsp;&nbsp;&nbsp;&nbsp;",
    r"\,": "&thinsp;", r"\;": "&nbsp;", r"\:": "&nbsp;", r"\!": "",
    r"\sin": "sin", r"\cos": "cos", r"\tan": "tan", r"\cot": "cot",
    r"\sec": "sec", r"\csc": "csc", r"\arcsin": "arcsin", r"\arccos": "arccos",
    r"\arctan": "arctan", r"\ln": "ln", r"\log": "log", r"\exp": "exp",
    r"\lim": "lim", r"\max": "max", r"\min": "min",
    r"\cdots": "&hellip;", r"\ldots": "&hellip;", r"\dots": "&hellip;",
    r"\left": "", r"\right": "", r"\big": "", r"\Big": "",
}

COMPLEX_INLINE_RE = re.compile(
    r"\\(?:frac|dfrac|tfrac|cfrac|sqrt|sum|int|oint|prod|xrightarrow|xleftarrow|"
    r"binom|overline|underline|stackrel|overset|underset|matrix|pmatrix|bmatrix|cases)\b"
)


# ---------------------------------------------------------------------------
# Balanced-Brace TeX Lexer Utilities
# ---------------------------------------------------------------------------

def strip_tex_comments(src: str) -> str:
    """Strip TeX % comments while preserving literal % inside verbatim/lstlisting/codeblock."""
    out: List[str] = []
    verb_env: Optional[str] = None
    verb_begin_re = re.compile(r"\\begin\{(verbatim|lstlisting|codeblock)\}")
    for line in src.splitlines():
        if verb_env is not None:
            out.append(line)
            if re.search(rf"\\end\{{{verb_env}\}}", line):
                verb_env = None
            continue
        m_vb = verb_begin_re.search(line)
        if m_vb:
            verb_env = m_vb.group(1)
            if re.search(rf"\\end\{{{verb_env}\}}", line[m_vb.end():]):
                verb_env = None
            out.append(line)
            continue
        i = 0
        cut = len(line)
        while i < len(line):
            if line[i] == "%":
                bs = 0
                j = i - 1
                while j >= 0 and line[j] == "\\":
                    bs += 1
                    j -= 1
                if bs % 2 == 0:
                    cut = i
                    break
            i += 1
        out.append(line[:cut])
    return "\n".join(out)


def skip_ws(s: str, i: int) -> int:
    while i < len(s) and s[i] in " \t\r\n":
        i += 1
    return i


def read_balanced(s: str, i: int, open_ch: str = "{", close_ch: str = "}") -> Tuple[str, int]:
    """Assume s[i] == open_ch; return (inner, next_pos_after_close)."""
    assert i < len(s) and s[i] == open_ch
    depth = 0
    start = i + 1
    k = i
    while k < len(s):
        ch = s[k]
        if ch == "\\":
            k += 2
            continue
        if ch == open_ch:
            depth += 1
        elif ch == close_ch:
            depth -= 1
            if depth == 0:
                return s[start:k], k + 1
        k += 1
    return s[start:], len(s)


def find_matching_env_end(s: str, start_after_begin: int, env_name: str) -> Tuple[str, int]:
    """Find matching \\end{env_name} handling nested same-name environments."""
    begin_pat = f"\\begin{{{env_name}}}"
    end_pat = f"\\end{{{env_name}}}"
    depth = 1
    pos = start_after_begin
    while pos < len(s):
        nb = s.find(begin_pat, pos)
        ne = s.find(end_pat, pos)
        if ne == -1:
            return s[start_after_begin:], len(s)
        if nb != -1 and nb < ne:
            depth += 1
            pos = nb + len(begin_pat)
        else:
            depth -= 1
            if depth == 0:
                return s[start_after_begin:ne], ne + len(end_pat)
            pos = ne + len(end_pat)
    return s[start_after_begin:], len(s)


def resolve_inputs(
    tex: str,
    root_dir: Path,
    seen: Optional[set] = None,
    include_only: Optional[set] = None,
) -> str:
    """Inline \\input/\\include files while respecting \\includeonly and skipping styles/icons."""
    if seen is None:
        seen = set()

    def repl(m: re.Match) -> str:
        cmd, rel = m.group(1), m.group(2).strip()
        if Path(rel).name in ("styles", "styles.tex", "icons", "icons.tex"):
            return ""
        if cmd == "include" and include_only is not None:
            norm = rel.removesuffix(".tex")
            if norm not in include_only and Path(norm).name not in include_only:
                return ""
        cand = root_dir / rel
        if not cand.exists() and not rel.endswith(".tex"):
            cand = root_dir / f"{rel}.tex"
        if cand.exists() and cand.resolve() not in seen:
            seen.add(cand.resolve())
            sub = strip_tex_comments(cand.read_text(encoding="utf-8"))
            return resolve_inputs(sub, root_dir, seen, include_only=include_only)
        return m.group(0)

    return re.sub(r"\\(input|include)\{([^}]+)\}", repl, tex)


# ---------------------------------------------------------------------------
# XeLaTeX Standalone Multi-Page Batch Compiler
# ---------------------------------------------------------------------------

class SnippetRenderer:
    """Queues diagrams + equations + complex inline math and compiles all in ONE XeLaTeX run."""

    def __init__(self, tex_dir: Path, preamble: str, dpi: int = 300, max_width: int = 740):
        self.tex_dir = tex_dir
        self.preamble = preamble
        self.dpi = dpi
        self.max_width = max_width
        self.items: List[Tuple[str, str, str]] = []  # (kind, tex_code, alt_text)
        self.rendered: List[Tuple[str, int, int, str]] = []  # (b64, css_w, css_h, alt)

    def queue(self, kind: str, latex_block: str, alt: str = "") -> int:
        idx = len(self.items)
        self.items.append((kind, latex_block, alt))
        return idx

    def compile_all(self) -> None:
        if not self.items:
            return

        # Clean preamble: strip geometry/hyperref page margins, load standalone-compatible packages
        cleaned_lines: List[str] = []
        skip_prefixes = ("\\documentclass", "\\setlength{\\parindent}", "\\setlength{\\parskip}")
        for line in self.preamble.splitlines():
            st = line.strip()
            if st.startswith(skip_prefixes):
                continue
            # Remove geometry and page-border commands because standalone handles page dimensions
            if re.match(r"\\usepackage(?:\[[^\]]*\])?\{geometry\}", st):
                continue
            if st.startswith(("\\enablePageBorder", "\\setBookletHeaderFooter", "\\setBookletMeta", "\\setSectionTab")):
                continue
            cleaned_lines.append(line)
        clean_preamble = "\n".join(cleaned_lines)

        doc_parts = [
            "\\documentclass[multi=onblock,border=3pt]{standalone}",
            clean_preamble,
            "\\newenvironment{onblock}{}{}",
            "\\begin{document}",
        ]
        for kind, code, _alt in self.items:
            if kind == "diagram_card":
                doc_parts.append(f"\\begin{{onblock}}\n\\begin{{minipage}}{{17.0cm}}\n{code}\n\\end{{minipage}}\n\\end{{onblock}}")
            elif kind == "tikz":
                doc_parts.append(f"\\begin{{onblock}}\n\\begin{{latin}}\\centering\n{code}\n\\end{{latin}}\n\\end{{onblock}}")
            elif kind == "display_math":
                doc_parts.append(f"\\begin{{onblock}}\n\\begin{{latin}}$\\displaystyle {code}$\\end{{latin}}\n\\end{{onblock}}")
            elif kind == "align_block":
                doc_parts.append(f"\\begin{{onblock}}\n\\begin{{minipage}}{{16.6cm}}\n\\begin{{latin}}\n{code}\n\\end{{latin}}\n\\end{{minipage}}\n\\end{{onblock}}")
            elif kind == "inline_math":
                doc_parts.append(f"\\begin{{onblock}}\n\\begin{{latin}}${code}$\\end{{latin}}\n\\end{{onblock}}")
            elif kind == "inline_tikz":
                doc_parts.append(f"\\begin{{onblock}}\n\\begin{{latin}}{code}\\end{{latin}}\n\\end{{onblock}}")
        doc_parts.append("\\end{document}\n")
        batch_tex = "\n".join(doc_parts)

        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            batch_file = tmp_path / "onenote_batch.tex"
            batch_file.write_text(batch_tex, encoding="utf-8")

            env = dict(os.environ)
            plugin_res = Path(__file__).resolve().parent
            tex_roots = [
                str(self.tex_dir),
                str(self.tex_dir.parent),
                str(self.tex_dir.parent / "core"),
                str(plugin_res),
                str(plugin_res / "core"),
                ".",
            ]
            env["TEXINPUTS"] = os.pathsep.join(dict.fromkeys(tex_roots)) + os.pathsep

            cmd = [
                "xelatex",
                "-interaction=nonstopmode",
                "-file-line-error",
                f"-output-directory={tmp_path}",
                str(batch_file),
            ]
            res = subprocess.run(cmd, cwd=str(self.tex_dir), env=env, capture_output=True, text=True)
            pdf_file = tmp_path / "onenote_batch.pdf"
            if not pdf_file.exists():
                log_file = tmp_path / "onenote_batch.log"
                tail = log_file.read_text(encoding="utf-8", errors="ignore")[-2000:] if log_file.exists() else res.stderr
                raise RuntimeError(f"XeLaTeX batch compile failed:\n{tail}")

            subprocess.run(
                ["pdftoppm", "-r", str(self.dpi), "-png", str(pdf_file), str(tmp_path / "snip")],
                check=True,
                capture_output=True,
            )

            # Scale factor from 300 DPI down to ~109 CSS px/in so 11pt LaTeX matches 11.5-12pt HTML
            scale = (self.dpi / 300.0) * 2.75
            for idx, (kind, _code, alt) in enumerate(self.items, start=1):
                # pdftoppm zero-pads page numbers when total pages >= 10, so glob carefully
                matches = sorted(tmp_path.glob(f"snip-*{idx}.png"))
                exact = None
                for m in matches:
                    num = int(m.stem.split("-")[-1])
                    if num == idx:
                        exact = m
                        break
                if exact is None:
                    raise RuntimeError(f"Missing rendered PNG page {idx} from pdftoppm")

                b64, nat_w, nat_h = trim_and_encode_png(exact, pad=6 if kind != "inline_math" else 3)
                css_w = max(14, round(nat_w / scale))
                css_h = max(10, round(nat_h / scale))
                if css_w > self.max_width:
                    ratio = self.max_width / css_w
                    css_w = self.max_width
                    css_h = max(10, round(css_h * ratio))
                self.rendered.append((b64, css_w, css_h, alt))

    def img_tag(self, idx: int, inline: bool = False) -> str:
        b64, w, h, alt = self.rendered[idx]
        alt_esc = html.escape(alt or f"figure-{idx + 1}", quote=True)
        if inline:
            return (
                f'<img src="data:image/png;base64,{b64}" width="{w}" height="{h}" '
                f'alt="{alt_esc}" style="vertical-align: middle; max-width: 100%; height: auto; display: inline;" />'
            )
        return (
            f'<img src="data:image/png;base64,{b64}" width="{w}" '
            f'alt="{alt_esc}" style="max-width: 100%; height: auto; display: block; margin: 8px auto;" />'
        )


# ---------------------------------------------------------------------------
# Main LaTeX -> OneNote HTML AST Converter
# ---------------------------------------------------------------------------

class OneNoteConverter:
    def __init__(self, tex_path: Path, dpi: int = 300, width: int = 760):
        self.tex_path = tex_path.resolve()
        self.tex_dir = self.tex_path.parent
        raw = self.tex_path.read_text(encoding="utf-8")
        self.raw_no_comments = strip_tex_comments(raw)

        m_doc = re.search(r"\\begin\{document\}", self.raw_no_comments)
        m_end = re.search(r"\\end\{document\}", self.raw_no_comments)
        if not m_doc or not m_end:
            raise ValueError("Invalid LaTeX document: missing \\begin{document} or \\end{document}")

        self.preamble = self.raw_no_comments[:m_doc.start()]
        body_raw = self.raw_no_comments[m_doc.end():m_end.start()]
        inc_only: Optional[set] = None
        m_io = re.search(r"\\includeonly\{([^}]+)\}", self.preamble)
        if m_io:
            inc_only = {x.strip().removesuffix(".tex") for x in m_io.group(1).split(",") if x.strip()}
        self.body = resolve_inputs(body_raw, self.tex_dir, include_only=inc_only)

        self.renderer = SnippetRenderer(self.tex_dir, self.preamble, dpi=dpi, max_width=width - 44)
        self.width = width
        self.sec_num = 0
        self.subsec_num = 0
        self.subsub_num = 0
        self.eq_num = 0
        self.has_seen_section = False
        self.doc_title = "جزوهٔ مهندسی (OneNote)"
        self.stats = {
            "sections": 0, "diagrams": 0, "display_math": 0,
            "inline_math_png": 0, "boxes": 0, "tables": 0, "multicols": 0,
        }

    # --- OneNote-Safe Table & Card Builders ---

    def accent_box(self, accent: str, bg: str, border: str, title: Optional[str], title_bg: Optional[str], title_color: str, body_html: str) -> str:
        """Table-based callout with dedicated <td> accent bar (border-right on <table> breaks in OneNote)."""
        self.stats["boxes"] += 1
        title_row = ""
        if title:
            tbg = title_bg or bg
            title_row = (
                f'<tr><td colspan="2" style="background-color: {tbg}; color: {title_color}; '
                f'font-weight: bold; font-size: 10.5pt; padding: 7px 12px; '
                f'border: 1px solid {border}; border-bottom: 1px solid {border};">{title}</td></tr>'
            )
        return (
            f'<table width="100%" cellpadding="0" cellspacing="0" border="0" '
            f'style="border-collapse: collapse; margin-top: 8px; margin-bottom: 10px;">'
            f'{title_row}'
            f'<tr>'
            f'<td width="5" style="width: 5px; background-color: {accent}; padding: 0; font-size: 1px;">&nbsp;</td>'
            f'<td style="background-color: {bg}; border: 1px solid {border}; padding: 10px 14px; color: #1E293B; line-height: 1.7;">{body_html}</td>'
            f'</tr></table>'
        )

    def framed_card(self, border: str, title: Optional[str], title_bg: str, title_color: str, body_html: str, bg: str = "#FFFFFF") -> str:
        self.stats["boxes"] += 1
        title_row = ""
        if title:
            title_row = (
                f'<tr><td style="background-color: {title_bg}; color: {title_color}; font-weight: bold; '
                f'font-size: 10.5pt; padding: 8px 14px; border: 1px solid {border};">{title}</td></tr>'
            )
        return (
            f'<table width="100%" cellpadding="0" cellspacing="0" border="0" '
            f'style="border-collapse: collapse; margin-top: 10px; margin-bottom: 12px;">'
            f'{title_row}'
            f'<tr><td style="background-color: {bg}; border: 1px solid {border}; padding: 12px 14px; color: #1E293B; line-height: 1.7;">'
            f'{body_html}</td></tr></table>'
        )

    # --- Inline Math & Rich Text Conversion ---

    def _convert_simple_math(self, expr: str) -> str:
        s = expr.strip()
        # Protect \\cdot\text{m} -> \cdot \text{m} before stripping font wrappers
        s = re.sub(r"(\\cdot)\s*(\\text|\\mathrm)", r"\1 \2", s)
        for cmd, rep in LATEX_SYMBOLS.items():
            s = re.sub(re.escape(cmd) + r"(?![A-Za-z])", lambda _m, r=rep: r, s)

        # Handle \mathrm{...}, \text{...}, \mathbf{...}, \operatorname{...}
        def unwrap_font(pattern: str, wrap: str, txt: str) -> str:
            out = txt
            while True:
                m = re.search(pattern + r"\{", out)
                if not m:
                    return out
                inner, end = read_balanced(out, m.end() - 1)
                if wrap == "bold":
                    rep = f"<b>{html.escape(inner)}</b>"
                else:
                    rep = html.escape(inner)
                out = out[:m.start()] + rep + out[end:]

        s = unwrap_font(r"\\text", "plain", s)
        s = unwrap_font(r"\\mathrm", "plain", s)
        s = unwrap_font(r"\\operatorname", "plain", s)
        s = unwrap_font(r"\\mathbf", "bold", s)

        # Combining accents on single glyphs (\hat{\omega}, \dot{x}, \bar{x})
        for cmd, comb in [(r"\\hat", "&#770;"), (r"\\bar", "&#772;"), (r"\\dot", "&#775;"), (r"\\tilde", "&#771;")]:
            while True:
                m = re.search(cmd + r"\{", s)
                if not m:
                    break
                inner, end = read_balanced(s, m.end() - 1)
                s = s[:m.start()] + inner + comb + s[end:]

        # Convert unary vs binary minus before inserting <sup>/<sub> tags (avoid "10^ - 3")
        s = re.sub(r"(^|[{\^_(\[=<>&,+*/])\s*-\s*", r"\1&minus;", s)
        s = re.sub(r"\s*-\s*", " &minus; ", s)

        # Subscripts & superscripts with balanced braces, HTML entity (&pi;), or single token
        for sym, tag in [("_", "sub"), ("^", "sup")]:
            out = []
            i = 0
            while i < len(s):
                if s[i] == sym and i + 1 < len(s):
                    if s[i + 1] == "{":
                        inner, nxt = read_balanced(s, i + 1)
                        out.append(f"<{tag}>{self._escape_math_text(inner)}</{tag}>")
                        i = nxt
                        continue
                    m_ent = re.match(r"&(?:#\d+|#x[0-9A-Fa-f]+|[A-Za-z]+);", s[i + 1:])
                    if m_ent:
                        ent = m_ent.group(0)
                        out.append(f"<{tag}>{ent}</{tag}>")
                        i += 1 + len(ent)
                        continue
                    out.append(f"<{tag}>{html.escape(s[i + 1])}</{tag}>")
                    i += 2
                    continue
                out.append(s[i])
                i += 1
            s = "".join(out)

        s = s.replace("{", "").replace("}", "")
        s = s.replace(r"\%", "%").replace(r"\_", "_")
        return (
            '<span dir="ltr" style="unicode-bidi: isolate; font-family: \'Cambria Math\', \'Times New Roman\', Georgia, serif; '
            f'font-size: 10pt; color: #0F172A;">{s}</span>'
        )

    @staticmethod
    def _escape_math_text(txt: str) -> str:
        # Preserve already-inserted HTML tags/entities while escaping raw < or >
        return txt.replace("<", "&lt;").replace(">", "&gt;")

    def convert_inline(self, src: str) -> str:
        r"""Convert inline LaTeX + $math$ + \lr/\rl/\textbf/\texttt/\emph + punctuation."""
        out: List[str] = []
        i = 0
        n = len(src)
        while i < n:
            ch = src[i]

            # Inline math $...$
            if ch == "$":
                if i + 1 < n and src[i + 1] == "$":
                    # Handled as display math normally; fallback here
                    end = src.find("$$", i + 2)
                    if end == -1:
                        end = n
                    expr = src[i + 2:end]
                    idx = self.renderer.queue("display_math", expr, expr[:60])
                    self.stats["display_math"] += 1
                    out.append(f"__IMG_{idx}__")
                    i = end + 2
                    continue
                # Find closing unescaped $
                j = i + 1
                while j < n:
                    if src[j] == "\\":
                        j += 2
                        continue
                    if src[j] == "$":
                        break
                    j += 1
                expr = src[i + 1:j]
                if COMPLEX_INLINE_RE.search(expr):
                    idx = self.renderer.queue("inline_math", expr, expr[:60])
                    self.stats["inline_math_png"] += 1
                    out.append(
                        f'<span dir="ltr" style="unicode-bidi: isolate;">__INLINE_IMG_{idx}__</span>'
                    )
                else:
                    out.append(self._convert_simple_math(expr))
                i = j + 1
                continue

            if ch == "\\":
                if i + 1 < n and src[i + 1] == "\\":
                    # Optional [4pt] after \\
                    j = i + 2
                    if j < n and src[j] == "[":
                        k = src.find("]", j)
                        if k != -1:
                            j = k + 1
                    out.append("<br />\n")
                    i = j
                    continue
                if i + 1 < n and src[i + 1] in "%&_#${}":
                    out.append(html.escape(src[i + 1]))
                    i += 2
                    continue
                if i + 1 < n and src[i + 1] in ",;! ":
                    out.append("&nbsp;" if src[i + 1] == " " else "")
                    i += 2
                    continue

                m_cmd = re.match(r"\\([A-Za-z]+)\*?", src[i:])
                if m_cmd:
                    cmd = m_cmd.group(1)
                    pos = i + len(m_cmd.group(0))
                    # Spacing / trivial zero-arg commands
                    if cmd in ("smallskip", "medskip", "bigskip", "noindent", "centering", "raggedright",
                               "raggedleft", "par", "null", "vfill", "hfill", "hline", "toprule", "midrule",
                               "bottomrule", "footnotesize", "small", "normalsize", "large", "Large", "huge",
                               "bfseries", "sffamily", "ttfamily", "rmfamily", "mdseries", "itshape", "upshape",
                               "scshape", "slshape", "selectfont", "cardtitlefamily",
                               "clearpage", "newpage", "pagebreak"):
                        if cmd == "par":
                            out.append("<br />")
                        i = pos
                        continue
                    if cmd == "textbackslash":
                        out.append("\\")
                        i = pos
                        continue
                    if cmd in ("vspace", "hspace", "setlength", "fontsize", "linespread", "renewcommand", "providecommand", "useBookletTheme", "setBookletHeaderFooter", "setBookletMeta", "makeBookletCover", "setSectionTab", "makeBookletTOC", "makeBookletLOF", "tableofcontents", "listoffigures", "enableChapterNumbering", "includeonly", "hypertarget"):
                        for _ in range(5):
                            pos = skip_ws(src, pos)
                            if pos < n and src[pos] == "{":
                                _, pos = read_balanced(src, pos)
                            elif pos < n and src[pos] == "[":
                                _, pos = read_balanced(src, pos, "[", "]")
                            else:
                                break
                        i = pos
                        continue

                    pos_ws = skip_ws(src, pos)
                    if cmd == "tikz":
                        # Support \tikz[opts]{...} inline icons cleanly at 300 DPI
                        opt_part = ""
                        if pos_ws < n and src[pos_ws] == "[":
                            raw_opt, pos_ws = read_balanced(src, pos_ws, "[", "]")
                            opt_part = f"[{raw_opt}]"
                            pos_ws = skip_ws(src, pos_ws)
                        if pos_ws < n and src[pos_ws] == "{":
                            body_t, after_t = read_balanced(src, pos_ws)
                            code_t = f"\\tikz{opt_part}{{{body_t}}}"
                            idx = self.renderer.queue("inline_tikz", code_t, "inline tikz icon")
                            self.stats["inline_math_png"] += 1
                            out.append(f"__INLINE_IMG_{idx}__")
                            i = after_t
                            continue
                    if pos_ws < n and src[pos_ws] == "{":
                        arg, after = read_balanced(src, pos_ws)
                        if cmd in ("lr", "entcell"):
                            out.append(f'<span dir="ltr" style="unicode-bidi: isolate;">{self.convert_inline(arg)}</span>')
                            i = after
                            continue
                        if cmd == "rl":
                            out.append(f'<span dir="rtl" style="unicode-bidi: isolate;">{self.convert_inline(arg)}</span>')
                            i = after
                            continue
                        if cmd in ("textbf", "mathbf"):
                            out.append(f"<b>{self.convert_inline(arg)}</b>")
                            i = after
                            continue
                        if cmd in ("emph", "textit"):
                            out.append(f"<i>{self.convert_inline(arg)}</i>")
                            i = after
                            continue
                        if cmd in ("texttt", "code"):
                            code_txt = re.sub(r"\\textbackslash(?:\s+|\{\})?", "\\\\", arg)
                            out.append(
                                '<code dir="ltr" style="unicode-bidi: isolate; font-family: Consolas, \'DejaVu Sans Mono\', monospace; '
                                f'font-size: 10pt; background-color: #F1F5F9; padding: 1px 4px; color: #0F172A;">{html.escape(code_txt)}</code>'
                            )
                            i = after
                            continue
                        if cmd == "mbox":
                            out.append(f'<span style="white-space: nowrap;">{self.convert_inline(arg)}</span>')
                            i = after
                            continue
                        if cmd == "url":
                            u_esc = html.escape(arg, quote=True)
                            out.append(f'<a dir="ltr" href="{u_esc}" style="color: #0F766E; text-decoration: underline;">{html.escape(arg)}</a>')
                            i = after
                            continue
                        if cmd == "footnote":
                            out.append(f' <span style="font-size: 9pt; color: #475569;">[پاورقی: {self.convert_inline(arg)}]</span>')
                            i = after
                            continue
                        if cmd in ("ref", "eqref", "pageref"):
                            lbl = html.escape(arg)
                            out.append(f'<span dir="ltr" style="unicode-bidi: isolate; font-size: 9.5pt; color: #1D4ED8;">({lbl})</span>' if cmd == "eqref" else f'<span dir="ltr" style="unicode-bidi: isolate; color: #1D4ED8;">[{lbl}]</span>')
                            i = after
                            continue
                        if cmd == "caption":
                            out.append(f'<div style="text-align: center; font-size: 9.5pt; font-weight: bold; color: #334155; margin: 4px 0 8px 0;">{self.convert_inline(arg)}</div>')
                            i = after
                            continue
                        if cmd == "href":
                            pos2 = skip_ws(src, after)
                            if pos2 < n and src[pos2] == "{":
                                txt2, after2 = read_balanced(src, pos2)
                                u_esc = html.escape(arg, quote=True)
                                out.append(f'<a href="{u_esc}" style="color: #0F766E; text-decoration: underline;">{self.convert_inline(txt2)}</a>')
                                i = after2
                                continue
                        if cmd == "textcolor":
                            pos2 = skip_ws(src, after)
                            if pos2 < n and src[pos2] == "{":
                                txt2, after2 = read_balanced(src, pos2)
                                out.append(self.convert_inline(txt2))
                                i = after2
                                continue
                    i = pos
                    continue

            if ch == "~":
                out.append("&nbsp;")
                i += 1
                continue
            if ch in "{}":
                i += 1
                continue
            if src.startswith("---", i):
                out.append("&mdash;")
                i += 3
                continue
            if src.startswith("--", i):
                out.append("&ndash;")
                i += 2
                continue

            out.append(html.escape(ch))
            i += 1

        res = "".join(out)
        res = re.sub(r"\n{2,}", '<div style="margin-top: 6px;"></div>\n', res)
        return res

    # --- Block / Environment AST Parser ---

    def parse_blocks(self, src: str) -> str:
        out: List[str] = []
        buf: List[str] = []
        i = 0
        n = len(src)

        def flush_buf() -> None:
            txt = "".join(buf).strip()
            buf.clear()
            if not txt:
                return
            # Strip standalone \begin{center} wrappers? handled cleanly below
            html_chunk = self.convert_inline(txt).strip()
            if html_chunk:
                out.append(f'<div style="margin: 6px 0; line-height: 1.75;">{html_chunk}</div>')

        while i < n:
            # Explicit line break \\ (optionally followed by [4pt]) MUST precede \[ check
            if src.startswith(r"\\", i):
                buf.append(r"\\")
                j = i + 2
                if j < n and src[j] == "[":
                    end_opt = src.find("]", j)
                    if end_opt != -1:
                        buf.append(src[j:end_opt + 1])
                        j = end_opt + 1
                i = j
                continue

            # Display math \[ ... \]
            if src.startswith(r"\[", i):
                flush_buf()
                end = src.find(r"\]", i + 2)
                if end == -1:
                    end = n
                expr = src[i + 2:end].strip()
                expr = re.sub(r"\\label\{[^}]+\}", "", expr).strip()
                idx = self.renderer.queue("display_math", expr, expr[:60])
                self.stats["display_math"] += 1
                out.append(f'<div style="text-align: center; margin: 10px 0;">__IMG_{idx}__</div>')
                i = end + 2
                continue

            # Display math $$ ... $$
            if src.startswith("$$", i):
                flush_buf()
                end = src.find("$$", i + 2)
                if end == -1:
                    end = n
                expr = src[i + 2:end].strip()
                idx = self.renderer.queue("display_math", expr, expr[:60])
                self.stats["display_math"] += 1
                out.append(f'<div style="text-align: center; margin: 10px 0;">__IMG_{idx}__</div>')
                i = end + 2
                continue

            # Section / Subsection commands
            m_sec = re.match(r"\\(section|subsection|subsubsection)(\*)?\s*\{", src[i:])
            if m_sec:
                flush_buf()
                kind, star = m_sec.group(1), m_sec.group(2)
                title_raw, after = read_balanced(src, i + len(m_sec.group(0)) - 1)
                self.has_seen_section = True
                self.stats["sections"] += 1
                num_prefix = ""
                if not star:
                    if kind == "section":
                        self.sec_num += 1
                        self.subsec_num = 0
                        self.subsub_num = 0
                        num_prefix = to_persian_digits(str(self.sec_num)) + "&nbsp;&nbsp;"
                    elif kind == "subsection":
                        self.subsec_num += 1
                        self.subsub_num = 0
                        num_prefix = to_persian_digits(f"{self.sec_num}-{self.subsec_num}") + "&nbsp;&nbsp;"
                    else:
                        self.subsub_num += 1
                        num_prefix = to_persian_digits(f"{self.sec_num}-{self.subsec_num}-{self.subsub_num}") + "&nbsp;&nbsp;"
                title_html = self.convert_inline(title_raw)
                if kind == "section":
                    out.append(
                        f'<h2 style="color: #1D4ED8; font-size: 14.5pt; font-weight: bold; margin: 18px 0 8px 0; '
                        f'padding-bottom: 5px; border-bottom: 2px solid #3B82F6;">{num_prefix}{title_html}</h2>'
                    )
                elif kind == "subsection":
                    out.append(
                        f'<h3 style="color: #1E293B; font-size: 12.5pt; font-weight: bold; margin: 14px 0 6px 0; '
                        f'border-bottom: 1px solid #CBD5E1; padding-bottom: 3px;">{num_prefix}{title_html}</h3>'
                    )
                else:
                    out.append(
                        f'<h4 style="color: #334155; font-size: 10.5pt; font-weight: bold; margin: 10px 0 4px 0;">{num_prefix}{title_html}</h4>'
                    )
                i = after
                continue

            # Environments \begin{...}
            m_env = re.match(r"\\begin\{([A-Za-z0-9_*]+)\}", src[i:])
            if m_env:
                env_name = m_env.group(1)
                env_start = i + len(m_env.group(0))
                inner, after = find_matching_env_end(src, env_start, env_name)

                # Pass through \begin{latin}, \begin{center}, \begin{figure}, \begin{table}
                if env_name in ("latin", "center", "figure", "table"):
                    flush_buf()
                    body_ft = inner
                    if env_name in ("figure", "table") and body_ft.lstrip().startswith("["):
                        _, pos_ft = read_balanced(body_ft, skip_ws(body_ft, 0), "[", "]")
                        body_ft = body_ft[pos_ft:]
                    out.append(self.parse_blocks(body_ft))
                    i = after
                    continue

                if env_name in ("verbatim", "lstlisting"):
                    flush_buf()
                    code_body = inner
                    if env_name == "lstlisting" and code_body.lstrip().startswith("["):
                        _, pos_c = read_balanced(code_body, skip_ws(code_body, 0), "[", "]")
                        code_body = code_body[pos_c:]
                    out.append(
                        '<pre dir="ltr" style="unicode-bidi: isolate; font-family: Consolas, \'DejaVu Sans Mono\', monospace; '
                        'font-size: 9.5pt; line-height: 1.5; background-color: #F8FAFC; border: 1px solid #CBD5E1; '
                        f'padding: 10px 12px; margin: 8px 0; text-align: left; white-space: pre-wrap;">{html.escape(code_body.strip())}</pre>'
                    )
                    i = after
                    continue

                if env_name == "nomenclature":
                    flush_buf()
                    out.append(self._render_tabular("c r c", inner))
                    i = after
                    continue

                flush_buf()

                # Optional [opts] and mandatory {title} for card envs
                pos = 0
                opt_str = ""
                pos_ws = skip_ws(inner, pos)
                if pos_ws < len(inner) and inner[pos_ws] == "[":
                    opt_str, pos = read_balanced(inner, pos_ws, "[", "]")
                else:
                    pos = pos_ws

                if env_name in ("endiagramcard", "diagramcard", "ensubcard", "subcard"):
                    title_raw = ""
                    p2 = skip_ws(inner, pos)
                    if p2 < len(inner) and inner[p2] == "{":
                        title_raw, _ = read_balanced(inner, p2)
                    full_block = src[i:after]
                    idx = self.renderer.queue("diagram_card", full_block, title_raw)
                    self.stats["diagrams"] += 1
                    out.append(f'<div style="text-align: center; margin: 12px 0;">__IMG_{idx}__</div>')
                    i = after
                    continue

                if env_name == "kpistrip":
                    self.stats["boxes"] += 1
                    metrics: List[Tuple[str, str]] = []
                    p_k = pos
                    while p_k < len(inner):
                        m_km = re.search(r"\\kpimetric\s*\{", inner[p_k:])
                        if not m_km:
                            break
                        b_start = p_k + m_km.end() - 1
                        lbl_raw, next_p = read_balanced(inner, b_start)
                        next_p = skip_ws(inner, next_p)
                        val_raw = ""
                        if next_p < len(inner) and inner[next_p] == "{":
                            val_raw, next_p = read_balanced(inner, next_p)
                        metrics.append((self.convert_inline(lbl_raw), self.convert_inline(val_raw)))
                        p_k = next_p
                    if metrics:
                        w_pct = round(100 / len(metrics))
                        tds = [
                            f'<td width="{w_pct}%" align="center" valign="middle" '
                            f'style="width: {w_pct}%; padding: 8px 6px; border: 1px solid #93C5FD; background-color: #FFFFFF;">'
                            f'<div dir="rtl" style="font-size: 9pt; color: #475569; margin-bottom: 3px;">{lbl}</div>'
                            f'<div dir="ltr" style="font-size: 10pt; font-weight: bold; color: #1E293B;">{val}</div>'
                            f'</td>'
                            for lbl, val in metrics
                        ]
                        out.append(
                            '<table width="100%" cellpadding="0" cellspacing="4" border="0" '
                            'style="border-collapse: separate; background-color: #F8FAFC; border: 1px solid #94A3B8; margin: 8px 0;">'
                            f'<tr>{"".join(tds)}</tr></table>'
                        )
                    i = after
                    continue

                if env_name == "roadmap":
                    self.stats["boxes"] += 1
                    steps: List[Tuple[str, str]] = []
                    p_r = pos
                    while p_r < len(inner):
                        m_rs = re.search(r"\\roadmapstep\s*\{", inner[p_r:])
                        if not m_rs:
                            break
                        b_start = p_r + m_rs.end() - 1
                        num_raw, next_p = read_balanced(inner, b_start)
                        next_p = skip_ws(inner, next_p)
                        ttl_raw = ""
                        if next_p < len(inner) and inner[next_p] == "{":
                            ttl_raw, next_p = read_balanced(inner, next_p)
                        steps.append((self.convert_inline(num_raw), self.convert_inline(ttl_raw)))
                        p_r = next_p
                    if steps:
                        cells: List[str] = []
                        for s_idx, (num_h, ttl_h) in enumerate(steps):
                            if s_idx > 0:
                                cells.append('<td align="center" valign="middle" style="padding: 0 4px; color: #1D4ED8; font-weight: bold;">&larr;</td>')
                            cells.append(
                                '<td align="center" valign="middle" style="padding: 6px 10px; background-color: #EFF6FF; '
                                'border: 1px solid #60A5FA; font-size: 9.5pt; color: #1E293B;">'
                                f'<b style="color: #1D4ED8;">{num_h}</b>&nbsp;{ttl_h}</td>'
                            )
                        out.append(
                            '<table width="100%" cellpadding="0" cellspacing="0" border="0" '
                            'style="border-collapse: collapse; margin: 8px 0; border: 1px solid #CBD5E1; background-color: #FFFFFF;">'
                            f'<tr><td style="padding: 6px 8px;"><table width="100%" cellpadding="0" cellspacing="0" border="0" style="border-collapse: collapse;"><tr>{"".join(cells)}</tr></table></td></tr></table>'
                        )
                    i = after
                    continue

                if env_name == "tikzpicture":
                    full_block = src[i:after]
                    idx = self.renderer.queue("tikz", full_block, "TikZ Engineering Diagram")
                    self.stats["diagrams"] += 1
                    out.append(f'<div style="text-align: center; margin: 12px 0;">__IMG_{idx}__</div>')
                    i = after
                    continue

                if env_name == "equation*":
                    clean_eq = re.sub(r"\\label\{[^}]+\}", "", inner).strip()
                    idx = self.renderer.queue("display_math", clean_eq, clean_eq[:60])
                    self.stats["display_math"] += 1
                    out.append(f'<div style="text-align: center; margin: 10px 0;">__IMG_{idx}__</div>')
                    i = after
                    continue

                if env_name == "equation":
                    self.eq_num += 1
                    clean_eq = re.sub(r"\\label\{[^}]+\}", "", inner).strip()
                    idx = self.renderer.queue("display_math", clean_eq, f"({self.eq_num}) {clean_eq[:50]}")
                    self.stats["display_math"] += 1
                    num_fa = to_persian_digits(str(self.eq_num))
                    out.append(
                        f'<table width="100%" cellpadding="4" cellspacing="0" border="0" style="border-collapse: collapse; margin: 8px 0;">'
                        f'<tr>'
                        f'<td width="92%" align="center" valign="middle">__IMG_{idx}__</td>'
                        f'<td width="8%" align="left" valign="middle" style="color: #475569; font-size: 11pt;">({num_fa})</td>'
                        f'</tr></table>'
                    )
                    i = after
                    continue

                if env_name in ("align", "align*", "gather", "gather*"):
                    full_block = src[i:after]
                    if not env_name.endswith("*"):
                        # Pre-sync equation counter before rendering align
                        setc = f"\\setcounter{{equation}}{{{self.eq_num}}}\n"
                        lines = inner.split(r"\\")
                        for ln in lines:
                            if "\\nonumber" not in ln and "\\notag" not in ln and ln.strip():
                                self.eq_num += 1
                        full_block = setc + full_block
                    idx = self.renderer.queue("align_block", full_block, "Aligned Equations")
                    self.stats["display_math"] += 1
                    out.append(f'<div style="text-align: center; margin: 10px 0;">__IMG_{idx}__</div>')
                    i = after
                    continue

                if env_name == "tcolorbox":
                    body_t = inner[pos:]
                    out.append(self._render_generic_tcolorbox(opt_str, body_t))
                    i = after
                    continue

                if env_name == "engnote":
                    out.append(self.accent_box("#0F766E", "#F8FAFC", "#94A3B8", None, None, "#1E293B", self.parse_blocks(inner[pos:])))
                    i = after
                    continue
                if env_name == "visualbox":
                    out.append(self.accent_box("#0F766E", "#F0FDFA", "#14B8A6", "این شکل / نمودار چی می‌گه؟", "#F0FDFA", "#1E293B", self.parse_blocks(inner[pos:])))
                    i = after
                    continue
                if env_name == "insightbox":
                    out.append(self.accent_box("#B45309", "#FFFBEB", "#F59E0B", "نکتهٔ پنهان / ظرافت مهندسی", "#FFFBEB", "#1E293B", self.parse_blocks(inner[pos:])))
                    i = after
                    continue
                if env_name == "trapbox":
                    out.append(self.accent_box("#B91C1C", "#FEF2F2", "#EF4444", "تلهٔ مرگبار امتحانی / خطای رایج", "#FEF2F2", "#1E293B", self.parse_blocks(inner[pos:])))
                    i = after
                    continue
                if env_name == "erratanote":
                    out.append(self.accent_box("#B45309", "#FFFBEB", "#F59E0B", "تذکر اصلاحی روی جزوه استاد", "#FFFBEB", "#1E293B", self.parse_blocks(inner[pos:])))
                    i = after
                    continue
                if env_name == "examtrap":
                    out.append(self.accent_box("#B91C1C", "#FEF2F2", "#EF4444", "دام تستی و نکتهٔ پرتکرار کنکوری", "#FEF2F2", "#1E293B", self.parse_blocks(inner[pos:])))
                    i = after
                    continue
                if env_name == "shortcutbox":
                    out.append(self.accent_box("#15803D", "#F0FDFA", "#22C55E", "تکنیک حل سریع و چشمی", "#F0FDFA", "#1E293B", self.parse_blocks(inner[pos:])))
                    i = after
                    continue
                if env_name == "formulabox":
                    out.append(self.accent_box("#1D4ED8", "#F8FAFC", "#1D4ED8", "فرمول کلیدی", "#F8FAFC", "#1E293B", self.parse_blocks(inner[pos:])))
                    i = after
                    continue
                if env_name == "examplebox":
                    title_raw = "مثال حل‌شده"
                    p2 = skip_ws(inner, pos)
                    if p2 < len(inner) and inner[p2] == "{":
                        title_raw, pos = read_balanced(inner, p2)
                    parts = inner[pos:].split(r"\tcblower", 1)
                    body_html = self.parse_blocks(parts[0])
                    if len(parts) > 1:
                        body_html += (
                            '<div style="margin: 8px 0 4px 0; padding-top: 8px; border-top: 1px dashed #15803D; '
                            'font-weight: bold; color: #15803D;">حل تشریحی:</div>'
                            + self.parse_blocks(parts[1])
                        )
                    out.append(self.framed_card("#15803D", f"مثال: {self.convert_inline(title_raw)}", "#F0FDF4", "#15803D", body_html, bg="#FFFFFF"))
                    i = after
                    continue
                if env_name == "codeblock":
                    title_raw = "قطعه کد"
                    p2 = skip_ws(inner, pos)
                    if p2 < len(inner) and inner[p2] == "{":
                        title_raw, pos = read_balanced(inner, p2)
                    code_txt = html.escape(inner[pos:].strip("\r\n"))
                    code_html = (
                        f'<div style="font-weight: bold; color: #1E40AF; margin-bottom: 4px;">{self.convert_inline(title_raw)}</div>'
                        f'<pre dir="ltr" style="margin: 0; padding: 10px; background-color: #F8FAFC; border: 1px solid #CBD5E1; '
                        f'font-family: Consolas, monospace; font-size: 9pt; text-align: left; white-space: pre-wrap;"><code>{code_txt}</code></pre>'
                    )
                    out.append(self.accent_box("#1D4ED8", "#F8FAFC", "#3B82F6", "کد نمونه", "#EFF6FF", "#1E293B", code_html))
                    i = after
                    continue
                if env_name == "pseudocodebox":
                    title_raw = "الگوریتم"
                    p2 = skip_ws(inner, pos)
                    if p2 < len(inner) and inner[p2] == "{":
                        title_raw, pos = read_balanced(inner, p2)
                    step_rows: List[str] = []
                    body_pc = inner[pos:]
                    k_pc = 0
                    while k_pc < len(body_pc):
                        idx_as = body_pc.find(r"\algostep", k_pc)
                        if idx_as == -1:
                            break
                        cur_pc = skip_ws(body_pc, idx_as + len(r"\algostep"))
                        parsed_args: List[str] = []
                        ok = True
                        for _ in range(3):
                            cur_pc = skip_ws(body_pc, cur_pc)
                            if cur_pc < len(body_pc) and body_pc[cur_pc] == "{":
                                val, cur_pc = read_balanced(body_pc, cur_pc)
                                parsed_args.append(val)
                            else:
                                ok = False
                                break
                        if ok and len(parsed_args) == 3:
                            a1, a2, a3 = parsed_args
                            step_rows.append(
                                f'<tr><td style="border:1px solid #CBD5E1;padding:5px 8px;text-align:center;">{self.convert_inline(a1)}</td>'
                                f'<td dir="ltr" style="border:1px solid #CBD5E1;padding:5px 8px;text-align:left;font-family:Consolas,monospace;">{html.escape(a2)}</td>'
                                f'<td style="border:1px solid #CBD5E1;padding:5px 8px;text-align:right;">{self.convert_inline(a3)}</td></tr>'
                            )
                            k_pc = cur_pc
                        else:
                            k_pc = idx_as + len(r"\algostep")
                    tbl = (
                        '<table width="100%" cellpadding="0" cellspacing="0" border="0" style="border-collapse: collapse; margin: 6px 0;">'
                        '<tr><th style="border:1px solid #CBD5E1;padding:5px 8px;background:#E0E7FF;">گام</th>'
                        '<th style="border:1px solid #CBD5E1;padding:5px 8px;background:#E0E7FF;">دستور الگوریتم</th>'
                        '<th style="border:1px solid #CBD5E1;padding:5px 8px;background:#E0E7FF;">شرح فارسی</th></tr>'
                        + "".join(step_rows) + "</table>"
                    )
                    out.append(self.framed_card("#1D4ED8", f"شبه‌کد: {self.convert_inline(title_raw)}", "#EFF6FF", "#1E293B", tbl, bg="#FFFFFF"))
                    i = after
                    continue
                if env_name == "bentocard":
                    title_raw = "کارت خلاصه"
                    p2 = skip_ws(inner, pos)
                    if p2 < len(inner) and inner[p2] == "{":
                        title_raw, pos = read_balanced(inner, p2)
                    out.append(self.framed_card("#1B365D", self.convert_inline(title_raw), "#F8FAFC", "#1B365D", self.parse_blocks(inner[pos:]), bg="#FFFFFF"))
                    i = after
                    continue
                if env_name == "cheatsheetstrip":
                    out.append(self.accent_box("#1B365D", "#F8FAFC", "#1B365D", "مرجع سریع (Symbols / Assumptions / Remember)", "#F8FAFC", "#1E293B", self.parse_blocks(inner[pos:])))
                    i = after
                    continue
                if env_name == "erratabox":
                    out.append(self.accent_box("#6D28D9", "#F5F3FF", "#8B5CF6", "تذکر اصلاحی روی جزوه / منبع", "#F5F3FF", "#1E293B", self.parse_blocks(inner[pos:])))
                    i = after
                    continue
                if env_name == "resultbox":
                    out.append(self.framed_card("#15803D", "باکس نتایج نهایی", "#15803D", "#FFFFFF", self.parse_blocks(inner[pos:]), bg="#F0FDF4"))
                    i = after
                    continue

                if env_name == "examplecard":
                    title_raw = "مثال حل‌شده"
                    p2 = skip_ws(inner, pos)
                    if p2 < len(inner) and inner[p2] == "{":
                        title_raw, pos = read_balanced(inner, p2)
                    out.append(self.framed_card("#1D4ED8", self.convert_inline(title_raw), "#1D4ED8", "#FFFFFF", self.parse_blocks(inner[pos:]), bg="#FFFFFF"))
                    i = after
                    continue

                if env_name == "givenfindgrid":
                    parts = inner[pos:].split(r"\tcblower", 1)
                    given_html = self.parse_blocks(parts[0])
                    find_html = self.parse_blocks(parts[1]) if len(parts) > 1 else ""
                    out.append(
                        '<table width="100%" cellpadding="0" cellspacing="0" border="0" '
                        'style="border-collapse: collapse; margin: 8px 0; background-color: #F8FAFC;">'
                        '<tr>'
                        '<td width="50%" valign="top" style="width: 50%; padding: 10px 12px; border: 1px solid #94A3B8;">'
                        '<div style="font-weight: bold; color: #1E293B; margin-bottom: 6px;">داده‌ها (<span dir="ltr" style="unicode-bidi: isolate;">Given</span>):</div>'
                        f'{given_html}</td>'
                        '<td width="50%" valign="top" style="width: 50%; padding: 10px 12px; border: 1px solid #94A3B8;">'
                        '<div style="font-weight: bold; color: #1E293B; margin-bottom: 6px;">خواسته‌ها (<span dir="ltr" style="unicode-bidi: isolate;">Find</span>):</div>'
                        f'{find_html}</td>'
                        '</tr></table>'
                    )
                    i = after
                    continue

                if env_name == "multicols":
                    self.stats["multicols"] += 1
                    p2 = skip_ws(inner, pos)
                    ncols = 2
                    if p2 < len(inner) and inner[p2] == "{":
                        c_str, pos = read_balanced(inner, p2)
                        try:
                            ncols = max(1, int(c_str.strip()))
                        except ValueError:
                            ncols = 2
                    body_m = re.sub(r"(?:\\vfill|\\null)*\s*\\columnbreak", "__COLBREAK__", inner[pos:])
                    cols = body_m.split("__COLBREAK__")
                    if len(cols) > 1:
                        w_pct = round(100 / len(cols))
                        cells = []
                        for c_idx, c_tex in enumerate(cols):
                            b_left = "border-left: 1px dashed #CBD5E1; " if c_idx < len(cols) - 1 else ""
                            cells.append(
                                f'<td width="{w_pct}%" valign="top" style="width: {w_pct}%; padding: 6px 10px; {b_left}">'
                                f'{self.parse_blocks(c_tex)}</td>'
                            )
                        out.append(
                            '<table width="100%" cellpadding="0" cellspacing="0" border="0" '
                            'style="border-collapse: collapse; margin: 8px 0;">'
                            f'<tr>{"".join(cells)}</tr></table>'
                        )
                    else:
                        out.append(self.parse_blocks(inner[pos:]))
                    i = after
                    continue

                if env_name in ("itemize", "enumerate"):
                    out.append(self._render_list(inner[pos:], ordered=(env_name == "enumerate")))
                    i = after
                    continue

                if env_name in ("tabular", "tabularx"):
                    p2 = skip_ws(inner, pos)
                    if env_name == "tabularx" and p2 < len(inner) and inner[p2] == "{":
                        _, p2 = read_balanced(inner, p2)
                        p2 = skip_ws(inner, p2)
                    col_spec = ""
                    if p2 < len(inner) and inner[p2] == "{":
                        col_spec, pos = read_balanced(inner, p2)
                    out.append(self._render_tabular(col_spec, inner[pos:]))
                    i = after
                    continue

                # Generic unknown environment fallback: parse its interior
                out.append(self.parse_blocks(inner))
                i = after
                continue

            buf.append(src[i])
            i += 1

        flush_buf()
        return "\n".join(out)

    def _render_generic_tcolorbox(self, opts: str, body: str) -> str:
        # Check if this is the top Hero Banner (only match hero blue palettes, not grey code/note boxes)
        is_hero = (not self.has_seen_section) and ("primaryBlue" in opts or "lightBlue" in opts)
        title_m = re.search(r"title\s*=\s*\{", opts)
        title_html = None
        if title_m:
            raw_t, _ = read_balanced(opts, title_m.end() - 1)
            title_html = self.convert_inline(raw_t)

        if is_hero:
            dark_bg = "colback=primaryBlue" in opts
            hero_html = self._convert_hero_body(body, dark_bg=dark_bg)
            # Extract a sensible document <title> from the first non-empty rendered line
            hero_lines = re.sub(r"<(?:br\s*/?|/div|/p)>", "\n", hero_html)
            plain_hero = html.unescape(re.sub(r"<[^>]+>", "", hero_lines))
            for cand_line in plain_hero.splitlines():
                cand_line = cand_line.strip()
                if cand_line:
                    self.doc_title = cand_line[:90]
                    break
            if dark_bg:
                self.stats["boxes"] += 1
                return (
                    '<table width="100%" cellpadding="0" cellspacing="0" border="0" '
                    'style="border-collapse: collapse; margin-bottom: 14px;">'
                    '<tr><td style="background-color: #1D4ED8; color: #FFFFFF; padding: 14px 18px; '
                    'border-bottom: 4px solid #F59E0B;">'
                    f'{hero_html}'
                    '</td></tr></table>'
                )
            else:
                self.stats["boxes"] += 1
                return (
                    '<table width="100%" cellpadding="0" cellspacing="0" border="0" '
                    'style="border-collapse: collapse; margin-bottom: 14px;">'
                    '<tr>'
                    '<td width="6" style="width: 6px; background-color: #1D4ED8; padding: 0; font-size: 1px;">&nbsp;</td>'
                    '<td style="background-color: #EFF6FF; border: 1px solid #3B82F6; padding: 14px 18px; color: #1E293B;">'
                    f'{hero_html}'
                    '</td></tr></table>'
                )

        # Otherwise map known semantic colors or clean neutral card
        bg = "#F8FAFC" if "lightSlate" in opts else ("#FEF2F2" if "lightRed" in opts else "#FFFFFF")
        border = "#1D4ED8" if "primaryBlue" in opts else ("#EF4444" if "dangerRed" in opts or "softRed" in opts else "#94A3B8")
        tbg = "#EFF6FF" if "lightBlue" in opts else "#F1F5F9"
        return self.framed_card(border, title_html, tbg, "#1E293B", self.parse_blocks(body), bg=bg)

    def _convert_hero_body(self, body: str, dark_bg: bool) -> str:
        body_clean = re.sub(r"\\color\{[^}]+\}", "", body)
        html_b = self.parse_blocks(body_clean)
        if dark_bg:
            html_b = html_b.replace("color: #0F172A;", "color: #FFFFFF;").replace("color: #1E293B;", "color: #FFFFFF;")
        return html_b

    def _render_list(self, inner: str, ordered: bool) -> str:
        # Split top-level \item tokens (respecting nested list environments)
        items: List[str] = []
        depth = 0
        pos = 0
        n = len(inner)
        cur_start: Optional[int] = None
        while pos < n:
            m_b = re.match(r"\\begin\{(?:itemize|enumerate)\}", inner[pos:])
            if m_b:
                depth += 1
                pos += len(m_b.group(0))
                continue
            m_e = re.match(r"\\end\{(?:itemize|enumerate)\}", inner[pos:])
            if m_e:
                depth = max(0, depth - 1)
                pos += len(m_e.group(0))
                continue
            if depth == 0 and re.match(r"\\item\b", inner[pos:]):
                if cur_start is not None:
                    items.append(inner[cur_start:pos].strip())
                pos += 5
                if pos < n and inner[pos] == "[":
                    _, pos = read_balanced(inner, pos, "[", "]")
                cur_start = pos
                continue
            pos += 1
        if cur_start is not None:
            items.append(inner[cur_start:].strip())

        tag = "ol" if ordered else "ul"
        li_html = []
        for it in items:
            # Strip trailing \setlength lines left before first \item
            li_html.append(f'<li style="margin: 3px 0; line-height: 1.7;">{self.parse_blocks(it)}</li>')
        return f'<{tag} dir="rtl" style="margin: 4px 18px 6px 0;">\n' + "\n".join(li_html) + f"\n</{tag}>"

    def _render_tabular(self, col_spec: str, raw_rows: str) -> str:
        self.stats["tables"] += 1
        # Detect alignment per column letter (including tabularx X / centered Y)
        align_chars = [ch for ch in col_spec if ch in ("l", "c", "r", "p", "X", "Y")]
        # Split rows by \\ outside braces
        rows: List[str] = []
        buf: List[str] = []
        depth = 0
        i = 0
        while i < len(raw_rows):
            if raw_rows[i] == "{":
                depth += 1
                buf.append(raw_rows[i])
                i += 1
            elif raw_rows[i] == "}":
                depth = max(0, depth - 1)
                buf.append(raw_rows[i])
                i += 1
            elif depth == 0 and raw_rows.startswith(r"\\", i):
                rows.append("".join(buf))
                buf.clear()
                i += 2
                if i < len(raw_rows) and raw_rows[i] == "[":
                    _, i = read_balanced(raw_rows, i, "[", "]")
            else:
                buf.append(raw_rows[i])
                i += 1
        if "".join(buf).strip():
            rows.append("".join(buf))

        html_rows: List[str] = []
        seen_midrule = False
        header_done = False
        for r_idx, row in enumerate(rows):
            if r"\midrule" in row:
                seen_midrule = True
            clean_r = re.sub(r"\\(?:toprule|midrule|bottomrule|hline)\b", "", row).strip()
            if not clean_r:
                continue

            # Split cells by unescaped & outside braces
            cells: List[str] = []
            cbuf: List[str] = []
            cdepth = 0
            k = 0
            while k < len(clean_r):
                if clean_r[k] == "\\" and k + 1 < len(clean_r) and clean_r[k + 1] == "&":
                    cbuf.append(r"\&")
                    k += 2
                    continue
                if clean_r[k] == "{":
                    cdepth += 1
                elif clean_r[k] == "}":
                    cdepth = max(0, cdepth - 1)
                elif clean_r[k] == "&" and cdepth == 0:
                    cells.append("".join(cbuf).strip())
                    cbuf.clear()
                    k += 1
                    continue
                cbuf.append(clean_r[k])
                k += 1
            cells.append("".join(cbuf).strip())

            is_header = (r"\\tablehead" in row or r"\tablehead" in row) or (r_idx == 0) or (not header_done and not seen_midrule and len(html_rows) == 0)
            clean_r = re.sub(r"\\tablehead\b", "", clean_r).strip()
            header_done = True
            row_bg = "#E0E7FF" if is_header else ("#F8FAFC" if len(html_rows) % 2 == 1 else "#FFFFFF")
            td_tag = "th" if is_header else "td"
            tds: List[str] = []
            col_cursor = 0
            for cell in cells:
                colspan = 1
                m_mc = re.match(r"\\multicolumn\{(\d+)\}\{[^}]*\}\{", cell)
                if m_mc:
                    colspan = int(m_mc.group(1))
                    cell, _ = read_balanced(cell, len(m_mc.group(0)) - 1)
                al = "center"
                if col_cursor < len(align_chars):
                    c_ch = align_chars[col_cursor]
                    al = "left" if c_ch == "l" else ("right" if c_ch in ("r", "p", "X") else "center")
                col_cursor += colspan
                cs_attr = f' colspan="{colspan}"' if colspan > 1 else ""
                bold_css = "font-weight: bold; color: #1E293B; " if is_header else ""
                tds.append(
                    f'<{td_tag}{cs_attr} style="border: 1px solid #CBD5E1; padding: 7px 10px; '
                    f'text-align: {al}; background-color: {row_bg}; {bold_css}">{self.convert_inline(cell)}</{td_tag}>'
                )
            html_rows.append(f"<tr>{''.join(tds)}</tr>")

        return (
            '<table width="100%" cellpadding="0" cellspacing="0" border="0" '
            'style="border-collapse: collapse; margin: 10px 0; font-size: 10.5pt;">'
            f'{"".join(html_rows)}</table>'
        )

    # --- Full Build Pipeline ---

    def build_html(self) -> str:
        # Pass 1: parse body AST & queue every diagram + equation + complex inline math
        skeleton = self.parse_blocks(self.body)

        # Pass 2: ONE XeLaTeX standalone batch + 300 DPI pdftoppm + pure-Python trim
        self.renderer.compile_all()

        # Pass 3: substitute exact <img> tags
        html_body = re.sub(
            r"__IMG_(\d+)__",
            lambda m: self.renderer.img_tag(int(m.group(1)), inline=False),
            skeleton,
        )
        html_body = re.sub(
            r"__INLINE_IMG_(\d+)__",
            lambda m: self.renderer.img_tag(int(m.group(1)), inline=True),
            html_body,
        )

        # Wrap whole document in an RTL centered table (so copying the body into OneNote preserves RTL & width)
        return f"""<!DOCTYPE html>
<html lang="fa" dir="rtl">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>{html.escape(self.doc_title)}</title>
</head>
<body dir="rtl" style="margin: 0; padding: 16px; background-color: #F1F5F9; font-family: 'Vazir', 'Vazirmatn', Tahoma, sans-serif; font-size: 10pt; line-height: 1.7; color: #1E293B; text-align: right;">
<table width="{self.width}" align="center" cellpadding="0" cellspacing="0" border="0" style="width: {self.width}px; border-collapse: collapse; margin: 0 auto; background-color: #FFFFFF; border: 1px solid #CBD5E1;">
<tr>
<td dir="rtl" style="padding: 20px 24px; font-family: 'Vazir', 'Vazirmatn', Tahoma, sans-serif; font-size: 10pt; line-height: 1.7; color: #1E293B; text-align: right;">
{html_body}
</td>
</tr>
</table>
</body>
</html>
"""

    def build_web_html(self) -> str:
        """Build interactive standalone HTML5 reader with sidebar TOC and light/dark toggle (--web)."""
        skeleton = self.parse_blocks(self.body)
        self.renderer.compile_all()
        html_body = re.sub(
            r"__IMG_(\d+)__",
            lambda m: self.renderer.img_tag(int(m.group(1)), inline=False),
            skeleton,
        )
        html_body = re.sub(
            r"__INLINE_IMG_(\d+)__",
            lambda m: self.renderer.img_tag(int(m.group(1)), inline=True),
            html_body,
        )
        toc_items: List[str] = []
        sec_idx = 0

        def _add_anchor(m: re.Match) -> str:
            nonlocal sec_idx
            sec_idx += 1
            tag, attrs, inner = m.group(1), m.group(2), m.group(3)
            sid = f"sec-{sec_idx}"
            label = re.sub(r"<[^>]+>", "", inner).strip()
            indent = "0.8rem" if tag == "h3" else "0"
            toc_items.append(f'<a href="#{sid}" style="padding-right:{indent}">{html.escape(label)}</a>')
            return f'<{tag} id="{sid}"{attrs}>{inner}</{tag}>'

        anchored_body = re.sub(r"<(h[23])([^>]*)>(.*?)</\1>", _add_anchor, html_body, flags=re.DOTALL)
        toc_html = "\n".join(toc_items) if toc_items else '<span style="opacity:.7">بدون سرفصل</span>'
        return f"""<!DOCTYPE html>
<html lang="fa" dir="rtl" data-theme="light">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>{html.escape(self.doc_title)}</title>
<style>
  :root {{ --bg:#F1F5F9; --card:#FFFFFF; --fg:#1E293B; --border:#CBD5E1; --accent:#1D4ED8; }}
  [data-theme="dark"] {{ --bg:#0F172A; --card:#1E293B; --fg:#E2E8F0; --border:#334155; --accent:#60A5FA; }}
  body {{ margin:0; font-family:'Vazir','Vazirmatn',Tahoma,sans-serif; background:var(--bg); color:var(--fg); line-height:1.75; }}
  .layout {{ display:grid; grid-template-columns:250px minmax(0,820px); gap:20px; max-width:1120px; margin:0 auto; padding:20px; }}
  .sidebar {{ position:sticky; top:16px; align-self:start; background:var(--card); border:1px solid var(--border); border-radius:10px; padding:14px; max-height:90vh; overflow:auto; }}
  .sidebar h3 {{ margin:0 0 10px 0; font-size:11pt; color:var(--accent); }}
  .sidebar a {{ display:block; color:var(--fg); text-decoration:none; padding:4px 0; font-size:9.5pt; border-bottom:1px dashed var(--border); }}
  .sidebar a:hover {{ color:var(--accent); }}
  .content {{ background:var(--card); border:1px solid var(--border); border-radius:10px; padding:24px 28px; }}
  .theme-btn {{ width:100%; margin-bottom:10px; padding:6px 10px; border:1px solid var(--border); border-radius:6px; background:var(--bg); color:var(--fg); cursor:pointer; font-family:inherit; }}
  @media (max-width:860px) {{ .layout {{ grid-template-columns:1fr; }} .sidebar {{ position:static; max-height:none; }} }}
</style>
</head>
<body>
<div class="layout">
  <aside class="sidebar">
    <button class="theme-btn" onclick="var r=document.documentElement; r.dataset.theme=r.dataset.theme==='dark'?'light':'dark';">تغییر حالت شب / روز</button>
    <h3>فهرست مطالب</h3>
    {toc_html}
  </aside>
  <main class="content">
    {anchored_body}
  </main>
</div>
</body>
</html>
"""


def main() -> int:
    parser = argparse.ArgumentParser(description="Convert LaTeX/TikZ booklet (main.tex) to OneNote-safe HTML5 or interactive Web HTML (--web).")
    parser.add_argument("input_tex", nargs="?", default="main.tex", help="Path to main.tex (default: main.tex)")
    parser.add_argument("-o", "--output", default=None, help="Output HTML path (default: out/<Topic>_OneNote.html or out/<Topic>_Web.html)")
    parser.add_argument("--dpi", type=int, default=300, help="Raster DPI for diagrams and equations (default: 300)")
    parser.add_argument("--width", type=int, default=760, help="HTML container width in px (default: 760)")
    parser.add_argument("--web", action="store_true", help="Emit lightweight interactive browser HTML5 reader with sidebar TOC and dark/light mode")
    args = parser.parse_args()

    tex_path = Path(args.input_tex).resolve()
    if not tex_path.exists():
        print(f"Error: input file not found: {tex_path}", file=sys.stderr)
        return 1

    suffix = "Web" if args.web else "OneNote"
    out_path = Path(args.output) if args.output else (tex_path.parent / "out" / f"{tex_path.stem}_{suffix}.html")
    out_path.parent.mkdir(parents=True, exist_ok=True)

    conv = OneNoteConverter(tex_path, dpi=args.dpi, width=args.width)
    doc = conv.build_web_html() if args.web else conv.build_html()
    out_path.write_text(doc, encoding="utf-8")

    print(
        f"Generated {suffix} HTML: {out_path} ({out_path.stat().st_size} bytes) | "
        f"sections={conv.stats['sections']} diagrams={conv.stats['diagrams']} "
        f"display_math={conv.stats['display_math']} inline_math_png={conv.stats['inline_math_png']} "
        f"boxes={conv.stats['boxes']} tables={conv.stats['tables']} multicols={conv.stats['multicols']}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
