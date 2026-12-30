#!/usr/bin/env python3
"""
EcoAIRE Pipeline — one command runs everything.

Usage:  python run_pipeline.py          # use cached results when available
        python run_pipeline.py --force  # re-run everything from scratch

Steps:
  1. Extract text from PDFs (PyMuPDF, Claude vision for scanned pages)
  2. Code-first structured extraction (sections, species, stats)
  3. LLM interpretation — parallel (HOCE framing, verdict)
  4. Generate comparisons from HOCE data (code, no LLM)
  5. Export to js/data.js for frontend
  6. Quality evaluation (quote accuracy, expert alignment)
"""

import os
import sys
import json
import re
import base64
import time
from pathlib import Path
from datetime import datetime
from concurrent.futures import ThreadPoolExecutor, as_completed

import fitz
import yaml
from dotenv import load_dotenv
from anthropic import Anthropic

PROJECT_ROOT = Path(__file__).resolve().parent
CONFIG_DIR = PROJECT_ROOT / "pipeline" / "config"
EXTRACTED_DIR = PROJECT_ROOT / "pipeline" / "extracted"
OUTPUT_DIR = PROJECT_ROOT / "pipeline" / "output"

load_dotenv(PROJECT_ROOT / ".env")

sys.path.insert(0, str(PROJECT_ROOT / "pipeline"))
from schemas import (
    Study, Hypothesis, SubHypothesis, Comparison,
    PipelineOutput, StudyValue, SourceRef,
)


def load_papers():
    with open(CONFIG_DIR / "papers.yaml") as f:
        return yaml.safe_load(f)


def load_hypotheses():
    with open(CONFIG_DIR / "hypotheses.yaml") as f:
        return yaml.safe_load(f)


# ═══════════════════════════════════════════════════════════
# STEP 1: PDF text extraction
# ═══════════════════════════════════════════════════════════

def extract_text(paper, client, model):
    paper_id = paper["id"]
    pdf_path = PROJECT_ROOT / paper["pdf"]
    page_offset = paper.get("page_offset", 1)

    if not pdf_path.exists():
        print(f"    ERROR: PDF not found: {pdf_path}")
        return None

    EXTRACTED_DIR.mkdir(parents=True, exist_ok=True)

    doc = fitz.open(str(pdf_path))
    pages = []
    vision_pages = []

    for i in range(len(doc)):
        page = doc[i]
        text = page.get_text()
        method = "native"
        non_ws = len(re.sub(r"\s", "", text)) if text else 0

        if non_ws < 100:
            vision_pages.append(i)
            method = "vision_pending"

        pages.append({
            "pdf_page_index": i,
            "printed_page": str(i + page_offset),
            "method": method,
            "text": text,
            "chars": non_ws,
        })

    # Use Claude vision for scanned pages
    if vision_pages:
        print(f"    {paper_id}: {len(vision_pages)} scanned pages, using Claude vision...")
        images = []
        for i in vision_pages:
            pix = doc[i].get_pixmap(dpi=200)
            img_bytes = pix.tobytes("png")
            images.append((i, base64.standard_b64encode(img_bytes).decode()))

        # Batch all scanned pages in one API call
        content = []
        for idx, b64 in images:
            content.append({"type": "text", "text": f"--- Page {idx + page_offset} (pdf_page_index={idx}) ---"})
            content.append({"type": "image", "source": {"type": "base64", "media_type": "image/png", "data": b64}})
        content.append({"type": "text", "text": "Extract all text from each page above. Return the text for each page separated by the same '--- Page X ---' headers. Preserve numbers, species names, and table data exactly as printed."})

        try:
            resp = client.messages.create(
                model=model,
                max_tokens=16384,
                messages=[{"role": "user", "content": content}],
            )
            vision_text = resp.content[0].text
            print(f"      Vision API: {resp.usage.input_tokens} in, {resp.usage.output_tokens} out")

            # Parse vision output back to pages
            chunks = re.split(r"---\s*Page\s+\d+.*?---", vision_text)
            chunks = [c.strip() for c in chunks if c.strip()]

            for j, i in enumerate(vision_pages):
                if j < len(chunks):
                    pages[i]["text"] = chunks[j]
                    pages[i]["method"] = "vision"
                    pages[i]["chars"] = len(re.sub(r"\s", "", chunks[j]))
                else:
                    print(f"      WARNING: no vision text for page {i}")
                    pages[i]["method"] = "vision_failed"
        except Exception as e:
            print(f"      ERROR: Vision extraction failed: {e}")
            for i in vision_pages:
                pages[i]["method"] = "vision_failed"

    doc.close()

    out_path = EXTRACTED_DIR / f"{paper_id}.json"
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump({"study_id": paper_id, "pages": pages}, f, indent=2, ensure_ascii=False)

    total = sum(p["chars"] for p in pages)
    methods = {}
    for p in pages:
        methods[p["method"]] = methods.get(p["method"], 0) + 1
    print(f"    {paper_id}: {len(pages)} pages, {total} chars {methods}")
    return pages


# ═══════════════════════════════════════════════════════════
# STEP 2: Code-first structured extraction (no LLM)
# ═══════════════════════════════════════════════════════════

SECTION_HEADINGS = re.compile(
    r"^(?:#{1,4}\s+)?(?:\d+\.?\s*)?"
    r"(Introduction|Background|Materials?\s+and\s+Methods?|Methods?|"
    r"Study\s+(?:area|site)|Sampling|Data\s+analy|Statistical|"
    r"Results?|Discussion|Conclusion|Summary|"
    r"Acknowledg|References?|Literature\s+cited)",
    re.IGNORECASE | re.MULTILINE,
)


def split_sections(pages):
    """Split page texts into named sections with page refs."""
    full_text = ""
    page_boundaries = []  # (char_offset, page_info)

    for p in pages:
        page_boundaries.append((len(full_text), p))
        full_text += p["text"] + "\n"

    sections = []
    matches = list(SECTION_HEADINGS.finditer(full_text))

    if not matches:
        return [{"name": "full_text", "text": full_text, "pages": pages}]

    # Add pre-intro as "abstract"
    if matches[0].start() > 200:
        sections.append({
            "name": "abstract",
            "text": full_text[: matches[0].start()].strip(),
            "start": 0,
        })

    for i, m in enumerate(matches):
        end = matches[i + 1].start() if i + 1 < len(matches) else len(full_text)
        name = m.group(1).strip().lower()
        if "intro" in name:
            name = "introduction"
        elif "method" in name or "material" in name or "sampling" in name or "statistic" in name:
            name = "methods"
        elif "result" in name:
            name = "results"
        elif "discuss" in name:
            name = "discussion"
        elif "conclus" in name or "summary" in name:
            name = "conclusions"
        elif "reference" in name or "literature" in name:
            name = "references"

        sections.append({
            "name": name,
            "text": full_text[m.start(): end].strip(),
            "start": m.start(),
        })

    # Add page refs and inject [Page X] markers into section text
    for sec in sections:
        sec_start = sec.get("start", 0)
        sec_end = sec_start + len(sec["text"])
        sec["page_refs"] = []
        markers = []
        for offset, pinfo in page_boundaries:
            page_end = offset + len(pinfo["text"])
            if offset < sec_end and page_end > sec_start:
                sec["page_refs"].append(pinfo["pdf_page_index"])
                rel = max(0, offset - sec_start)
                markers.append((rel, pinfo["printed_page"], pinfo["pdf_page_index"]))
        # Inject markers (reverse order to preserve offsets)
        marked = sec["text"]
        for rel, printed, idx in reversed(markers):
            tag = f"\n[Page {printed}, pdf_page_index={idx}]\n"
            marked = marked[:rel] + tag + marked[rel:]
        sec["text_with_pages"] = marked

    return sections


def extract_species(text):
    """Extract binomial species names (Genus species pattern)."""
    # Match italicized or plain binomial names
    pattern = r"\b([A-Z][a-z]{2,})\s+([a-z]{3,})\b"
    candidates = set()
    for m in re.finditer(pattern, text):
        genus, species = m.group(1), m.group(2)
        # Filter common false positives
        skip = {"The", "This", "That", "These", "Those", "There", "Their",
                "With", "From", "About", "After", "Before", "Between",
                "Among", "Within", "During", "Under", "Using", "Each",
                "Both", "Most", "Some", "Many", "Such", "Very", "Also",
                "However", "Although", "Because", "Therefore", "Moreover",
                "Furthermore", "Similarly", "Conversely", "Nevertheless",
                "Overall", "Total", "Mean", "Table", "Figure", "Data",
                "Statistical", "Significant", "Previous", "Recent",
                "Current", "Present", "Several", "Different", "Relative",
                "General", "Specific", "Individual", "Similar", "Common",
                "Native", "Local", "Parasite", "Host", "Great", "South",
                "North", "East", "West", "Lake", "River", "Black", "New"}
        if genus not in skip:
            candidates.add(f"{genus} {species}")
    return sorted(candidates)


def extract_statistics(text):
    """Extract statistical results (p-values, test stats, sample sizes)."""
    stats = []

    # p-values
    for m in re.finditer(r"[pP]\s*[<>=]\s*[\d.]+", text):
        stats.append({"type": "p_value", "text": m.group().strip()})

    # Sample sizes
    for m in re.finditer(r"[nN]\s*=\s*\d+", text):
        stats.append({"type": "sample_size", "text": m.group().strip()})

    # Test statistics (F, t, z, U, χ², H, r)
    for m in re.finditer(r"(?:[FtUzrH]|[χχ]²?)\s*[=<>]\s*[\d.]+", text):
        stats.append({"type": "test_stat", "text": m.group().strip()})

    # Percentages in context
    for m in re.finditer(r"\d+\.?\d*\s*%", text):
        stats.append({"type": "percentage", "text": m.group().strip()})

    return stats


def code_extract(pages):
    """Run all code-first extractions on a paper's pages."""
    full_text = "\n".join(p["text"] for p in pages)
    sections = split_sections(pages)
    species = extract_species(full_text)
    stats = extract_statistics(full_text)

    # Get section texts with page markers for LLM
    def _sec(name):
        return next((s.get("text_with_pages", s["text"]) for s in sections if s["name"] == name), "")
    intro = _sec("introduction")
    discussion = _sec("discussion")
    conclusions = _sec("conclusions")
    methods = _sec("methods")
    results = _sec("results")
    abstract = _sec("abstract")

    return {
        "sections": {s["name"]: {"text": s["text"][:3000], "pages": s.get("page_refs", [])} for s in sections},
        "species": species,
        "stats": stats[:50],  # cap to avoid noise
        "key_text": {
            "abstract": abstract[:1500],
            "introduction": intro[:2000],
            "methods": methods[:2000],
            "results": results[:2000],
            "discussion": discussion[:2000],
            "conclusions": conclusions[:1500],
        },
    }


# ═══════════════════════════════════════════════════════════
# STEP 3: LLM interpretation (focused, small prompt)
# ═══════════════════════════════════════════════════════════

LLM_SYSTEM = """\
You are a scientific research assistant. Given pre-extracted data from a \
paper about the Enemy Release Hypothesis (ERH), provide HOCE interpretation.

Rules:
1. Use ONLY information from the provided extractions. Never fabricate.
2. The text contains [Page X, pdf_page_index=Y] markers. Use the pdf_page_index from the NEAREST PRECEDING marker for each source_ref. Include a short "quote" with the exact words from the text that support each claim.
3. If the paper tests multiple sub-hypotheses, create separate hoce_analyses.
4. Extract concrete sample sizes (number of specimens, sites, etc.) from the text. Do not say "not stated" if the numbers appear in the methods or results.
5. If the study does NOT test a sub-hypothesis (e.g. no native species to compare, or performance not measured), set verdict to "not_tested" for that analysis. "not_tested" means the study did not address it; "neutral" means it was tested but inconclusive.
6. Return valid JSON in a ```json``` code block."""


def build_focused_prompt(paper, hypotheses, code_data):
    hyp = hypotheses[0]
    sub_hyps = "; ".join(f"{sh['code']}: {sh['description']}" for sh in hyp["sub_hypotheses"])

    c = paper["citation"]
    page_offset = paper.get("page_offset", 1)

    kt = code_data["key_text"]

    prompt = f"""# Hypothesis
{hyp['name']}: {hyp['definition']}
Sub-hypotheses: {sub_hyps}

# Paper
{c['authors']} ({c['year']}). {c['title']}
Page offset: pdf_page_index 0 = printed page {page_offset}

# Pre-extracted by code
Species found: {', '.join(code_data['species']) or 'none detected'}
Statistics found: {json.dumps(code_data['stats'][:20])}

# Abstract
{kt['abstract']}

# Introduction
{kt['introduction']}

# Methods
{kt['methods']}

# Results
{kt['results']}

# Discussion
{kt['discussion']}

# Conclusions
{kt['conclusions']}

# Task
Return JSON:
```json
{{
  "species": [{{"scientific_name": "...", "common_name": "...", "role": "invasive|native_comparator|native_reference"}}],
  "native_range": "...",
  "invaded_range": "...",
  "ecosystem": "freshwater",
  "study_design": "...",
  "sample_size": "...",
  "invasion_timeline": "...",
  "limitations": ["..."],
  "hoce_analyses": [{{
    "hypothesis_id": "HAI|ANI|P HA",
    "hypothesis": {{"summary": "...", "detail": "...", "source_refs": [{{"pdf_page_index": 0, "printed_page": "{page_offset}", "section": "Introduction", "quote": "exact words from text"}}]}},
    "operationalization": {{"summary": "...", "detail": "...", "source_refs": [{{"pdf_page_index": 0, "printed_page": "{page_offset}", "section": "Methods", "quote": "..."}}]}},
    "variables": [{{"name": "...", "description": "...", "source_refs": [{{"pdf_page_index": 0, "printed_page": "{page_offset}", "quote": "..."}}]}}],
    "methods": "...",
    "indicator_type": "infestation|performance|damage",
    "context": {{"summary": "...", "detail": "...", "source_refs": [{{"pdf_page_index": 0, "printed_page": "{page_offset}", "quote": "..."}}]}},
    "evidence": {{"summary": "...", "detail": "...", "source_refs": [{{"pdf_page_index": 0, "printed_page": "{page_offset}", "quote": "..."}}]}},
    "verdict": "supports|contradicts|mixed|neutral|not_tested",
    "verdict_rationale": "...",
    "findings": [{{"id": "F1", "statement": "...", "attribution": "extracted", "source_refs": [{{"pdf_page_index": 0, "printed_page": "{page_offset}", "section": "Results", "quote": "exact words"}}]}}],
    "author_conclusions": [{{"id": "AC1", "statement": "...", "attribution": "author_conclusion", "source_refs": [{{"pdf_page_index": 0, "printed_page": "{page_offset}", "quote": "..."}}]}}]
  }}]
}}
```
One hoce_analyses entry per sub-hypothesis (HAI, ANI, P HA). Set hypothesis_id to the sub-hypothesis code. Use pdf_page_index (0-based)."""

    return LLM_SYSTEM, prompt


def extract_json_from_response(text):
    match = re.search(r"```json\s*(.*?)```", text, re.DOTALL)
    if match:
        return json.loads(match.group(1))
    match = re.search(r"\{.*\}", text, re.DOTALL)
    if match:
        return json.loads(match.group(0))
    raise ValueError("No JSON found in response")


def llm_interpret(paper, hypotheses, code_data, client, model):
    paper_id = paper["id"]
    system_prompt, user_prompt = build_focused_prompt(paper, hypotheses, code_data)

    input_chars = len(system_prompt) + len(user_prompt)
    print(f"    {paper_id}: LLM prompt ~{input_chars // 4} tokens (code-extracted sections only)")

    response = client.messages.create(
        model=model,
        max_tokens=16384,
        system=system_prompt,
        messages=[{"role": "user", "content": user_prompt}],
    )
    print(f"      API: {response.usage.input_tokens} in, {response.usage.output_tokens} out")

    try:
        result = extract_json_from_response(response.content[0].text)
    except (json.JSONDecodeError, ValueError) as e:
        print(f"    ERROR parsing JSON: {e}")
        OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
        (OUTPUT_DIR / f"{paper_id}_raw.txt").write_text(
            response.content[0].text, encoding="utf-8"
        )
        return None

    citation = paper["citation"]
    study_data = {
        "id": paper_id,
        "color": paper["color"],
        "authors": citation["authors"],
        "year": citation["year"],
        "title": citation["title"].strip(),
        "journal": citation.get("journal"),
        "volume": citation.get("volume"),
        "pages": citation.get("pages"),
        "doi": citation.get("doi"),
    }
    study_data.update(result)

    try:
        study = Study(**study_data)
    except Exception as e:
        print(f"    WARNING: validation failed: {e}")
        OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
        with open(OUTPUT_DIR / f"{paper_id}_unvalidated.json", "w", encoding="utf-8") as f:
            json.dump(study_data, f, indent=2, ensure_ascii=False)
        return None

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    with open(OUTPUT_DIR / f"{paper_id}.json", "w", encoding="utf-8") as f:
        json.dump(study.model_dump(), f, indent=2, ensure_ascii=False)

    n = len(study.hoce_analyses)
    verdicts = ", ".join(f"{h.indicator_type}={h.verdict}" for h in study.hoce_analyses)
    print(f"      {n} HOCE analysis(es): {verdicts}")
    return study


# ═══════════════════════════════════════════════════════════
# STEP 3b: Derive Hi-K annotations from HOCE analyses (code)
# ═══════════════════════════════════════════════════════════

def derive_hik_annotations(study_data, hypotheses, paper_config):
    """Map each HOCE analysis to a Hi-K sub-hypothesis annotation.
    Includes expert workbook annotations from papers.yaml when available."""
    sub_hyps = {}
    for h in hypotheses:
        for sh in h["sub_hypotheses"]:
            code = sh["code"]
            sub_hyps[code] = sh
            sub_hyps[code.replace(" ", "_")] = sh
            sub_hyps[code.replace(" ", "")] = sh

    verdict_map = {
        "supports": "Supported",
        "contradicts": "Refuted",
        "mixed": "Questioned",
        "neutral": "Undecided",
    }

    annotations = []

    # Expert annotations from workbook (if configured in papers.yaml)
    for ea in paper_config.get("expert_annotations", []):
        sh = sub_hyps.get(ea["sub_hypothesis"])
        if not sh:
            continue
        annotations.append({
            "hypothesis_id": "erh",
            "sub_hypothesis": sh["code"],
            "verdict": ea["verdict"],
            "comparison": sh["comparison"],
            "indicator": sh["indicator"],
            "enemy_type": "parasites",
            "annotation_source": "expert",
            "workbook_row": ea.get("workbook_row"),
        })

    # Pipeline-derived annotations from HOCE analyses (skip not_tested)
    for hoce in study_data.get("hoce_analyses", []):
        if hoce.get("verdict") == "not_tested":
            continue
        hyp_id = hoce.get("hypothesis_id", "")
        norm = hyp_id.replace("_", " ")
        sh = sub_hyps.get(norm) or sub_hyps.get(hyp_id)
        if not sh:
            continue
        annotations.append({
            "hypothesis_id": "erh",
            "sub_hypothesis": sh["code"],
            "verdict": verdict_map.get(hoce.get("verdict", ""), "Undecided"),
            "comparison": sh["comparison"],
            "indicator": sh["indicator"],
            "enemy_type": "parasites",
            "annotation_source": "our_classification",
        })
    return annotations


# ═══════════════════════════════════════════════════════════
# STEP 4: Cross-study comparison (code, no LLM)
# ═══════════════════════════════════════════════════════════

def generate_comparisons(studies_data):
    """Generate comparisons from HOCE data — no LLM needed."""
    with open(CONFIG_DIR / "comparisons.yaml") as f:
        comp_config = yaml.safe_load(f)

    comparisons = []

    for dim in comp_config["dimensions"]:
        per_study = []
        for s in studies_data:
            value = derive_comparison_value(dim["id"], s)
            per_study.append({
                "study_id": s["id"],
                "value": value,
                "status": "applicable",
                "source_refs": [],
                "finding_ids": [],
            })

        explanation = derive_explanation(dim["id"], per_study)

        comparisons.append({
            "id": dim["id"],
            "hypothesis_id": comp_config["hypothesis_id"],
            "dimension": dim["dimension"],
            "type": dim["type"],
            "per_study": per_study,
            "explanation": explanation,
            "source_refs": [],
            "verified": False,
        })

    # Validate
    validated = []
    for c in comparisons:
        try:
            validated.append(Comparison(**c).model_dump())
        except Exception as e:
            print(f"    WARNING: comparison {c['id']} invalid: {e}")

    with open(OUTPUT_DIR / "comparisons.json", "w", encoding="utf-8") as f:
        json.dump(validated, f, indent=2, ensure_ascii=False)

    print(f"    {len(validated)} comparisons generated from HOCE data")
    return validated


def derive_comparison_value(dim_id, study):
    """Extract comparison value from a study's HOCE data."""
    hoce_list = study.get("hoce_analyses", [])
    if not hoce_list:
        return "No HOCE analysis available"

    tested = [h for h in hoce_list if h.get("verdict") != "not_tested"]

    if dim_id == "diff_1_interpretation_of_release":
        parts = []
        for h in tested:
            parts.append(h.get("hypothesis", {}).get("summary", ""))
        return "; ".join(p for p in parts if p) or "Not specified"

    elif dim_id == "diff_2_comparison_scope":
        codes = set()
        for h in tested:
            it = h.get("indicator_type", "")
            if it:
                codes.add(it)
        types = ", ".join(sorted(codes))
        n = len(tested)
        return f"{n} sub-hypothesis test(s) ({types})" if types else f"{n} test(s)"

    elif dim_id == "diff_3_diversity_metrics":
        variables = []
        for h in tested:
            for v in h.get("variables", []):
                variables.append(v.get("name", ""))
        return ", ".join(v for v in variables if v) or "Not specified"

    elif dim_id == "diff_4_native_range_data":
        methods = []
        for h in tested:
            m = h.get("methods", "")
            if m:
                methods.append(m[:200])
        return "; ".join(methods) or "Not specified"

    elif dim_id == "diff_5_taxonomic_scope":
        # Describe parasite taxa examined, not host species
        parts = []
        for h in tested:
            m = h.get("methods", "")
            it = h.get("indicator_type", "")
            if it:
                parts.append(it)
        limitations = study.get("limitations", [])
        scope_text = "; ".join(study.get("limitations", [])[:1]) if limitations else ""
        methods_text = "; ".join(h.get("methods", "")[:100] for h in tested if h.get("methods"))
        # Extract parasite type from operationalization
        ops = []
        for h in tested:
            op = h.get("operationalization", {}).get("summary", "")
            if op:
                ops.append(op[:150])
        return "; ".join(ops) if ops else methods_text or "Not specified"

    return "Not specified"


def derive_explanation(dim_id, per_study):
    """Generate explanation for a comparison dimension."""
    explanations = {
        "diff_1_interpretation_of_release":
            "Studies differ in whether enemy release means fewer parasites (classical ERH) "
            "or reduced parasite effects on host fitness (modified ERH).",
        "diff_2_comparison_scope":
            "Studies test different sub-hypotheses of the ERH, varying in whether they compare "
            "native vs invaded range (HAI), aliens vs natives (ANI), or host performance (P HA).",
        "diff_3_diversity_metrics":
            "All studies measure parasite diversity but use different mathematical formulations "
            "— species richness, diversity indices, or faunal similarity measures.",
        "diff_4_native_range_data":
            "Studies obtain native range comparison data through different methods: "
            "published literature, direct field sampling, or systematic review.",
        "diff_5_taxonomic_scope":
            "Studies examine different taxonomic subsets of parasites — all metazoans, "
            "endoparasites only, or helminths only — affecting comparability.",
    }
    return explanations.get(dim_id, "")


# ═══════════════════════════════════════════════════════════
# STEP 5: Export to frontend
# ═══════════════════════════════════════════════════════════

def export_data(studies_data, comparisons_data):
    hyps_raw = load_hypotheses()
    hypotheses = []
    for h in hyps_raw:
        hypotheses.append(Hypothesis(
            id=h["id"], name=h["name"], abbreviation=h["abbreviation"],
            definition=h["definition"].strip(),
            source_name=h["source"]["name"], source_url=h["source"]["url"],
            sub_hypotheses=[SubHypothesis(**sh) for sh in h["sub_hypotheses"]],
            predictions=h["predictions"],
        ).model_dump())

    data = {
        "hypotheses": hypotheses,
        "studies": studies_data,
        "comparisons": comparisons_data,
    }

    js_dir = PROJECT_ROOT / "frontend" / "js"
    js_dir.mkdir(parents=True, exist_ok=True)
    js_path = js_dir / "data.js"
    json_str = json.dumps(data, indent=2, ensure_ascii=False)
    js_path.write_text(
        f"// Generated by EcoAIRE pipeline — do not edit\nconst DATA = {json_str};\n",
        encoding="utf-8",
    )
    print(f"    Saved: {js_path}")


# ═══════════════════════════════════════════════════════════
# STEP 6: Evaluation (code, no LLM)
# ═══════════════════════════════════════════════════════════

def evaluate_quality(studies_data, all_pages):
    """Run automated quality checks on pipeline output."""
    report = {"studies": {}, "summary": {}}
    total_quotes = 0
    matched_quotes = 0
    expert_checks = 0
    expert_matches = 0

    for sd in studies_data:
        sid = sd["id"]
        pages = all_pages.get(sid, [])
        page_texts = {p["pdf_page_index"]: p["text"] for p in pages}
        study_report = {"quote_match": [], "expert_alignment": [], "flags": []}

        # 1. Quote verification: check each quote appears near its cited page
        all_refs = []
        for hoce in sd.get("hoce_analyses", []):
            for comp_name in ["hypothesis", "operationalization", "context", "evidence"]:
                comp = hoce.get(comp_name, {})
                for ref in comp.get("source_refs", []):
                    if ref.get("quote"):
                        all_refs.append(ref)
            for v in hoce.get("variables", []):
                for ref in v.get("source_refs", []):
                    if ref.get("quote"):
                        all_refs.append(ref)
            for f in hoce.get("findings", []) + hoce.get("author_conclusions", []):
                for ref in f.get("source_refs", []):
                    if ref.get("quote"):
                        all_refs.append(ref)

        for ref in all_refs:
            total_quotes += 1
            quote = re.sub(r"\s+", " ", ref["quote"].lower())[:60]
            pid = ref["pdf_page_index"]
            # Check cited page and neighbors (±1), normalize whitespace
            found = False
            for check_page in [pid, pid - 1, pid + 1]:
                text = re.sub(r"\s+", " ", page_texts.get(check_page, "").lower())
                if quote[:30] in text:
                    found = True
                    break
            if found:
                matched_quotes += 1
            study_report["quote_match"].append({
                "page": pid, "found": found,
                "quote_start": ref["quote"][:50],
            })

        # 2. Expert alignment: compare our_classification vs expert where both exist
        annotations = sd.get("hik_annotations", [])
        expert_by_sub = {}
        ours_by_sub = {}
        for a in annotations:
            key = a["sub_hypothesis"]
            if a["annotation_source"] == "expert":
                expert_by_sub[key] = a["verdict"]
            elif a["annotation_source"] == "our_classification":
                ours_by_sub[key] = a["verdict"]

        for sub, expert_v in expert_by_sub.items():
            our_v = ours_by_sub.get(sub)
            if our_v:
                expert_checks += 1
                match = expert_v == our_v
                if match:
                    expert_matches += 1
                study_report["expert_alignment"].append({
                    "sub_hypothesis": sub,
                    "expert": expert_v, "ours": our_v,
                    "match": match,
                })

        # 3. Completeness flags
        sample = sd.get("sample_size", "")
        if sample and ("not stated" in sample.lower() or "not explicitly" in sample.lower()):
            study_report["flags"].append("sample_size_vague")
        if not sd.get("species"):
            study_report["flags"].append("no_species_extracted")

        qm = study_report["quote_match"]
        q_total = len(qm)
        q_found = sum(1 for q in qm if q["found"])
        study_report["quote_rate"] = f"{q_found}/{q_total}" if q_total else "n/a"
        report["studies"][sid] = study_report

    report["summary"] = {
        "quote_proximity": f"{matched_quotes}/{total_quotes} ({100*matched_quotes//max(total_quotes,1)}%)",
        "quote_proximity_note": "prefix match (30 chars) on cited page ±1; consistency check, not factual accuracy",
        "expert_alignment": f"{expert_matches}/{expert_checks} ({100*expert_matches//max(expert_checks,1)}%)",
    }
    return report


# ═══════════════════════════════════════════════════════════
# MAIN
# ═══════════════════════════════════════════════════════════

def _elapsed(t0):
    s = time.time() - t0
    return f"{s:.1f}s" if s < 60 else f"{s / 60:.1f}m"


def main():
    force = "--force" in sys.argv
    t_start = time.time()

    print("=" * 60)
    print("EcoAIRE Pipeline" + ("  [--force: ignoring cache]" if force else ""))
    print("=" * 60)

    api_key = os.getenv("ANTHROPIC_API_KEY")
    if not api_key:
        print("\nERROR: ANTHROPIC_API_KEY not set.")
        print("  Copy .env.example to .env and add your key.")
        sys.exit(1)

    model = os.getenv("ANTHROPIC_MODEL", "claude-sonnet-4-20250514")
    papers = load_papers()
    hypotheses = load_hypotheses()

    base_url = os.getenv("ANTHROPIC_FOUNDRY_BASE_URL")
    if base_url:
        client = Anthropic(api_key=api_key, base_url=base_url)
        print(f"  Azure AI Foundry: {base_url}")
    else:
        client = Anthropic()

    print(f"  Model: {model}")
    print(f"  Papers: {len(papers)}")

    # Step 1: Extract text
    t1 = time.time()
    print(f"\n[1/6] Extracting text from PDFs...")
    all_pages = {}
    for paper in papers:
        pid = paper["id"]
        cached_path = EXTRACTED_DIR / f"{pid}.json"
        if not force and cached_path.exists():
            with open(cached_path, encoding="utf-8") as f:
                cached = json.load(f)
            all_pages[pid] = cached["pages"]
            total_chars = sum(p["chars"] for p in cached["pages"])
            print(f"    {pid}: cached ({total_chars:,} chars)")
        else:
            pages = extract_text(paper, client, model)
            if pages:
                all_pages[pid] = pages
    print(f"  Step 1 done ({_elapsed(t1)})")

    # Step 2: Code-first extraction
    t2 = time.time()
    print(f"\n[2/6] Code-first structured extraction...")
    all_code_data = {}
    for paper in papers:
        pid = paper["id"]
        if pid not in all_pages:
            continue
        pages = all_pages[pid]
        if not any(p["chars"] > 0 for p in pages):
            print(f"    {pid}: no text, skipping")
            continue
        code_data = code_extract(pages)
        all_code_data[pid] = code_data
        print(f"    {pid}: {len(code_data['sections'])} sections, "
              f"{len(code_data['species'])} species, "
              f"{len(code_data['stats'])} stats extracted")
    print(f"  Step 2 done ({_elapsed(t2)})")

    # Step 3: LLM interpretation (parallel)
    t3 = time.time()
    print(f"\n[3/6] LLM interpretation via {model}...")
    eligible = [p for p in papers if p["id"] in all_code_data]

    # Check cache for each paper
    cached_studies = {}
    to_interpret = []
    for paper in eligible:
        pid = paper["id"]
        cached_path = OUTPUT_DIR / f"{pid}.json"
        if not force and cached_path.exists():
            with open(cached_path, encoding="utf-8") as f:
                cached_studies[pid] = json.load(f)
            n = len(cached_studies[pid].get("hoce_analyses", []))
            print(f"    {pid}: cached ({n} HOCE analyses)")
        else:
            to_interpret.append(paper)

    if to_interpret:
        print(f"    Calling API for {len(to_interpret)} paper(s) (parallel)...")

        def _interpret(paper):
            return llm_interpret(paper, hypotheses, all_code_data[paper["id"]], client, model)

        with ThreadPoolExecutor(max_workers=len(to_interpret)) as pool:
            futures = {pool.submit(_interpret, p): p["id"] for p in to_interpret}
            for future in as_completed(futures):
                pid = futures[future]
                try:
                    study = future.result()
                    if study:
                        cached_studies[pid] = study.model_dump()
                except Exception as e:
                    print(f"    ERROR {pid}: {e}")

    studies_data = [cached_studies[p["id"]] for p in eligible if p["id"] in cached_studies]

    # Sort to keep consistent order
    paper_order = [p["id"] for p in papers]
    studies_data.sort(key=lambda s: paper_order.index(s["id"]))
    print(f"  Step 3 done ({_elapsed(t3)})")

    if not studies_data:
        print("\n  No studies processed. Check errors above.")
        sys.exit(1)

    # Step 3b: Hi-K annotations (code, no LLM)
    t3b = time.time()
    print("\n[3b] Deriving Hi-K annotations...")
    paper_lookup = {p["id"]: p for p in papers}
    for sd in studies_data:
        pc = paper_lookup.get(sd["id"], {})
        annots = derive_hik_annotations(sd, hypotheses, pc)
        sd["hik_annotations"] = annots
        codes = [a["sub_hypothesis"] + "=" + a["verdict"] + "(" + a["annotation_source"] + ")" for a in annots]
        print(f"    {sd['id']}: {', '.join(codes) or 'none'}")
    print(f"  Step 3b done ({_elapsed(t3b)})")

    # Step 4: Comparisons (code, no LLM)
    t4 = time.time()
    print(f"\n[4/6] Generating comparisons...")
    comparisons = generate_comparisons(studies_data) if len(studies_data) >= 2 else []
    print(f"    {len(comparisons)} comparison(s) generated")
    print(f"  Step 4 done ({_elapsed(t4)})")

    # Step 5: Export
    t5 = time.time()
    print(f"\n[5/6] Exporting to frontend...")
    export_data(studies_data, comparisons)
    print(f"    {len(studies_data)} studies, {len(comparisons)} comparisons")
    print(f"  Step 5 done ({_elapsed(t5)})")

    # Step 6: Evaluation
    t6 = time.time()
    print(f"\n[6/6] Quality evaluation...")
    eval_report = evaluate_quality(studies_data, all_pages)
    for sid, sr in eval_report["studies"].items():
        flags = f"  flags: {', '.join(sr['flags'])}" if sr["flags"] else ""
        expert = ""
        for ea in sr["expert_alignment"]:
            sym = "=" if ea["match"] else "!="
            expert += f" {ea['sub_hypothesis']}:{ea['expert']}{sym}{ea['ours']}"
        print(f"    {sid}: quotes {sr['quote_rate']}{expert}{flags}")
    s = eval_report["summary"]
    print(f"\n    Overall: quote proximity {s['quote_proximity']}, expert alignment {s['expert_alignment']}")
    print(f"    Note: {s['quote_proximity_note']}")

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    with open(OUTPUT_DIR / "evaluation.json", "w", encoding="utf-8") as f:
        json.dump(eval_report, f, indent=2, ensure_ascii=False)
    print(f"  Step 6 done ({_elapsed(t6)})")

    print("\n" + "=" * 60)
    print(f"Done in {_elapsed(t_start)}. Open frontend/index.html in a browser.")
    print("=" * 60)


if __name__ == "__main__":
    main()
