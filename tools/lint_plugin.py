#!/usr/bin/env python3
"""Zero-dependency plugin health check for latex-tikz-booklet."""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RES = ROOT / "skills" / "latex-tikz-booklet" / "resources"


def check_tikzset_blank_lines(files: list[Path]) -> list[str]:
    errors: list[str] = []
    for path in files:
        depth = 0
        in_tikzset = False
        for lineno, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            stripped = line.strip()
            if in_tikzset and stripped == "":
                errors.append(f"Blank line inside \\tikzset in {path.relative_to(ROOT)}:{lineno}")
            if not in_tikzset and re.search(r"\\tikzset\s*\{", line):
                in_tikzset = True
                depth = 0
            if in_tikzset:
                # Count braces ignoring escaped braces \{ \}
                clean = re.sub(r"\\[{}]", "", line)
                # Strip % comments
                clean = re.sub(r"(?<!\\)%.*$", "", clean)
                depth += clean.count("{") - clean.count("}")
                if depth <= 0:
                    in_tikzset = False
                    depth = 0
    return errors


def check_duplicate_pics(icons_dir: Path) -> tuple[list[str], int]:
    seen: dict[str, str] = {}
    errors: list[str] = []
    pic_re = re.compile(r"^\s*([a-zA-Z0-9][a-zA-Z0-9 _-]*?)\s*/\.pic\s*=")
    for path in sorted(icons_dir.glob("*.tex")):
        for lineno, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            m = pic_re.match(line)
            if m:
                name = m.group(1).strip()
                if name in seen:
                    errors.append(f"Duplicate pic '{name}' in {path.name}:{lineno} (already in {seen[name]})")
                else:
                    seen[name] = path.name
    return errors, len(seen)


def check_balanced_latin(tex_files: list[Path]) -> list[str]:
    errors: list[str] = []
    for path in tex_files:
        text = path.read_text(encoding="utf-8")
        begins = len(re.findall(r"\\begin\{latin\}", text))
        ends = len(re.findall(r"\\end\{latin\}", text))
        if begins != ends:
            errors.append(
                f"Unbalanced latin environment in {path.relative_to(ROOT)}: "
                f"\\begin{{latin}}={begins}, \\end{{latin}}={ends}"
            )
    return errors


def check_version_sync() -> tuple[list[str], str]:
    errors: list[str] = []
    manifest = json.loads((ROOT / "plugin.json").read_text(encoding="utf-8"))
    ver = manifest.get("version", "")
    if not ver:
        return ["Missing version in plugin.json"], ""

    agent_rules = (RES / "AGENT_RULES.md").read_text(encoding="utf-8")
    skill_md = (ROOT / "skills" / "latex-tikz-booklet" / "SKILL.md").read_text(encoding="utf-8")
    builder_md = (ROOT / "agents" / "latex-tikz-builder.md").read_text(encoding="utf-8")
    readme_md = (ROOT / "README.md").read_text(encoding="utf-8")
    if f"v{ver}" not in agent_rules:
        errors.append(f"AGENT_RULES.md does not reference v{ver}")
    if f"v{ver}" not in skill_md:
        errors.append(f"SKILL.md does not reference v{ver}")
    if f"v{ver}" not in builder_md:
        errors.append(f"agents/latex-tikz-builder.md does not reference v{ver}")
    if f"v{ver}" not in readme_md:
        errors.append(f"README.md does not reference v{ver}")
    if b"\r\n" in (RES / "build.sh").read_bytes():
        errors.append("build.sh contains CRLF line endings (must be LF)")
    return errors, ver


def main() -> int:
    all_errors: list[str] = []

    tikz_files = [RES / "styles.tex", RES / "icons.tex", *sorted((RES / "icons").glob("*.tex"))]
    all_errors.extend(check_tikzset_blank_lines(tikz_files))

    dup_errs, pic_count = check_duplicate_pics(RES / "icons")
    all_errors.extend(dup_errs)

    tex_files = [*sorted((ROOT / "tests").glob("*.tex")), *sorted((RES / "diagrams").glob("*.tex"))]
    all_errors.extend(check_balanced_latin(tex_files))

    ver_errs, ver = check_version_sync()
    all_errors.extend(ver_errs)

    if all_errors:
        for err in all_errors:
            print(f"[FAIL] {err}", file=sys.stderr)
        return 1

    print(f"[OK] lint_plugin.py passed: v{ver}, {pic_count} unique icons, {len(tex_files)} TeX files checked.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
