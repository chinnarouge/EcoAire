# EcoAIRE

A static web application that explores how the **Enemy Release Hypothesis** (ERH) is interpreted, tested, and evidenced across three freshwater ecology papers. Built for TIB screening task Ref. 44/2026.

**Live app:** [https://chinnarouge.github.io/EcoAire/frontend/](https://chinnarouge.github.io/EcoAire/frontend/)

## What it does

Each paper is analyzed through the HOCE framework:

- **H** -- How the paper frames the ERH
- **O** -- What variables and design it uses to test it
- **C** -- Species, locations, timescales
- **E** -- Whether findings support, contradict, or are mixed on the hypothesis

The comparison view puts the three studies side by side across five dimensions derived from their HOCE data: how they interpret the hypothesis, which sub-hypotheses they test, how they measure parasitism, their methodological approach, and what taxonomic scope they cover.

HOCE claims include an attribution layer (extracted from text, author's own conclusion, Hi-K annotation, or our comparison) and are cited with page/section references and excerpts from the source PDFs.

### Screenshots

<p><strong>Overview</strong></p>
<img src="screenshots/image.png" width="700" alt="Overview page">

<p><strong>Studies</strong></p>
<img src="screenshots/image_2.png" width="700" alt="Studies page">

<p><strong>Comparison</strong></p>
<img src="screenshots/image_3.png" width="700" alt="Comparison page">

## Publications

1. **Kvach & Stepien (2008).** Metazoan Parasites of Introduced Round and Tubenose Gobies in the Great Lakes: Support for the "Enemy Release Hypothesis." *Journal of Great Lakes Research* 34, 23--35. DOI: [10.3394/0380-1330(2008)34[23:MPOIRA]2.0.CO;2](https://doi.org/10.3394/0380-1330(2008)34[23:MPOIRA]2.0.CO;2)

2. **Lacerda, A. C. F., Takemoto, R. M., Poulin, R. & Pavanelli, G. C. (2013).** Parasites of the fish *Cichla piquiti* (Cichlidae) in native and invaded Brazilian basins: release not from the enemy, but from its effects. *Parasitology Research* 112, 279--288. DOI: [10.1007/s00436-012-3135-z](https://doi.org/10.1007/s00436-012-3135-z)

3. **Tierney, P. A., Caffrey, J. M., Matthews, S. M., Costantini, E. & Holland, C. V. (2020).** Evidence for enemy release in invasive common dace *Leuciscus leuciscus* in Ireland: a helminth community survey and systematic review. *Journal of Helminthology* 94, e191, 1--10. DOI: [10.1017/S0022149X20000759](https://doi.org/10.1017/S0022149X20000759)

The ERH and its sub-hypotheses (HAI, ANI, P HA) were selected from the [Hi-K Invasion Biology Hypothesis Network](https://v2020.hi-knowledge.org/invasion-biology/).

## Running it

The frontend is plain HTML/CSS/JS with no build step. Just open `frontend/index.html` in a browser. The app reads from `frontend/js/data.js`, which is committed to the repo -- no API key needed to view the app.

### Re-running the pipeline

The pipeline runs locally because it calls the Claude API for two things: vision-based OCR for scanned PDFs, and structured interpretation of pre-extracted sections. These API calls cost tokens, so the pipeline caches results -- if you've already run it once, subsequent runs skip the API and load from disk in under a second.

```bash
# 1. Install Python dependencies (Python 3.9+)
pip install -r pipeline/requirements.txt

# 2. Set your API key
cp .env.example .env
# edit .env -- add your Anthropic API key (or Azure AI Foundry base URL)

# 3. Run the pipeline
python run_pipeline.py            # uses cached results when available
python run_pipeline.py --force    # re-runs everything from scratch (hits API)
```

The pipeline needs an API key because two steps call Claude: (1) vision OCR renders scanned PDF pages as images and sends them for text extraction, and (2) the HOCE interpretation step sends pre-extracted sections (~4,000--5,500 tokens per paper) for structured analysis. Everything else -- section splitting, species detection, statistics extraction, comparisons, annotations, evaluation -- is handled by code with no API calls.

Cached results live in `pipeline/extracted/` (text extraction) and `pipeline/output/` (LLM interpretation). These are gitignored, so a fresh clone won't have them -- but the app works without them because `frontend/js/data.js` is committed. An API key is only needed if you want to regenerate the data.

**Azure AI Foundry:** If you're using Azure-hosted Claude instead of the direct Anthropic API, add `ANTHROPIC_FOUNDRY_BASE_URL` to your `.env` file. See `.env.example` for the format.

**No system dependencies needed.** Earlier versions used Tesseract OCR for scanned PDFs, but it produced garbled numbers, broken species names, and wrong sample sizes. I replaced it entirely with Claude's vision API, which reads page images directly. This eliminated the need for Tesseract, Docker, and any OS-level setup -- the pipeline is pure Python + pip.

## Project structure

```
EcoAire/
├── frontend/                        Static site (open index.html)
│   ├── index.html                   Single page app, header + nav + main + footer
│   ├── css/styles.css               Clean academic design, responsive
│   └── js/
│       ├── app.js                   Hash-based routing, renders all views
│       └── data.js                  Generated by pipeline step 5 (do not edit)
│
├── run_pipeline.py                  Single entry point -- one command runs everything
│
├── pipeline/
│   ├── config/
│   │   ├── papers.yaml              Paper metadata, PDF paths, colors, expert annotations
│   │   ├── hypotheses.yaml          ERH definition, sub-hypotheses (HAI, ANI, P HA)
│   │   └── comparisons.yaml         5 cross-study comparison dimensions
│   ├── schemas.py                   Pydantic data models (Python 3.9 compatible)
│   ├── requirements.txt             5 pip dependencies
│   ├── extracted/                   Cached text extraction output (gitignored)
│   └── output/                      Cached LLM output + evaluation (gitignored)
│
├── Research_Papers/                 Source PDFs (3 papers)
├── docs/                            Assignment brief, Hi-K workbook, internal notes
├── .env.example                     Template for API credentials
└── .gitignore                       Excludes .env, extracted/, output/, __pycache__
```

## Pipeline steps

`run_pipeline.py` runs six steps in sequence. Steps 1 and 3 are cached -- they only hit the API on the first run or when `--force` is used.

| Step | What it does | API? | Cached? |
|------|-------------|------|---------|
| 1. Text extraction | PyMuPDF for text PDFs, Claude vision for scanned pages | Vision API (scanned only) | Yes -- `pipeline/extracted/{id}.json` |
| 2. Code extraction | Regex splits sections, extracts species (binomial pattern), pulls statistics | No | No (instant) |
| 3. LLM interpretation | Sends pre-extracted sections to Claude for HOCE analysis, runs papers in parallel | Interpretation API | Yes -- `pipeline/output/{id}.json` |
| 3b. Hi-K annotations | Maps HOCE verdicts to Hi-K sub-hypothesis codes, adds expert annotations from papers.yaml | No | No (instant) |
| 4. Comparisons | Generates 5 cross-study comparison dimensions from HOCE data | No | No (instant) |
| 5. Export | Writes `frontend/js/data.js` with all studies + comparisons | No | No (overwrites) |
| 6. Evaluation | Quote proximity check (30-char prefix on cited page), expert alignment | No | No (writes `evaluation.json`) |

Each step prints timing and per-paper progress, so you can see where the pipeline is at any point.

### Adding a new paper

1. Drop the PDF in `Research_Papers/`
2. Add an entry to `pipeline/config/papers.yaml` with id, pdf path, citation, color, and expert annotations (if available from the Hi-K workbook)
3. Run `python run_pipeline.py`

Existing papers load from cache. Only the new paper hits the API. The pipeline writes a fresh `data.js` with all papers, and the frontend picks it up with no code changes.

## Methodology

I started by reading through the Hi-K Invasion Biology Hypothesis Network and its expert-annotated workbook to understand which hypotheses had enough structured data to work with. The ERH stood out because the workbook had concrete sub-hypothesis codes (HAI, ANI, P HA) with clear verdict categories, which meant I could compare expert annotations against my own pipeline output.

Picking the three papers took a few rounds. I wanted studies that all tested the ERH on freshwater parasites but disagreed on something interesting. Kvach (2008) and Tierney (2020) both find support for enemy release, but they measure it differently -- Kvach uses community similarity indices across ranges, Tierney uses a systematic review to compare species counts. Lacerda (2013) is the outlier: similar parasite richness in both ranges, but the parasites had less impact on the host's condition in the invaded range. That distinction between losing parasites and losing their effects is what makes the comparison worth building an app around. The studies also cover different sub-hypotheses -- Kvach and Tierney test HAI only, while Lacerda tests all three (HAI, ANI, P HA) -- so the Hi-K annotation layer has something to show.

I initially had separate scripts for extraction, LLM calls, comparisons, and export, but that got messy fast. I collapsed everything into `run_pipeline.py` -- one command, one file, easier to debug.

The pipeline splits work between code and LLM deliberately. Code handles the mechanical parts: PyMuPDF extracts text, regex splits sections and pulls species names and statistics. The LLM only sees the pre-extracted sections (~4,000--5,500 tokens per paper, not the full 13,000--19,000) and answers a focused HOCE prompt. Early attempts at sending full papers produced vague summaries with wrong page numbers. Injecting page boundary markers into section text and constraining the LLM to cite the nearest marker fixed most citation errors.

Biggest bottleneck was Kvach (2008), a scanned PDF. I initially tried Tesseract OCR, but it garbled numbers and species names. Switching to Claude's vision API -- rendering pages as images and reading them directly -- solved the root cause and eliminated Tesseract and Docker as dependencies.

The cross-study comparisons and Hi-K annotations are both generated in code from the structured HOCE output, with no LLM calls. Expert annotations from the Hi-K workbook (with row numbers for traceability) are shown alongside pipeline-derived classifications, both labeled by source.

### What the evaluation measures

The pipeline includes an automated quality check (step 6). Quote proximity (76/77, 98%) checks whether a 30-character prefix of each cited quote appears on the cited page plus or minus one. This is a consistency check, not a factual accuracy claim. Expert alignment (2/4, 50%) compares pipeline verdicts against Hi-K workbook annotations. The two disagreements (Lacerda HAI and ANI) are differences in degree -- "Questioned" vs "Refuted", "Undecided" vs "Questioned" -- not outright contradictions.

## Future scope

- **Scaling to new papers.** The pipeline already supports adding papers (drop PDF, add YAML entry, run). A natural next step is a frontend interface where users upload a PDF and select a hypothesis from Hi-K, triggering extraction and HOCE analysis without editing config files.
- **Study selection and filtering.** With more papers, the app would need filtering by sub-hypothesis, verdict, species, ecosystem, or geographic region -- letting researchers find studies relevant to their question instead of browsing all of them.
- **Broader hypothesis coverage.** The current app covers the ERH. The Hi-K network contains dozens of invasion biology hypotheses (Biotic Resistance, Novel Weapons, EICA). The same HOCE pipeline could be applied to any of them, with the hypothesis config and comparison dimensions swapped out.
- **Richer cross-study analysis.** The comparison view currently uses five fixed dimensions. With more papers, automated clustering (e.g., by methods, geographic overlap, or taxonomic scope) could surface patterns that manual dimensions miss.
- **Collaborative annotation.** Expert annotations currently come from the Hi-K workbook. A built-in annotation interface would let domain experts review, correct, or extend pipeline-generated HOCE analyses directly in the app.
- **Citation graph and context.** Papers cite each other and share foundational references (Torchin et al. 2003, Keane & Crawley 2002). Visualizing citation relationships and shared theoretical framing would add another layer of cross-study context.
- **Statistical meta-analysis.** The pipeline already extracts effect sizes and p-values. Aggregating these across studies for formal meta-analytic summaries (forest plots, heterogeneity measures) would move beyond qualitative comparison.

## AI tools disclosure

Claude (Anthropic) was used as a coding assistant during development -- writing the pipeline, frontend, and project configuration. All architectural decisions, paper selection, comparison dimensions, and research interpretation were done by me. The code was reviewed and edited throughout.

At runtime, the pipeline calls the Claude API in two places: (1) vision-based text extraction for scanned PDFs, where pages are rendered as images and sent for OCR; (2) HOCE interpretation, where pre-extracted sections are sent for structured analysis. Output is validated against Pydantic schemas. The majority of processing -- section splitting, species detection, statistics extraction, comparisons, annotations, evaluation -- is handled by code, not the LLM.

No other AI tools were used.
