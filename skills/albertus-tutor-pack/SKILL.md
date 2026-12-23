---
name: albertus-tutor-pack
description: >
  Turn raw instructor slides (.pptx), exam outlines (.docx), and notes into complete
  mastery study packs: single-file offline responsive HTML practice exams matching exact
  instructor point weights, filterable flashcards, typed active recall, lecture-vs-primary
  timelines, weighted essay rubrics, Quizlet TSV, and 144-DPI verified printable PDFs.
---

# Albertus-Tutor-Pack - Slide & Outline to Mastery Practice Pack

Pairs with `aquinas` for deep active learning and exam mastery.

## 1. Extract Exact Course Ground Truth First

1. Parse every slide deck (`.pptx`), syllabus, and exam outline (`.docx`/`.pdf`).
2. Lock in the instructor's exact exam blueprint: point weights, section allocations, exact lecture-grouped terminology/dates, and high-yield distinctions.
3. If the exam outline lists topics missing from the provided slides, explicitly mark external supplements as supplements and cite primary authoritative sources (`CDC`, `NASA`, `OpenStax`, `LibreTexts`, `PubMed`).

## 2. Multi-Format Deliverables

Produce a cohesive, zero-dependency local study suite:
1. **Single-file offline responsive HTML app (`*-Practice.html`):**
   - Full timed/self-paced mock final matching the exact instructor section allocation.
   - Targeted topic drills with immediate per-item explanation + exact slide/date source citation.
   - Base each wrong choice on a mistake students really make, such as dividing instead of multiplying.
   - Filterable flashcards (`All`, `Priority`, `Marked for review`) with `localStorage` persistence.
   - Typed active-recall blank drills with smart normalization.
   - Require a unit in every numeric answer that has one.
   - Set the tolerance from the precision of the given values and state it beside the key.
   - Lecture timeline vs exact primary-source chronology toggle (never conflate class groupings with archival dates).
   - Weighted writing self-assessment checklist + model outlines + exportable `.txt` answer sheet.
   - Clean mobile (`390px`), desktop (`1280px`), and `@media print` layouts.
2. **Quizlet export (`*-Quizlet.txt`):** Tab-separated `Term\tDefinition` matching every card.
3. **Printable PDF (`*-Practice.pdf` / `*-Flashcards.pdf`):** Built programmatically (ReportLab/WeasyPrint) and verified visually at `144 DPI` (`pymupdf`) for zero clipping, zero orphan headings, and crisp diagrams.
