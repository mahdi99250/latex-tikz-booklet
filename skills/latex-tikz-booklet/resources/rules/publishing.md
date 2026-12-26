# Domain Rules: Publishing Suite (Cover, PDF Navigation, Lists & Thumb Index)

Load this file when building formal multi-page booklets with a vector cover, PDF sidebar bookmarks, List of Figures, nomenclature table, or section thumb tabs.

## 1. Automated Vector Cover (`\makeBookletCover`)
Call right after `\begin{document}` (adapts automatically to `\useBookletTheme{arctic|void|coral|chrome|default}`):
```tex
\makeBookletCover{Course Title}{Session / Subtitle}{Instructor}{Mode Badge}{Stats Line}
```
- Example `Stats Line`: `۱۶ دیاگرام برداری | ۴ مثال حل‌شده | زمان مطالعه: ۳۰ دقیقه`
- Wraps a full A4 TikZ overlay inside `titlepage` with `\thispagestyle{empty}` and automatically suppresses `\enablePageBorder` and `\setSectionTab` on the cover page.
- Includes `assets/logo.png` (or `../assets/logo.png`) via `\IfFileExists` so compilation never fails if the logo is absent.

## 2. PDF Bookmarks & Metadata (`hyperref` + `bookmark`)
- `styles.tex` loads `hyperref` (`unicode=true, pdfborder={0 0 0}, colorlinks=true, linkcolor=primaryBlue, urlcolor=accentTeal`) and `bookmark` **before `xepersian`** (never move them after `xepersian`).
- Populate PDF metadata in the preamble using:
  `\setBookletMeta{Title}{Author}{Subject}`
- TOC, LOF, and `\ref{...}` / `\eqref{...}` links are automatically clickable without red boxes.

## 3. Front-Matter Lists & RTL Nomenclature
- `\makeBookletTOC`: Renders Persian Table of Contents (`فهرست مطالب`).
- `\makeBookletLOF`: Renders Persian List of Figures (`فهرست اشکال`) — recommended when a booklet has $\ge 5$ figures (`figure` environments with `\caption{...}\label{fig:...}`).
- `nomenclature`: 3-column RTL `tabularx` table (`نماد | شرح کمیت | واحد SI`) placed after TOC/LOF. Wrap pure Latin units in `\entcell{...}` or `\lr{...}`:
  ```tex
  \begin{nomenclature}
    $R_i$ & امپدانس ورودی (\lr{Input Impedance}) & \entcell{k\Omega} \\
    \hline
  \end{nomenclature}
  ```
- Always run 2+ `xelatex` passes (or `build.sh`) so TOC, LOF, bookmarks, and `LastPage` never show `??`.

## 4. Edge Thumb Index (`\setSectionTab`)
- Call `\setSectionTab{number}{short label}` (e.g., `\setSectionTab{1}{فصل ۱}`) at the start of each major section.
- Places a narrow vertical rounded pill along the outer left A4 margin, stepping downward by `2.2cm` per section index (clamped inside page bounds) and automatically hidden on the cover page.

## 5. Multi-Chapter Book Architecture, Code/Pseudocode & Tooling (v3.3.5)
- **Modular Chapters & `\includeonly`:** For 50–100+ page booklets, place `main.tex` at the topic folder root alongside `chapters/ch01.tex`, `chapters/ch02.tex`, ... loaded via `\include{chapters/ch01}`; during fast chapter-by-chapter editing, uncomment `\includeonly{chapters/ch02}` in the preamble so `xelatex` compiles only the active chapter (`tex_to_onenote.py` resolves both `\input` and `\include`).
- **Chapter-Based Figure/Table/Equation Numbering (`\enableChapterNumbering`):** Call `\enableChapterNumbering` in the preamble (after `amsmath` and `\input{styles}`) to switch simple numbering into book-style chapter/section numbering (`شکل ۲-۱`, `جدول ۲-۱`, `(۳-۴)`).
- **Footer "Back to TOC" Link:** `\makeBookletTOC` (and `\hypertarget{booklet:toc}{}`) pairs automatically with `\setBookletHeaderFooter` to render a clickable `↑ فهرست` jump link in the bottom-left footer corner.
- **Code Blocks & Bilingual Pseudocode (`codeblock`, `pseudocodebox`, `\algostep`):**
  - Use `\begin{codeblock}[language=Python]{عنوان کد} ... \end{codeblock}` (`listings`-powered LTR highlighting for Python, MATLAB, C, Verilog, etc. — safe copy-paste, never put verbatim `codeblock` inside `\lr{...}`).
  - Use `\begin{pseudocodebox}{عنوان الگوریتم}` with `\algostep{1}{if left <= right:}{بررسی شرط بازه}` rows for crisp LTR algorithm logic alongside right-aligned Persian explanations.
- **Pre-Flight Tooling & Web Export:**
  - `python tools/check_prereqs.py`: Verifies `xelatex`, `pdftoppm`, `Vazir`/`Calibri`/`Consolas`, and core TeX packages (`hycolor`, `bookmark`, `listings`, `pgfplots`, `tcolorbox`, `xepersian`) before compilation.
  - `python tools/lint_tex.py <Topic>.tex`: Pre-compile scan for bare English tokens in Persian prose, Arabic `ي`/`ك`, missing ZWNJ (`می `, ` ها`), mismatched digits, duplicate `\label`, and dangling `\ref`/`\eqref`.
  - `python skills/latex-tikz-booklet/resources/tex_to_onenote.py <Topic>.tex --web` (or `build.sh xelatex <Topic>.tex --web`): Emits a lightweight standalone interactive HTML5 web reader with sticky sidebar TOC and dark/light toggle (default `--html` remains strict zero-CSS/JS OneNote HTML5).
