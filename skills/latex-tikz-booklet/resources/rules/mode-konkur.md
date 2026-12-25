# Mode: `mode=konkur` (Konkoor Arshad / MSc Entrance Exam High-Yield Mode)

Activated when the user requests **Konkoor Arshad (کنکور ارشد)** preparation, exam summary, or rapid review (also maps legacy `[MODE: CHEATSHEET]`).

## Scope & Content Transformation
- **Explicitly allowed** to condense verbose prose, drop non-testable filler and lengthy proofs/derivations, and reorganize content into high-yield summaries, 2-column `multicols` (`\begin{multicols}{2}`) cheat sheets, comparison tables, and decision trees.
- **Must retain** all testable formulas, validity conditions, units, scaling/proportionality behaviors, and worked examples (compressed into fast exam-solving steps).

## 6 Structured Konkoor Components
1. **High-Yield Cheat Sheet (چکیده طلایی و فرمول‌های کلیدی):** Crisp bullets, boxed master formulas, and dimensional/unit shortcuts (e.g., $V / \mathrm{k}\Omega = \mathrm{mA}$).
2. **Speed Shortcuts & Mental-Math Rules (تکنیک‌های حل سریع و چشمی):** Fast inspection tricks (impedance reflection rule, Thevenin voltage-divider shortcut, symmetry shortcuts, limiting cases) inside `shortcutbox`.
3. **Classic Exam Traps & Red Flags (دام‌های تستی و نکات پرتکرار کنکوری):** Sign errors, neglected parallel resistances, loading effects, saturation vs. active boundary traps, and unit mismatches inside `examtrap`.
4. **Elimination & Sanity-Check Heuristics (تکنیک رد گزینه و کنترل سریع):** Quick boundary checks ($R_L \to 0$, $R_L \to \infty$, $\beta \to \infty$, $V_i \to \pm\infty$) for multiple-choice questions.
5. **Rapid Comparison Tables (جداول مقایسه سریع):** Side-by-side topology comparison (e.g., CE vs. CB vs. CC, diode models, bias types, gear/bearing families) with `↑` / `↓` / `≈ 1` visual indicators.
6. **4-Line Pre-Exam Checklist (چک‌لیست شب امتحان):** End every chapter/session with the 4 most critical mistakes to avoid under time pressure, plus `kpistrip` / `\kpimetric{label}{value}` for final numerical results.

## Mandatory Attribution & Accuracy Guardrail
- **Explicit source attribution:** Every tip, shortcut, trap, heuristic, or extra note added beyond the professor's original source MUST be explicitly tagged inline or with a label/badge using existing `styles.tex` styles (`shortcutbox`, `examtrap`, `engnote`, `badge ...`, `val label` — never invent undefined macros), e.g., `[نکته تستی تکمیلی]`, `[دام طراح]`, or `[میانبر حل سریع]`, so the reader can immediately separate original lecture content from supplementary exam guidance.
- **No unverified math:** Never invent, guess, or insert unsubstantiated formulas, rules of thumb, or numerical claims. Every added shortcut or approximation must be mathematically valid, state its exact validity conditions/assumptions, and never claim universal applicability when conditions apply.
