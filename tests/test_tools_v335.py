#!/usr/bin/env python3
"""Unit tests for v3.3.5 CLI tools: tools/lint_tex.py and tools/check_prereqs.py."""

from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))

import lint_tex  # noqa: E402
import check_prereqs  # noqa: E402


class TestPreFlightTexLinter(unittest.TestCase):
    def test_catches_arabic_bare_latin_zwnj_dup_label_and_unresolved_ref(self) -> None:
        tex = (
            "\\documentclass{article}\n"
            "\\begin{document}\n"
            "این متن دارای حروف عربي است.\n"
            "این جمله می شود بدون نیم‌فاصله و با واژه PWM اینجا آمده.\n"
            "کتاب ها باید جدا نشوند.\n"
            "\\label{eq:one}\n"
            "\\label{eq:one}\n"
            "مطابق شکل~\\ref{fig:missing} داریم.\n"
            "این عبارت درست است: \\lr{PWM} و \\lr{n-t} و $v = v_0 + at$.\n"
            "\\end{document}\n"
        )
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "sample.tex"
            p.write_text(tex, encoding="utf-8")
            errors, warnings = lint_tex.lint_file(p, resolve_children=False)
        joined_err = "\n".join(errors)
        joined_warn = "\n".join(warnings)
        self.assertIn("[DUP-LABEL]", joined_err)
        self.assertIn("[UNRESOLVED-REF]", joined_err)
        self.assertIn("[ARABIC-CHAR]", joined_warn)
        self.assertIn("[ZWNJ]", joined_warn)
        self.assertIn("Bare Latin token 'PWM'", joined_warn)
        self.assertNotIn("n-t", joined_warn)

    def test_v336_nested_algostep_comma_refs_and_nemi_zwnj(self) -> None:
        tex = (
            "\\documentclass{article}\n"
            "\\begin{document}\n"
            "\\label{eq:one}\n"
            "\\label{eq:two}\n"
            "مطابق روابط~\\ref{eq:one,eq:two} این مقدار نمی شود صفر باشد.\n"
            "\\algostep{1}{s = {1, 2}}{استفاده از \\lr{Set}}\n"
            "\\end{document}\n"
        )
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "v336.tex"
            p.write_text(tex, encoding="utf-8")
            errors, warnings = lint_tex.lint_file(p, resolve_children=False)
        self.assertEqual(errors, [])
        joined_warn = "\n".join(warnings)
        self.assertIn("[ZWNJ]", joined_warn)
        self.assertNotIn("Bare Latin", joined_warn)

    def test_check_prereqs_module_loads_constants(self) -> None:
        self.assertGreaterEqual(len(check_prereqs.REQUIRED_TEX_PKGS), 8)
        self.assertIn("hycolor.sty", check_prereqs.REQUIRED_TEX_PKGS)


if __name__ == "__main__":
    unittest.main()
