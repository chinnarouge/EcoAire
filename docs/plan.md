# EcoAIRE Implementation Plan

**Project:** EcoAIRE (TIB) | Ref. 44/2026
**Deadline:** 31 December 2026, 23:59 CET

For architecture details, see the Methodology section in the project README.

---

## Guiding Principles

1. **Scientific accuracy first.** Every claim traceable to a source. No invented data.
2. **Clarity over cleverness.** Simple, readable code that can be explained in an interview.
3. **Only what's needed.** No libraries, features, or files that don't directly serve the assignment.
4. **LLM-assisted, human-verified.** The pipeline uses LLM capabilities for extraction, but every output is validated against original publications.
5. **Small steps, reviewed.** Each stage completed and reviewed before moving to the next.
6. **Explainability.** The developer must be able to explain every decision.

---

## Project Overview

### Scientific objective

Demonstrate how three freshwater studies examine the **Enemy Release Hypothesis (ERH)** using different approaches:

| Study | Approach |
|-------|----------|
| Kvach & Stepien (2008) | Parasite diversity in invasive gobies in the Great Lakes |
| Lacerda et al. (2013) | Parasite effects on host condition in Cichla piquiti across Brazilian basins |
| Tierney et al. (2020) | Helminth survey and systematic review of invasive dace in Ireland |

### Target users

Researchers and evaluators at TIB with expertise in ecology and scientific information management. Scientifically literate audience valuing precision and traceability.

### Success criteria

- Pipeline extracts structured, source-referenced HOCE data from publications.
- Every extracted claim is verified against original publications.
- Hosted application loads immediately and is navigable without instructions.
- Cross-study comparison makes operationalization differences clear.
- README contains all required elements.
- Source code is clean, readable, and well-organized.

---

## Blockers and Dependencies

### Blockers

| # | Blocker | Resolution |
|---|---------|------------|
| 1 | ~~Tesseract OCR~~ — replaced by Claude vision for scanned PDFs | Resolved |
| 2 | **Kvach table data** — vision extraction improved accuracy; evaluation step verifies | Resolved |

### Dependencies

| Dependency | Status | Action |
|-----------|--------|--------|
| Python 3.x | Installed | None |
| PyMuPDF (fitz) 1.23.23 | Installed | None |
| anthropic (Python SDK) | Not checked | `pip install anthropic` |
| pydantic | Not checked | `pip install pydantic` |
| pyyaml | Not checked | `pip install pyyaml` |
| ~~Tesseract OCR~~ | Removed | Replaced by Claude vision API for scanned PDFs |

### Verified information

| Item | Status |
|------|--------|
| Hypothesis (ERH) selected from Hi-K network | Verified |
| Three publications identified and PDFs present | Verified |
| Bibliographic data for all three studies (including Kvach DOI) | Verified |
| Hi-K annotations for Kvach (row 86) and Lacerda (rows 182-184) | Verified |
| Tierney absent from Hi-K workbook (last search 2016) | Verified |
| Sub-hypothesis code system decoded from 248 entries | Verified |
| Cross-study comparison (5 differences, 4 types) | Verified |

### Unverified information

| Item | Risk | Mitigation |
|------|------|------------|
| Kvach page-level text accuracy (OCR) | Medium | Manual verification in Stage 3 |
| Sub-hypothesis code formal definitions | Low | Decoded from data patterns; noted as "inferred" |
| Lacerda eye flukes statistic (U=1656.5) | Low | Value exceeds theoretical max for Mann-Whitney with n=27; may be Wilcoxon W. Present as published with note. |

---

## Implementation Stages

### Stage 1: Pipeline setup and PDF extraction

1. ~~Install Tesseract OCR~~ (replaced by Claude vision).
2. Create `pipeline/` directory with `requirements.txt`.
3. Create `pipeline/config/` with YAML configuration files.
4. Implement `schemas.py` — Pydantic models for pipeline output.
5. Implement `extract_text.py` — two-stage extraction (native + OCR fallback) with multi-signal quality assessment.
6. Run extraction on all 3 PDFs.

**Acceptance:** Extracted text is readable for all pages. Quality flags identify table pages and OCR pages.

### Stage 2: HOCE extraction

1. Implement `prompts.py` — LLM prompt templates.
2. Implement `extract_hoce.py` — LLM-assisted extraction per study.
3. Run extraction. Validate against Pydantic schemas.

**Acceptance:** Draft HOCE JSON for all 3 studies, conforming to schema.

### Stage 3: Human verification

1. Review each study's extraction against the original paper.
2. Apply corrections. Verify all source references (page numbers, sections, tables).
3. Cross-check against original source publications.
4. Verify Hi-K annotations against the workbook.

**Acceptance:** All HOCE data verified and corrected. No unresolved references.

### Stage 4: Cross-study comparison

1. Implement `compare_studies.py`.
2. Apply the 5 differences from the refined classification (1 meaning, 2 scope, 1 measurement, 1 methodological).
3. Human verifies comparison output.

**Acceptance:** Comparison JSON verified. All `StudyValue` entries have source references.

### Stage 5: Data export and application skeleton

1. Implement `export_data.py` — verified JSON → `js/data.js`.
2. Create `index.html`, `css/styles.css`, `js/app.js` with hash-based navigation.

**Acceptance:** Skeleton loads and switches between 4 views.

### Stage 6: Application views

1. Overview — hypothesis definition, sub-hypotheses, three study cards.
2. Studies — HOCE expand/collapse with source references per study.
3. Comparison — HOCE matrix, measurement vs. meaning distinction.
4. About — methodology, references, AI disclosure.

**Acceptance:** All views render correct data with working interactions.

### Stage 7: Polish and testing

1. Visual polish: typography, spacing, color, responsive layout.
2. Test all interactions, source references, links.
3. Accessibility check (semantic HTML, keyboard, contrast).
4. Cross-browser testing (Chrome, Firefox).

**Acceptance:** Application ready for deployment.

### Stage 8: Deployment and submission

1. Create GitHub repository.
2. Configure GitHub Pages.
3. Write README (URL, screenshots, citations, methodology, AI disclosure).
4. Submit by email.

**Acceptance:** Submission complete before deadline.

---

## Functional Requirements

| # | View | What the user sees | What the user can do |
|---|------|--------------------|---------------------|
| F1 | **Overview** | ERH definition, sub-hypotheses, three study cards | Navigate to any study; understand hypothesis at a glance |
| F2 | **Studies** | Per-study HOCE breakdown with source references | Expand/collapse HOCE sections; view source refs; follow DOI links |
| F3 | **Comparison** | Side-by-side HOCE matrix (4 rows × 3 columns) | Click cells for detail; filter by difference type |
| F4 | **Comparison** | Measurement vs. meaning analysis | See which differences are operational vs. conceptual |
| F5 | **All views** | Source reference for every claim | Click to see page, section, table/figure; see attribution type |
| F6 | **Studies** | Hi-K expert annotations per study | See sub-hypothesis, verdict, comparison type per annotation |
| F7 | **About** | Methodology, citations, AI disclosure | Access DOI links, Hi-K network link |

---

## User Interface

### Four views

| View | Purpose |
|------|---------|
| **Overview** | Landing page. ERH defined, sub-hypotheses listed, three study cards. Entry point. |
| **Studies** | Three study sections with full HOCE breakdown. One study at a time in detail. |
| **Comparison** | Analytical core. HOCE comparison matrix, operationalization differences, measurement vs. meaning. |
| **About** | Methodology, citations, data extraction approach, AI disclosure. |

### Design principles

- **Typography-first.** Scientific content is textual; design must make text readable.
- **Study color coding.** Each study has a consistent color throughout the application.
- **Progressive disclosure.** Expandable sections — collapsed shows summary, expanded shows detail + source refs.
- **Information density.** Scientifically literate audience. No decorative elements.
- **Responsive.** Must work on desktop and tablet. Mobile should not break.

### Navigation

Hash-based (`#overview`, `#studies`, `#comparison`, `#about`). Top bar always visible. No routing library — `hashchange` listener.

---

## Testing

### Pipeline

- [ ] PDF extraction produces readable output for all three publications.
- [ ] HOCE extraction produces valid JSON conforming to schema.
- [ ] Export generates valid JavaScript importable by the application.

### Application

- [ ] All four views load and switch correctly.
- [ ] All HOCE sections expand and collapse.
- [ ] All source references display correct information.
- [ ] DOI links open correct publications.
- [ ] Comparison matrix renders correctly.
- [ ] Evidence badges show correct verdict per study.

### Scientific accuracy

- [ ] Every displayed claim matches its source reference.
- [ ] Attribution layers correctly applied and visually distinguished.
- [ ] Hi-K annotations match workbook data.
- [ ] Publication citations are complete and correct.

### Accessibility

- [ ] Semantic HTML. Keyboard-accessible interactions. WCAG AA contrast.

---

## Deployment

GitHub Pages serving from root of main branch. Source code IS the deployed application — no build step. Pipeline code included in repository for transparency but not needed at runtime.

### README checklist

- [ ] GitHub Pages URL
- [ ] Interface screenshots (2-4 key views)
- [ ] Full citations with DOIs for all three publications
- [ ] Pointer to `pipeline/output/` with explanation
- [ ] Methodology description (max one page)
- [ ] AI-assisted tools disclosure

---

## Risks

| Risk | Likelihood | Impact | Mitigation |
|------|-----------|--------|------------|
| ~~Tesseract OCR quality~~ | Resolved | — | Replaced by Claude vision; evaluation step verifies quote proximity |
| LLM hallucination in HOCE extraction | Medium | Medium | Human verification; audit provides ground truth |
| Deadline pressure (4 days remaining) | High | High | Prioritise core functionality; skip non-essential polish |
| Kvach page images large (5 MB PDF) | Low | Low | OCR runs once; results cached |
