#!/usr/bin/env python3
"""Pre-flight Persian & BiDi TeX linter for latex-tikz-booklet."""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

SKIP_ENVS = {
    "latin",
    "tikzpicture",
    "axis",
    "codeblock",
    "lstlisting",
    "verbatim",
    "kpistrip",
    "nomenclature",
}

PSEUDO_CMD_RE = re.compile(r"\\[a-zA-Z@]+\*?(?:\[[^\]]*\])*")
SKIP_TOKEN_CMDS = {"lr", "entcell", "url", "href", "label", "ref", "eqref", "pageref", "input", "include", "includegraphics", "begin", "end", "color", "textcolor", "caption"}


def strip_comments(line: str) -> str:
    return re.sub(r"(?<!\\)%.*$", "", line)


def strip_cmd_with_args(text: str, cmds: set[str]) -> str:
    out = text
    for cmd in cmds:
        # Remove \cmd[...]{...} safely up to 1 level of nested braces
        out = re.sub(rf"\\{cmd}\*?(?:\[[^\]]*\])?\{{(?:[^{{}}]|\{{[^{{}}]*\}})*\}}", " ", out)
    return out


def strip_algostep_ltr_args(line: str) -> str:
    """Strip \\algostep{arg1}{arg2} using balanced brace matching while preserving arg3 (Persian explanation)."""
    idx = line.find(r"\algostep")
    if idx == -1:
        return line
    out: list[str] = []
    pos = 0
    while idx != -1:
        out.append(line[pos:idx])
        cur = idx + len(r"\algostep")
        skipped = 0
        while cur < len(line) and skipped < 2:
            while cur < len(line) and line[cur] in " \t":
                cur += 1
            if cur < len(line) and line[cur] == "{":
                depth = 1
                cur += 1
                while cur < len(line) and depth > 0:
                    if line[cur] == "\\":
                        cur += 2
                        continue
                    if line[cur] == "{":
                        depth += 1
                    elif line[cur] == "}":
                        depth -= 1
                    cur += 1
                skipped += 1
            else:
                break
        out.append(" ")
        pos = cur
        idx = line.find(r"\algostep", pos)
    out.append(line[pos:])
    return "".join(out)


def lint_file(tex_path: Path, resolve_children: bool = True) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []

    files: list[Path] = [tex_path]
    if resolve_children:
        raw = tex_path.read_text(encoding="utf-8")
        for m in re.finditer(r"\\(?:input|include)\{([^}]+)\}", raw):
            rel = m.group(1).strip()
            if Path(rel).name in ("styles", "styles.tex", "icons", "icons.tex"):
                continue
            cand = tex_path.parent / rel
            if not cand.exists() and not rel.endswith(".tex"):
                cand = tex_path.parent / f"{rel}.tex"
            if cand.exists() and cand not in files:
                files.append(cand)

    labels: dict[str, list[str]] = {}
    refs: list[tuple[str, str]] = []

    for fpath in files:
        lines = fpath.read_text(encoding="utf-8").splitlines()
        in_doc = False
        env_stack: list[str] = []
        rel_name = fpath.name

        for lineno, raw_line in enumerate(lines, 1):
            line = strip_comments(raw_line)
            if r"\begin{document}" in line:
                in_doc = True
                continue
            if r"\end{document}" in line:
                in_doc = False
                continue

            # Track labels and refs anywhere in document body
            for lm in re.finditer(r"\\label\{([^}]+)\}", line):
                lbl = lm.group(1).strip()
                labels.setdefault(lbl, []).append(f"{rel_name}:{lineno}")
            for rm in re.finditer(r"\\(?:eq|page)?ref\{([^}]+)\}", line):
                for key in rm.group(1).split(","):
                    key = key.strip()
                    if key and key != "LastPage":
                        refs.append((key, f"{rel_name}:{lineno}"))

            # Track environment nesting
            for em in re.finditer(r"\\(begin|end)\{([a-zA-Z0-9*]+)\}", line):
                kind, ename = em.group(1), em.group(2)
                if kind == "begin":
                    env_stack.append(ename)
                elif ename in env_stack:
                    while env_stack:
                        popped = env_stack.pop()
                        if popped == ename:
                            break

            if not in_doc:
                continue
            if any(e in SKIP_ENVS for e in env_stack):
                continue

            # 1. Arabic ي / ك instead of Persian ی / ک
            if "\u064a" in line or "\u0643" in line:
                warnings.append(f"[ARABIC-CHAR] {rel_name}:{lineno}: Arabic ي/ك found; replace with Persian ی/ک.")

            # 2. Strip inline/display math and safe LTR commands before scanning Persian prose
            prose = re.sub(r"\$\$.*?\$\$", " ", line)
            prose = re.sub(r"\$(?:\\.|[^$])+\$", " ", prose)
            prose = strip_algostep_ltr_args(prose)
            prose = strip_cmd_with_args(prose, SKIP_TOKEN_CMDS)
            prose = PSEUDO_CMD_RE.sub(" ", prose)

            has_persian = bool(re.search(r"[\u0600-\u06FF]", prose))
            if has_persian:
                # 3. Missing ZWNJ hints in common prefixes/suffixes
                if re.search(r"(?:^|\s)ن?می\s+[آ-ی]", prose):
                    warnings.append(f"[ZWNJ] {rel_name}:{lineno}: Possible missing half-space (ZWNJ) after 'می/نمی'.")
                if re.search(r"[\u0621-\u064A\u067E-\u06CC]\s+(?:ها|های|تر|ترین)(?:\s|$|[،.؛])", prose):
                    warnings.append(f"[ZWNJ] {rel_name}:{lineno}: Possible missing half-space (ZWNJ) before suffix (ها/های/تر/ترین).")

                # 4. Bare multi-letter Latin tokens mixed directly in Persian prose
                for wm in re.finditer(r"\b[A-Za-z][A-Za-z0-9_-]{1,}\b", prose):
                    tok = wm.group(0)
                    warnings.append(
                        f"[BARE-LATIN] {rel_name}:{lineno}: Bare Latin token '{tok}' inside Persian prose; wrap with \\lr{{{tok}}} or $...$."
                    )

    for lbl, locs in labels.items():
        if len(locs) > 1:
            errors.append(f"[DUP-LABEL] Duplicate \\label{{{lbl}}} at: {', '.join(locs)}")

    for key, loc in refs:
        if key not in labels:
            errors.append(f"[UNRESOLVED-REF] {loc}: \\ref{{{key}}} has no matching \\label{{{key}}}.")

    return errors, warnings


def main() -> int:
    parser = argparse.ArgumentParser(description="Pre-flight Persian, BiDi, ZWNJ, and label/ref linter for .tex booklets.")
    parser.add_argument("tex_file", help="Path to target .tex file")
    parser.add_argument("--no-include", action="store_true", help="Do not recurse into \\input/\\include files")
    parser.add_argument("--strict", action="store_true", help="Exit 1 if warnings OR errors are found")
    args = parser.parse_args()

    tex_path = Path(args.tex_file).resolve()
    if not tex_path.exists():
        print(f"[ERROR] File not found: {tex_path}", file=sys.stderr)
        return 1

    errors, warnings = lint_file(tex_path, resolve_children=not args.no_include)
    for w in warnings:
        print(w)
    for e in errors:
        print(e, file=sys.stderr)

    print(f"[lint_tex] {tex_path.name}: {len(errors)} error(s), {len(warnings)} warning(s)")
    if errors or (args.strict and warnings):
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
