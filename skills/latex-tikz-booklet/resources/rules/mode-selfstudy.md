# Mode: `mode=selfstudy` (Comprehensive Zero-Prerequisite Guide)

Activated when the user asks for a self-study / from-scratch explanation (also maps legacy `[MODE: DEEP]`).

1. **Preserve 100% of source content:** Keep all formulas, definitions, numbers, and examples from the source, while **visually or textually separating** added pedagogical explanations (`visualbox`, `insightbox`, `trapbox`, `erratabox`, `resultbox`, `examplecard`, `givenfindgrid`, `engnote`) from the professor's original claims.
2. **Chapter Compass (قطب‌نمای مهندسی فصل):** Place 3 fixed questions at the top of each chapter:
   - What problem does this chapter answer?
   - Why is it critical?
   - Real-world industrial application?
3. **7-Step Problem-Solving Workshop (`examplecard`):**
   1. Problem statement & schematic
   2. Prerequisite mini-lesson
   3. `givenfindgrid` Given & Required (`Find`) breakdown
   4. Horizontal `roadmap` (`\roadmapstep{num}{title}`) strip
   5. Step-by-step solution with **a dedicated separate schematic for each assumption/stage** (e.g., all 4 diode states)
   6. Golden takeaway discovered (`insightbox` / `resultbox`)
   7. Final summary & "When/Where used?"
4. **6-Part Figure Anatomy Box:** Placed beneath **key primary figures only** (components, interaction, plain-language intuition, hidden exam trap, scientific takeaway, how to read in exams). Do NOT repeat this box for trivial intermediate steps.
5. **Golden Exam Summary (*«جمع‌بندی طلایی و مرور سریع شب امتحان»*):** End with comparison tables and a problem-solving checklist.
6. **Optional `[MODE: QUIZ]` add-on:** Combinable with any mode to also emit `<Topic_Name>/out/flashcards.csv` (UTF-8 with BOM, `Front,Back,Tags` format for direct **Anki** import).
