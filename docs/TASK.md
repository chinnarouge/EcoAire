# EcoAIRE – Candidate Screening Task

**Project:** EcoAIRE (TIB) | Ref. 44/2026
**Deadline:** Thursday, 31 December 2026, 23:59 CET
**Submission:** Email to jennifer.dsouza@tib.eu (cc: Bewerbung@tib.eu)
**Subject line:** `EcoAIRE – Screening Task – Ref. 44/2026`
**Email body:** GitHub repository link only

---

## Objective

Develop a working interactive application that shows how **one scientific hypothesis** is interpreted, operationalized, and empirically investigated across **three publications on freshwater ecosystems**. Users must be able to explore differences in measurements, ecological contexts, and reported findings — and trace them back to their sources.

---

## Screening Criteria

1. **Ease of accessing and exploring** the hosted application
2. **Clarity and completeness** of the source code and README

---

## Phase 1: Hypothesis Selection

> Select one hypothesis from the Hi Knowledge Invasion Biology Hypothesis Network. Explore its accompanying expert-annotated Excel sheet, where available.

- [ ] Visit the Hi Knowledge Invasion Biology Hypothesis Network
- [ ] Review available hypotheses and their expert-annotated Excel sheets
- [ ] Select one hypothesis relevant to freshwater ecology
- [ ] Document the chosen hypothesis and reasoning for selection
- [ ] Download/save the accompanying Excel sheet (if available)
- [ ] Be prepared to explain the hypothesis (relevant for potential interview)

**Completion criteria:** One hypothesis selected, understood, and documented with source reference.

**Pending decisions:**
- Which hypothesis to select (depends on availability of freshwater publications and quality of Excel annotations)

---

## Phase 2: Publication Selection & HOCE Analysis

> Choose three freshwater studies that differ meaningfully in how the same hypothesis is interpreted, measured, or tested. Apply the four-part HOCE framework.

### 2a. Find and select three publications

- [ ] Search for freshwater ecology studies that test/investigate the chosen hypothesis
- [ ] Identify candidate publications that differ meaningfully in interpretation, measurement, or testing approach
- [ ] Select three publications with clear, distinct differences
- [ ] Obtain full-text access to all three publications
- [ ] Document full citation details for each publication

**Selection criteria from assignment:**
- All three must be freshwater studies
- They must differ meaningfully in how the hypothesis is interpreted, measured, or tested
- Relevant information must be identifiable in text, figures, or tables

### 2b. Apply the HOCE framework to each publication

For each of the three publications:

- [ ] **H — Hypothesis:** Extract what the study claims
- [ ] **O — Operationalization:** Identify how the hypothesis is tested, which variables or measures are used
- [ ] **C — Context:** Identify which ecological or experimental conditions matter
- [ ] **E — Evidence:** Determine whether evidence supports, contradicts, or is neutral with respect to the hypothesis

Per publication:
- [ ] Identify exact locations of relevant information (text sections, figures, tables) with precise references (page numbers, figure/table numbers, paragraph references)
- [ ] Extract or note relevant data points, measurements, and findings

**Completion criteria:** Three publications fully analyzed with HOCE framework. Each element traced to specific passages, figures, or tables in the source publications.

### 2c. Cross-publication comparison

- [ ] Identify how the three studies operationalize the hypothesis differently
- [ ] Distinguish differences in measurement from genuine differences in the meaning of the hypothesis
- [ ] Document key comparison points for the application

**Completion criteria:** Clear written comparison showing what differs between studies and why — measurement vs. meaning.

---

## Phase 3: Application Development

> Build an interactive application. Visualize and compare the three studies. Include meaningful interactions and links or precise references to the underlying passages, figures, or tables.

### 3a. Design

- [ ] Decide on technology stack (must be client-side only, deployable to GitHub Pages)
- [ ] Plan application layout and navigation
- [ ] Plan visualizations for comparing HOCE elements across studies
- [ ] Plan interactive features (filtering, expanding details, linking to sources, etc.)
- [ ] Plan how to present precise references/links to underlying passages, figures, or tables

### 3b. Implementation

- [ ] Set up project structure
- [ ] Implement data layer (extracted publication data as structured client-side data)
- [ ] Implement HOCE comparison views
- [ ] Implement interactive features
- [ ] Implement source reference links/citations
- [ ] Implement explanation of differences (measurement vs. meaning — Task 4 from assignment)

### 3c. Testing & Polish

- [ ] Test all interactive features in browser
- [ ] Verify all source references are correct and accessible
- [ ] Test on different screen sizes
- [ ] Ensure the application is easy to access and explore (screening criterion 1)

**Completion criteria:** Functional interactive application running locally that visualizes and compares three studies using the HOCE framework, with meaningful interactions and precise source references.

**Constraints from assignment:**
- Client-side interactivity only — no backend or server-side computation
- Must be hostable on GitHub Pages (static site)
- A separate empirical dataset is not required — extract relevant information from the publications
- Must include meaningful interactions
- Must include links or precise references to underlying passages, figures, or tables

**Pending decisions:**
- Technology stack (e.g., plain HTML/CSS/JS, or a framework like React/Vue/Svelte built to static)
- Visualization approach (charts, tables, side-by-side comparisons, etc.)

---

## Phase 4: Deployment & Repository

> Host on GitHub Pages. Provide a public GitHub repository with source code and clear README.

### 4a. GitHub repository setup

- [ ] Create public GitHub repository
- [ ] Push source code
- [ ] Include any extracted or processed material in the repository

### 4b. GitHub Pages deployment

- [ ] Configure GitHub Pages
- [ ] Deploy application
- [ ] Verify the public URL works and the application loads correctly

### 4c. README

The README must include:
- [ ] GitHub Pages URL of the hosted application
- [ ] Interface screenshots
- [ ] Publication references (full citations for the three publications)
- [ ] Any extracted or processed material (or reference to where it lives in the repo)
- [ ] Brief description of methodology (maximum one page)
- [ ] Disclosure of any AI-assisted tools used

**Completion criteria:** Public repository with working GitHub Pages deployment. README contains all required elements. Application accessible via public URL.

---

## Phase 5: Submission

- [ ] Final review of hosted application (accessibility, interactivity, completeness)
- [ ] Final review of README (all required elements present)
- [ ] Final review of source code (clarity, completeness)
- [ ] Send email to jennifer.dsouza@tib.eu (cc: Bewerbung@tib.eu)
  - Subject: `EcoAIRE – Screening Task – Ref. 44/2026`
  - Body: GitHub repository link only
- [ ] Verify email was sent before deadline (31 December 2026, 23:59 CET)

**Completion criteria:** Email sent with correct subject, recipients, and body before deadline.

---

## Important Notes & Constraints

- **No backend required.** Client-side only. Static site on GitHub Pages.
- **No separate empirical dataset required.** Extract information from the publications.
- **Methodology description in README:** Maximum one page.
- **AI disclosure required:** Any AI-assisted tools used must be disclosed in the README.
- **Interview preparation:** Be prepared to explain the chosen hypothesis and present the work. Presentation instructions communicated later.

---

## Open Questions & Ambiguities

1. **Hi Knowledge Hypothesis Network access:** The PDF references the "Hi Knowledge Invasion Biology Hypothesis Network" with a hyperlink. Need to verify the URL and explore what hypotheses and Excel sheets are available. The selection depends entirely on what is accessible there.

2. **"Meaningful interactions" — scope unclear:** The assignment asks for "meaningful interactions" but does not define a minimum or maximum. Need to decide what level of interactivity is appropriate without over-engineering.

3. **Source references — linking vs. citing:** The assignment says "links or precise references to the underlying passages, figures, or tables." For paywalled publications, direct deep-links to specific passages may not be possible. Precise textual references (e.g., "Section 3.2, Table 1, p. 7") may be the realistic approach. DOI links to the publication itself should be included at minimum.

4. **"Extracted or processed material" in repository:** Unclear whether this means raw data files, annotated excerpts, or the structured data used by the application. Likely means: include whatever intermediate data or extracted content was used to build the visualizations.

5. **Methodology description scope:** "Brief description of the methodology (maximum one page)" — unclear whether this refers to the methodology of the application development, the methodology of selecting/analyzing publications, or both. Likely both: how publications were selected and how data was extracted and presented.

6. **Excel sheet availability:** The assignment says "where available" for the expert-annotated Excel sheets. Some hypotheses may not have one. This affects which hypothesis is best to choose.

---

## Decisions Log

| Decision | Status | Notes |
|----------|--------|-------|
| Hypothesis selection | Pending | Depends on Phase 1 research |
| Three publications | Pending | Depends on hypothesis choice |
| Technology stack | Pending | Must be static/client-side |
| Visualization approach | Pending | Depends on data shape |
