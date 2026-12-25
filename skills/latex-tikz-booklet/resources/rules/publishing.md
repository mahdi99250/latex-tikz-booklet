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
