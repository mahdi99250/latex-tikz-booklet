#!/usr/bin/env python3
"""Cross-platform prerequisite checker for latex-tikz-booklet (Windows/MiKTeX, Linux, macOS)."""

from __future__ import annotations

import argparse
import os
import platform
import shutil
import subprocess
import sys
from pathlib import Path


REQUIRED_BINS = [
    ("xelatex", "XeLaTeX compiler", "MiKTeX (Windows) / texlive-xetex (Linux)"),
    ("pdftoppm", "PDF-to-PNG renderer (poppler)", "MiKTeX/poppler or `sudo apt install poppler-utils`"),
]

OPTIONAL_BINS = [
    ("lualatex", "LuaLaTeX compiler", "Optional alternative engine"),
    ("latexmk", "Latexmk build orchestrator", "Optional (build.sh auto-falls back to 2x xelatex)"),
    ("fc-list", "Fontconfig font enumerator", "Included with MiKTeX / fontconfig"),
    ("kpsewhich", "TeX package path resolver", "Included with MiKTeX / TeX Live"),
]

REQUIRED_TEX_PKGS = [
    "xepersian.sty",
    "tcolorbox.sty",
    "pgfplots.sty",
    "hycolor.sty",
    "bookmark.sty",
    "listings.sty",
    "eso-pic.sty",
    "fancyhdr.sty",
    "lastpage.sty",
    "tabularx.sty",
    "tikz-3dplot.sty",
]

FONT_GROUPS = [
    ("Persian body font", ["Vazir", "Vazirmatn"]),
    ("Latin sans font", ["Calibri", "Carlito", "DejaVu Sans"]),
    ("Monospace font", ["Consolas", "DejaVu Sans Mono"]),
]


def _run_quiet(cmd: list[str]) -> tuple[int, str]:
    try:
        proc = subprocess.run(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=15,
        )
        return proc.returncode, proc.stdout.strip()
    except Exception as exc:
        return 1, str(exc)


def main() -> int:
    parser = argparse.ArgumentParser(description="Check fonts, binaries, and LaTeX packages for latex-tikz-booklet.")
    parser.add_argument("--strict", action="store_true", help="Exit with code 1 if any required dependency is missing.")
    args = parser.parse_args()

    missing_required: list[str] = []
    warnings: list[str] = []
    sys_name = platform.system()
    print(f"[INFO] Platform: {sys_name} | Python {sys.version.split()[0]}")

    print("\n--- Binaries ---")
    for cmd, desc, hint in REQUIRED_BINS:
        found = shutil.which(cmd)
        if found:
            print(f"  [OK]      {cmd:12s} -> {found}")
        else:
            print(f"  [MISSING] {cmd:12s} ({desc}) | Install: {hint}")
            missing_required.append(cmd)

    for cmd, desc, hint in OPTIONAL_BINS:
        found = shutil.which(cmd)
        if found:
            print(f"  [OK]      {cmd:12s} -> {found}")
        else:
            print(f"  [WARN]    {cmd:12s} ({desc}) | {hint}")

    print("\n--- Fonts (fc-list) ---")
    if shutil.which("fc-list"):
        rc, out = _run_quiet(["fc-list", ":", "family"])
        families_lower = out.lower() if rc == 0 else ""
        for group_label, candidates in FONT_GROUPS:
            matched = [c for c in candidates if c.lower() in families_lower]
            if matched:
                print(f"  [OK]      {group_label:18s}: {', '.join(matched)}")
            else:
                print(f"  [WARN]    {group_label:18s}: none of {candidates} found via fc-list")
                warnings.append(group_label)
    else:
        print("  [WARN]    fc-list not found; skipping font enumeration.")

    print("\n--- TeX Packages (kpsewhich) ---")
    missing_pkgs: list[str] = []
    if shutil.which("kpsewhich"):
        for pkg in REQUIRED_TEX_PKGS:
            rc, out = _run_quiet(["kpsewhich", pkg])
            if rc == 0 and out:
                print(f"  [OK]      {pkg}")
            else:
                print(f"  [MISSING] {pkg}")
                missing_pkgs.append(pkg)
                missing_required.append(pkg)
    else:
        print("  [WARN]    kpsewhich not found; skipping LaTeX package checks.")

    if missing_pkgs and sys_name == "Windows":
        pkg_names = [p.removesuffix(".sty") for p in missing_pkgs]
        install_flags = " ".join(f"--install={name}" for name in pkg_names)
        print(f"\n[HINT] Install missing MiKTeX packages:\n  mpm {install_flags}")
    elif missing_pkgs:
        print("\n[HINT] Install missing TeX Live packages (Debian/Ubuntu):\n  sudo apt install texlive-xetex texlive-lang-arabic texlive-pictures texlive-latex-extra poppler-utils")

    if missing_required:
        print(f"\n[SUMMARY] {len(missing_required)} missing required item(s): {', '.join(missing_required)}")
        return 1 if args.strict else 0

    print("\n[OK] All required binaries and LaTeX packages are present.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
