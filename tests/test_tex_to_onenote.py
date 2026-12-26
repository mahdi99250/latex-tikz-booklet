"""Lightweight smoke tests for tex_to_onenote.py using Python's built-in unittest."""

from __future__ import annotations

import base64
import struct
import sys
import tempfile
import unittest
import zlib
from pathlib import Path

RESOURCES_DIR = Path(__file__).resolve().parent.parent / "skills" / "latex-tikz-booklet" / "resources"
sys.path.insert(0, str(RESOURCES_DIR))

import tex_to_onenote as tto  # noqa: E402


def _make_tiny_png(path: Path, width: int = 8, height: int = 8) -> None:
    """Write a valid 8x8 RGB PNG with a white border and dark center pixel."""
    rows = bytearray()
    for y in range(height):
        rows.append(0)
        for x in range(width):
            if 2 <= x <= 5 and 2 <= y <= 5:
                rows.extend((29, 78, 216))  # primaryBlue square
            else:
                rows.extend((255, 255, 255))

    def chunk(ctype: bytes, payload: bytes) -> bytes:
        return struct.pack(">I", len(payload)) + ctype + payload + struct.pack(">I", zlib.crc32(ctype + payload) & 0xFFFFFFFF)

    ihdr = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    idat = zlib.compress(bytes(rows))
    path.write_bytes(b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) + chunk(b"IDAT", idat) + chunk(b"IEND", b""))


class TestTexToOneNoteHelpers(unittest.TestCase):
    def test_persian_digits_and_comments(self) -> None:
        self.assertEqual(tto.to_persian_digits("2-10"), "۲-۱۰")
        src = "text % comment\nkept \\% literal % real comment"
        stripped = tto.strip_tex_comments(src)
        self.assertEqual(stripped, "text \nkept \\% literal ")

    def test_balanced_braces_and_nested_env(self) -> None:
        sample = "{outer {inner} tail}rest"
        inner, nxt = tto.read_balanced(sample, 0)
        self.assertEqual(inner, "outer {inner} tail")
        self.assertEqual(sample[nxt:], "rest")

        nested = "A\\begin{itemize}\\item X\\end{itemize}B\\end{itemize}AFTER"
        body, after = tto.find_matching_env_end(nested, 0, "itemize")
        self.assertEqual(body, "A\\begin{itemize}\\item X\\end{itemize}B")
        self.assertEqual(nested[after:], "AFTER")

    def test_trim_and_encode_png_crops_white_margin(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            png_path = Path(tmp) / "tiny.png"
            _make_tiny_png(png_path, 12, 12)
            b64, w, h = tto.trim_and_encode_png(png_path, pad=1)
            raw = base64.b64decode(b64)
            self.assertTrue(raw.startswith(b"\x89PNG\r\n\x1a\n"))
            self.assertLess(w, 12)
            self.assertLess(h, 12)


class TestTexToOneNoteConverter(unittest.TestCase):
    def _make_converter(self, body: str, preamble: str = "") -> tto.OneNoteConverter:
        with tempfile.TemporaryDirectory() as tmp:
            tex_path = Path(tmp) / "sample.tex"
            tex_path.write_text(
                f"\\documentclass[11pt]{{article}}\n{preamble}\n\\begin{{document}}\n{body}\n\\end{{document}}\n",
                encoding="utf-8",
            )
            return tto.OneNoteConverter(tex_path)

    def test_simple_math_and_unary_minus(self) -> None:
        conv = self._make_converter("")
        html_exp = conv.convert_inline(r"مقیاس $10^{-3}$ و تفاضل $a - b$ و $\omega_n$ و $r_\pi$ و \textbackslash entcell")
        self.assertIn('dir="ltr"', html_exp)
        self.assertIn("unicode-bidi: isolate", html_exp)
        self.assertIn("10<sup>&minus;3</sup>", html_exp)
        self.assertIn("a &minus; b", html_exp)
        self.assertIn("&omega;<sub>n</sub>", html_exp)
        self.assertIn("r<sub>&pi;</sub>", html_exp)
        self.assertNotIn("r<sub>&amp;</sub>pi;", html_exp)
        self.assertNotIn("\\textbackslash", html_exp)
        self.assertIn("font-size: 10pt", html_exp)

    def test_v33_kpistrip_roadmap_and_ensubcard(self) -> None:
        body = (
            "\\begin{roadmap}\n"
            "\\roadmapstep{۱}{تحلیل DC}\n"
            "\\roadmapstep{۲}{استخراج $r_\\pi$}\n"
            "\\end{roadmap}\n"
            "\\begin{kpistrip}\n"
            "\\kpimetric{امپدانس ورودی $R_i$}{$2.42\\,\\mathrm{k}\\Omega$}\n"
            "\\kpimetric{بهرهٔ ولتاژ $A_v$}{$-126.5$}\n"
            "\\end{kpistrip}\n"
            "\\begin{ensubcard}{Icon Catalog}\n\\begin{tikzpicture}\\end{tikzpicture}\n\\end{ensubcard}\n"
        )
        conv = self._make_converter(body)
        skel = conv.parse_blocks(conv.body)
        self.assertIn("&larr;", skel)
        self.assertIn("r<sub>&pi;</sub>", skel)
        self.assertIn("امپدانس ورودی", skel)
        self.assertIn("2.42", skel)
        self.assertNotIn("Icon Catalog", skel)
        self.assertEqual(conv.stats["diagrams"], 1)
        self.assertEqual(len(conv.renderer.items), 1)
        self.assertEqual(conv.renderer.items[0][0], "diagram_card")

    def test_v333_verbatim_href_footnote_ref_and_nomenclature(self) -> None:
        body = (
            "\\makeBookletCover{Course}{Sub}{Inst}{MODE}{Stats}\n"
            "\\makeBookletTOC\n\\makeBookletLOF\n"
            "\\setSectionTab{1}{فصل ۱}\n"
            "مطابق شکل~\\ref{fig:1} و لینک \\href{https://example.com}{مستندات} ببینید\\footnote{توضیح پاورقی}.\n"
            "\\begin{nomenclature}\n"
            "$R_i$ & امپدانس ورودی & \\entcell{k\\Omega} \\\\\n"
            "\\end{nomenclature}\n"
            "\\begin{verbatim}\nx_1 = $a + b$\n\\end{verbatim}\n"
        )
        conv = self._make_converter(body, preamble="\\setBookletMeta{T}{A}{S}\n")
        html_out = conv.build_html()
        self.assertIn("[fig:1]", html_out)
        self.assertIn('href="https://example.com"', html_out)
        self.assertIn("[پاورقی: توضیح پاورقی]", html_out)
        self.assertIn("<pre dir=\"ltr\"", html_out)
        self.assertIn("x_1 = $a + b$", html_out)
        self.assertNotIn("makeBookletCover", html_out)
        self.assertNotIn("فصل ۱", html_out)

    def test_complex_and_display_math_queued(self) -> None:
        conv = self._make_converter(
            "رابطه $G(s) = \\frac{K}{\\tau s + 1}$ است.\n\\[ \\sigma_H = C_p \\sqrt{W_t} \\]\n"
        )
        skeleton = conv.parse_blocks(conv.body)
        self.assertEqual(conv.stats["inline_math_png"], 1)
        self.assertEqual(conv.stats["display_math"], 1)
        self.assertEqual(len(conv.renderer.items), 2)
        self.assertEqual(conv.renderer.items[0][0], "inline_math")
        self.assertEqual(conv.renderer.items[1][0], "display_math")
        self.assertIn("__INLINE_IMG_0__", skeleton)
        self.assertIn("__IMG_1__", skeleton)

    def test_rtl_persian_prose_entcell_and_tabularx(self) -> None:
        body = (
            "\\renewcommand{\\normalsize}{\\fontsize{11.5}{16}\\selectfont}\\normalsize\n"
            "\\section{تحلیل بار چرخدنده}\n"
            "نیروی مماسی (\\lr{Transmitted Load}) در جدول زیر آمده است.\n"
            "\\begin{tabularx}{\\linewidth}{|c|c|c|}\n"
            "\\tablehead نماد & نام کمیت & واحد \\\\\n"
            "\\hline\n"
            "$W_t$ & نیروی مماسی (\\lr{Transmitted Load}) & \\entcell{N / kN} \\\\\n"
            "\\hline\n"
            "\\end{tabularx}\n"
        )
        conv = self._make_converter(body, preamble="\\enablePageBorder\n")
        html_out = conv.build_html()
        self.assertNotIn("11.516", html_out)
        self.assertIn('dir="rtl"', html_out)
        self.assertIn('<span dir="ltr" style="unicode-bidi: isolate;">Transmitted Load</span>', html_out)
        self.assertIn('<span dir="ltr" style="unicode-bidi: isolate;">N / kN</span>', html_out)
        self.assertEqual(conv.stats["sections"], 1)
        self.assertEqual(conv.stats["tables"], 1)
        self.assertNotIn("<style", html_out.lower())
        self.assertNotIn("<script", html_out.lower())

    def test_callout_boxes_and_givenfindgrid_onenote_safe(self) -> None:
        body = (
            "\\useBookletTheme{arctic}\n"
            "\\begin{insightbox}\nنکتهٔ مهندسی بسیار مهم.\n\\end{insightbox}\n"
            "\\begin{examtrap}\nدام تستی کنکور ارشد.\n\\end{examtrap}\n"
            "\\begin{shortcutbox}\nقاعدهٔ انعکاس امپدانس.\n\\end{shortcutbox}\n"
            "\\begin{erratanote}\nتصحیح عدد جزوه استاد.\n\\end{erratanote}\n"
            "\\begin{givenfindgrid}\nسرعت $n = 1200$\n\\tcblower\nگشتاور $T$\n\\end{givenfindgrid}\n"
        )
        conv = self._make_converter(body, preamble="\\setBookletHeaderFooter{الکترونیک}{جلسه ۱}{استاد}\n")
        html_out = conv.build_html()
        self.assertIn("نکتهٔ پنهان / ظرافت مهندسی", html_out)
        self.assertIn("دام تستی و نکتهٔ پرتکرار کنکوری", html_out)
        self.assertIn("تکنیک حل سریع و چشمی", html_out)
        self.assertIn("تذکر اصلاحی روی جزوه استاد", html_out)
        self.assertIn('width="5"', html_out)
        self.assertNotIn("border-right", html_out)
        self.assertNotIn("arctic", html_out)
        self.assertIn("Given", html_out)
        self.assertIn("Find", html_out)

    def test_resolve_inputs_skips_styles_and_icons(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "sub.tex").write_text("Included text", encoding="utf-8")
            tex = "\\input{styles}\n\\input{../icons}\n\\input{sub}\n"
            resolved = tto.resolve_inputs(tex, root)
            self.assertEqual(resolved.strip(), "Included text")

    def test_v334_formulabox_and_examplebox_tcblower(self) -> None:
        body = (
            "\\begin{formulabox}[title={شتاب مماسی و قائم}]\n"
            "$a_t = \\ddot{s}$, $a_n = v^2 / \\rho$\n"
            "\\end{formulabox}\n"
            "\\begin{examplebox}{حرکت منحنی در دستگاه \\lr{n-t}}\n"
            "سرعت اولیه $v_0 = 10$ است.\n"
            "\\tcblower\n"
            "با انتخاب دستگاه \\lr{n-t} داریم $v = v_0 + a_t t$.\n"
            "\\end{examplebox}\n"
        )
        conv = self._make_converter(body)
        html_out = conv.build_html()
        self.assertIn("فرمول کلیدی", html_out)
        self.assertIn("مثال:", html_out)
        self.assertIn("حل تشریحی:", html_out)
        self.assertNotIn("\\tcblower", html_out)

    def test_v335_code_pseudocode_bento_and_web_mode(self) -> None:
        body = (
            "\\section{فصل آزمایشی}\n"
            "\\begin{bentocard}{کارت خلاصه}\n"
            "شتاب $a_t = \\ddot{s}$.\n"
            "\\end{bentocard}\n"
            "\\begin{codeblock}[language=Python]{اسکریپت نمونه}\n"
            "x = 42\n"
            "\\end{codeblock}\n"
            "\\begin{pseudocodebox}{الگوریتم نمونه}\n"
            "\\algostep{1}{return x}{خروجی نهایی}\n"
            "\\end{pseudocodebox}\n"
        )
        conv = self._make_converter(body)
        onenote_html = conv.build_html()
        self.assertIn("کارت خلاصه", onenote_html)
        self.assertIn("x = 42", onenote_html)
        self.assertIn("return x", onenote_html)
        self.assertNotIn("<style>", onenote_html)

        web_html = conv.build_web_html()
        self.assertIn("فهرست مطالب", web_html)
        self.assertIn("تغییر حالت شب / روز", web_html)
        self.assertIn('href="#sec-1"', web_html)

    def test_v336_percent_in_codeblock_nested_algostep_and_includeonly(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "ch01.tex").write_text("Chapter One Active", encoding="utf-8")
            (root / "ch02.tex").write_text("Chapter Two Skipped", encoding="utf-8")
            tex = (
                "\\documentclass{article}\n"
                "\\includeonly{ch01}\n"
                "\\begin{document}\n"
                "\\include{ch01}\n"
                "\\include{ch02}\n"
                "\\begin{codeblock}[language=Python]{Modulo}\n"
                "rem = 17 % 5 # keep modulo and comment\n"
                "\\end{codeblock}\n"
                "\\begin{pseudocodebox}{Nested Braces}\n"
                "\\algostep{1}{s = {1, 2}}{استفاده از \\lr{Set} در الگوریتم}\n"
                "\\end{pseudocodebox}\n"
                "\\end{document}\n"
            )
            p = root / "main.tex"
            p.write_text(tex, encoding="utf-8")
            conv = tto.OneNoteConverter(p)
            html_out = conv.build_html()
            self.assertIn("Chapter One Active", html_out)
            self.assertNotIn("Chapter Two Skipped", html_out)
            self.assertIn("17 % 5 # keep modulo", html_out)
            self.assertIn("s = {1, 2}", html_out)
            self.assertIn("Set", html_out)


if __name__ == "__main__":
    unittest.main()
