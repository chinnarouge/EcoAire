# EcoAIRE Research Audit

**Project:** EcoAIRE (TIB) | Ref. 44/2026
**Date:** 2026-12-23
**Hypothesis:** Enemy Release Hypothesis (ERH)
**Status:** Historical snapshot (pre-implementation)

> **Note:** This document was written before implementation began. Some open questions (e.g., Kvach OCR approach) have since been resolved: the pipeline uses Claude Vision for scanned PDFs. See the README for the current architecture.

---

## 1. Research Material Inventory

| File | Type | Size | Pages | Status |
|------|------|------|-------|--------|
| `TIB_EcoAIRE_44-2026_Screening_Task.pdf` | Assignment | 67 KB | 1 | Readable |
| `Hi-K_Enemy_release.xlsx` | Expert workbook | 91 KB | 4 sheets | Readable |
| `Research_Papers/Metazoan Parasites of Introduced Round and Tubenose Gobies in.pdf` | Kvach & Stepien (2008) | 5,085 KB | 13 | **Image-based PDF** — no embedded text. Text extracted via page-by-page reading. Pipeline will require OCR or manual text entry. |
| `Research_Papers/Lacerdaetal2013-PRes.pdf` | Lacerda et al. (2013) | 421 KB | 10 | Text-based, fully extractable |
| `Research_Papers/evidence-for-enemy-release-in-invasive-common-dace-leuciscus-leuciscus-in-ireland-a-helminth-community-survey-and-systematic-review.pdf` | Tierney et al. (2020) | 294 KB | 10 | Text-based, fully extractable |

**Critical note on Kvach PDF:** This PDF contains scanned page images with zero extractable text via PyMuPDF's `get_text()`. The pipeline's `extract_text.py` step will need either: (a) OCR processing (Tesseract or similar), (b) manual text transcription, or (c) alternative source acquisition (e.g., text-based version from journal publisher). This is an implementation decision to resolve before Stage 1.

---

## 2. Verified Bibliographic Information

### Study 1: Kvach & Stepien (2008)

- **Authors:** Yuriy Kvach and Carol A. Stepien
- **Year:** 2008
- **Title:** Metazoan Parasites of Introduced Round and Tubenose Gobies in the Great Lakes: Support for the "Enemy Release Hypothesis"
- **Journal:** Journal of Great Lakes Research
- **Volume:** 34
- **Pages:** 23–35
- **DOI:** 10.3394/0380-1330(2008)34[23:MPOIRA]2.0.CO;2
- **Verification:** Title, authors, journal, volume, pages confirmed from PDF page 1 (printed p. 23). DOI verified via BioOne/ScienceDirect.

### Study 2: Lacerda et al. (2013)

- **Authors:** Ana C. F. Lacerda, Ricardo M. Takemoto, Robert Poulin, Gilberto C. Pavanelli
- **Year:** 2013 (published online 11 October 2012)
- **Title:** Parasites of the fish *Cichla piquiti* (Cichlidae) in native and invaded Brazilian basins: release not from the enemy, but from its effects
- **Journal:** Parasitology Research
- **Volume:** 112
- **Pages:** 279–288
- **DOI:** 10.1007/s00436-012-3135-z
- **Verification:** All fields confirmed from PDF page 1.

### Study 3: Tierney et al. (2020)

- **Authors:** P. A. Tierney, J. M. Caffrey, S. M. Matthews, E. Costantini, C. V. Holland
- **Year:** 2020
- **Title:** Evidence for enemy release in invasive common dace *Leuciscus leuciscus* in Ireland: a helminth community survey and systematic review
- **Journal:** Journal of Helminthology
- **Volume:** 94, e191
- **Pages:** 1–10
- **DOI:** 10.1017/S0022149X20000759
- **Verification:** All fields confirmed from PDF page 1.

---

## 3. Individual Paper Analysis (HOCE Framework)

### 3.1 Kvach & Stepien (2008)

#### H — Hypothesis

The study tests whether invasive gobies in the Great Lakes have fewer parasites than in their native Ponto-Caspian habitats, consistent with the Enemy Release Hypothesis.

The authors frame the ERH as predicting:
1. Fewer parasite species in invaded range than native range.
2. Most parasites present as larval stages (generalist, not host-specific).
3. Goby-specific parasites from the native range absent in the Great Lakes.
4. No increase in parasitism over the decade since introduction.

**Source references:**
- PDF p.1 (printed p.23), Abstract: "Recent invasion theory has hypothesized that newly established exotic species may initially be free of their native parasites, augmenting their population success."
- PDF p.2 (printed p.24), Introduction: "Invasion theory suggests that some of a species' initial colonization success may be due to temporary release from parasites and pathogens, with fewer in the new environment than in native habitats (Torchin et al. 2003)."

#### O — Operationalization

**Variables measured:**
| Variable | Definition | Source |
|----------|-----------|--------|
| Prevalence (P) | % hosts infected with ≥1 individual of a parasite species | PDF p.3 (p.25), Methods |
| Mean intensity (MI) | Average parasites per infected host | PDF p.3 (p.25), Methods |
| Abundance (A) | Parasites per host regardless of infection | PDF p.3 (p.25), Methods |
| Parasite species richness | Total species count per host per locality | Table 1, PDF pp.4–5 |
| Czekanowski-Sørensen Index (ICS) | Similarity between parasite faunas | PDF p.3 (p.25), Methods |

**Methods:**
- Field sampling: October–November 2006, four Great Lakes localities.
- 75 round gobies + 10 tubenose gobies examined.
- Full parasitological dissection: skin, fins, gills, brain, eyes, gut, liver, spleen, kidneys, body cavity, mesentery.
- Comparison with published historical data (Muzzall et al. 1995, Pronin et al. 1997, Camp et al. 1999) and native-range literature.

**What constitutes evidence for ERH:** Fewer species + absence of specialists + no increase over time + low faunal similarity with native range.

**Key tables and figures:**
- Table 1 (PDF pp.4–5): Prevalence, mean intensity, abundance for each parasite by locality.
- Table 2 (PDF p.6): Comparative parasite fauna across time periods.
- Table 3 (PDF p.9): ICS similarity comparisons.
- Fig. 1 (PDF p.2): Sampling locality map.

#### C — Context

| Attribute | Detail | Source |
|-----------|--------|--------|
| Invasive species | Round goby (*Apollonia melanostoma*), Tubenose goby (*Proterorhinus semilunaris*) | PDF p.1 (p.23) |
| Native range | Ponto-Caspian basin (Black Sea, Sea of Azov, Danube, Volga) | PDF p.1 (p.23) |
| Invaded range | Central Great Lakes (Lake Erie, Lake St. Clair, Lake Huron, Saginaw River) | PDF p.2 (p.24), Fig. 1 |
| Ecosystem | Freshwater | — |
| Introduction pathway | Ballast water exchange, discovered 1990 | PDF p.1 (p.23) |
| Study design | Observational field survey, single time point (2006) | PDF p.2 (p.24) |
| Sample size | 75 round gobies, 10 tubenose gobies | PDF p.2 (p.24) |

#### E — Evidence

**Key findings:**

| Finding | Source | Type |
|---------|--------|------|
| Round goby: 22 parasite species total across all Great Lakes studies (10 in present study) vs. 72 in native Black Sea region | PDF p.1 (p.23), Abstract; p.10 (p.32), Summary and Conclusions | Extracted |
| Tubenose goby: 7 species known from the Great Lakes vs. 20 in native habitats | PDF p.1 (p.23), Abstract; p.10 (p.32), Summary and Conclusions | Extracted |
| Goby-specific metazoan parasites absent in Great Lakes | PDF p.1 (p.23), Abstract; p.10 (p.32), Discussion | Extracted |
| All parasites except one represented only as larvae | PDF p.3 (p.25), Results | Extracted |
| Lake Huron round gobies (n=15) completely parasite-free | PDF p.3 (p.25), Results; Table 1 | Extracted |
| No trend toward increasing parasitism over the invasion decade | PDF p.8 (p.30), Discussion | Extracted |
| Mean ICS between Great Lakes and Black Sea round goby parasites = 4.26% | PDF p.9 (p.31), Discussion | Extracted |
| Two shared species are Holarctic generalists, not goby-specific introductions | PDF p.9 (p.31), Discussion | Extracted |

**Authors' conclusion:** "the current parasite 'load' of round and tubenose gobies in the Great Lakes appears light despite being in their second decade of establishment in the Great Lakes. Our findings lend support to the hypothesis of Torchin et al. (2003) that the success of introduced species may be facilitated by their 'leaving their parasites behind', which merits further investigation." (PDF p.11, printed p.33, Summary and Conclusions).

**Verdict: SUPPORTS the ERH.**

---

### 3.2 Lacerda et al. (2013)

#### H — Hypothesis

This study tests the ERH at **two distinct scales** (following Colautti et al. 2006):
1. **Biogeographical scale (HAI):** Comparing the endoparasite fauna of *C. piquiti* between its native range (Tocantins River) and invaded range (Paraná River).
2. **Community scale (ANI):** Comparing parasites of introduced *C. piquiti* to native predatory fish in the invaded range.

Critically, the study goes beyond traditional ERH by examining **parasite effects on host condition** — not just parasite numbers. The title itself signals the key finding: "release not from the enemy, but from its effects."

The authors frame the ERH using three predictions from Keane & Crawley (2002):
1. Specialist enemies will be absent from the new region.
2. Specialist enemies of native hosts will rarely switch to exotic invasive species.
3. Generalist enemies will have smaller impact on exotic species than on natives.

**Source references:**
- PDF p.1, Introduction: ERH definition with Keane & Crawley (2002) predictions.
- PDF p.2, Introduction, final paragraph: Two-scale approach (Colautti et al. 2006) and specific predictions stated.
- PDF p.2, Introduction: "in addition to differences in parasite numbers, we examined the relationships between parasite infection and the condition factor of the host."

#### O — Operationalization

This study uses **two distinct indicators**, matching the Hi-K distinction between "Infestation" and "Performance":

**Infestation indicators (parasite numbers):**
| Variable | Definition | Source |
|----------|-----------|--------|
| Infracommunity richness | Parasite species per individual fish | PDF p.2, Sampling |
| Prevalence | % of fish infected by a given species | PDF p.2, Sampling |
| Mean intensity | Mean parasites among infected fish | PDF p.2, Sampling |
| Abundance | Parasites per fish regardless of infection | PDF p.2, Sampling |

**Performance indicator (parasite effects on host):**
| Variable | Definition | Source |
|----------|-----------|--------|
| Relative condition factor | Ratio of observed weight to weight predicted by length-weight regression | PDF p.2, Sampling; Le Cren (1951) |

**Statistical methods:**
- GLM: condition as response, parasite abundances and locality as predictors (PDF pp.3–4).
- GLZ (Poisson/quasi-Poisson): infracommunity richness and parasite abundance models (PDF pp.3–4).
- Mann-Whitney and Kruskal-Wallis: parasite abundance comparisons between host species (PDF p.4).
- Model selection via AIC and quasi-AIC.

**Key tables and figures:**
- Table 1 (PDF p.5): Parasite species list with prevalence, intensity, abundance, and condition effect per locality.
- Table 2 (PDF p.7): Parasite abundance comparisons between host species.
- Fig. 1 (PDF p.3): Map of sampling sites.
- Fig. 2 (PDF p.6): Correlation plots of parasite abundance vs. condition.
- Fig. 3 (PDF p.7): Box plots of parasite abundances across host species.

#### C — Context

| Attribute | Detail | Source |
|-----------|--------|--------|
| Invasive species | *Cichla piquiti* (tucunaré), predatory cichlid | PDF p.2, Introduction |
| Native range | Tocantins River (Tocantins-Araguaia sub-basin, Amazonas) | PDF p.2, Sampling |
| Invaded range | Paraná River, Itaipu reservoir | PDF p.2, Sampling |
| Native comparators | *Hoplias malabaricus*, *Raphiodon vulpinus* (piscivorous natives in Paraná) | PDF p.2, Introduction |
| Ecosystem | Freshwater, reservoir systems | — |
| Introduction timing | Early 1990s | PDF p.2, Introduction |
| Study design | Observational/correlational, field-based | PDF p.2 |
| Sample sizes | 24 *C. piquiti* (Tocantins), 27 *C. piquiti* (Paraná), 27 *H. malabaricus*, 27 *R. vulpinus* | PDF p.2, Sampling |
| Sampling periods | October 2009 (Tocantins), March 2010 (Paraná) | PDF p.2, Sampling |
| Limitation | Single site per range, different sampling seasons | Acknowledged by authors, PDF p.2, p.6 |

#### E — Evidence

**Key findings:**

| Finding | Source | Type |
|---------|--------|------|
| Total endoparasite species identified: 10 (1 excluded as accidental). Per-locality richness did NOT differ: 7 in Tocantins, 7 in Paraná, 5 shared | PDF p.4, Results; p.6, Discussion; Table 1 | Extracted |
| Specialist cestodes were NOT lost in the invaded range (3 species present in both) | PDF pp.6–7, Discussion | Extracted |
| *S. megalodiscus* had significant negative effect on condition ONLY in native range (t=−3.06, P=0.004) | PDF p.4, Results; Table 1 | Extracted |
| *Austrodiplostomum* sp. negatively affected condition only in native range (t=−2.19, P=0.035) | PDF p.4, Results | Extracted — but authors note (p.8) only 3 fish parasitized in Tocantins (native range), each with 1 metacercaria, so biological significance questionable |
| *Contracaecum* sp. negatively affected condition in BOTH localities (t=−2.34, P=0.025, interaction GLM) and was more abundant in native range (t=3.96, P<0.001, condition model) | PDF p.4, Results; Fig. 2F | Extracted — note: t-values come from separate GLM models |
| *Contracaecum* sp. abundance did not differ between *C. piquiti* and native *H. malabaricus* in Paraná (U=296.5, P=0.229) | PDF p.4, Results; Table 2 | Extracted |
| Eye flukes more abundant in native *H. malabaricus* than in introduced *C. piquiti* (U=1656.5, P=0.007) | PDF p.4, Results; Fig. 3B | Extracted |

**Authors' conclusion:** "the present results do not support the ERH as a possible explanation for the success of *C. piquiti* in the new environment" but "the fact that *S. megalodicus* [sic; *megalodiscus* elsewhere in paper] only have significant negative effects on host condition in their native environment showed that perhaps the explanation for the invasion success is not the release from certain enemies *per se*, but the release from the effect of those enemies" and "it is not sufficient to look merely at the number of parasites infecting exotic hosts in their original and new areas; it is also important to look at the parasites' effects on host physiology and/or fitness" (PDF p.9, Discussion, final paragraphs).

**Verdict: MIXED — does NOT support classical ERH (parasites not fewer), but SUPPORTS a modified version: release from the *effect* of the enemy, not from the enemy itself.**

---

### 3.3 Tierney et al. (2020)

#### H — Hypothesis

The study tests three related research questions, all aspects of enemy release:
1. Is helminth diversity of common dace in Ireland reduced compared to its native range?
2. Have dace replaced lost diversity by acquiring local parasites?
3. Is there enhanced enemy release at the invasion front compared to the invasion core?

The authors define enemy release as: "Invasive species lose parasites in the process of invasion and tend to be less parasitized than conspecifics in the native range and sympatric native species in the invasive range" (PDF p.1, Abstract).

They also frame enemy release as a **spatiotemporal process** — not a single event, but continuing along invasion gradients, with enhanced release at the invasion front.

**Source references:**
- PDF p.1, Abstract: ERH definition.
- PDF p.2, Introduction, paragraph 6: "We aim to answer three main research questions."
- PDF p.2, Introduction, final paragraph: Prediction that helminth diversity should be lowest in Ireland, intermediate in Great Britain, highest in Continental Europe.

#### O — Operationalization

The study uses **two complementary methods:**

**1. Helminth community survey (empirical):**
| Variable | Definition | Source |
|----------|-----------|--------|
| Helminth taxonomic richness | Species/taxa count per fish and per site | PDF p.3, Methods |
| Prevalence | Proportion of hosts infected per taxon | PDF p.3, Methods |
| Intensity of infection | Parasites per infected host | PDF p.3, Methods |
| Simpson's Index of Diversity | Component community level | PDF p.3, Methods |
| Brillouin's Index of Diversity | Infracommunity level | PDF p.3, Methods |
| Aggregation | Mean-to-variance ratio | PDF p.3, Methods |

**Statistical methods:** Binomial GLMM (prevalence) and negative binomial GLMM (intensity) with invasion region and host length as fixed effects, subsite and year as random effects. R packages: glmmTMB, DHARMa, vegan. (PDF p.3, Methods.)

**2. Systematic literature review:**
| Variable | Definition | Source |
|----------|-----------|--------|
| Total helminth species recorded per region | Species count across European range | PDF p.3, Methods |
| Geographic distribution of records | Ireland, Great Britain, Nordics, Continental Europe | PDF p.4, Results |

**Search strategy:** Web of Science ((dace OR 'Leuciscus leuciscus') AND (parasit* OR helminth)), Google Scholar, NHM Host-Parasite database, reference checking. (PDF p.3, Methods.)

**Key tables and figures:**
- Table 1 (PDF p.3): Sample sizes and size ranges.
- Table 2 (PDF p.4): Community structure parameters.
- Table 3 (PDF p.5): Population biology parameters per helminth taxon.
- Fig. 1 (PDF p.6): Bar chart of total helminth species by region.

#### C — Context

| Attribute | Detail | Source |
|-----------|--------|--------|
| Species | Common dace, *Leuciscus leuciscus* (cyprinid) | PDF p.2, Introduction |
| Native range | Continental Europe (excluding Ireland, Spain, Italy, Greece) | PDF p.2, Introduction |
| Invaded range | Ireland — introduced from Great Britain in 1889 via accidental bait fish release | PDF p.2, Introduction |
| Invasion core | Munster Blackwater, County Cork (>120 years post-introduction) | PDF p.2, Methods |
| Invasion front | Upper River Barrow (invaded 1992, range spread ~90 km by 2015, <5 years post-colonization at sampling sites) | PDF p.2, Introduction and Methods |
| Ecosystem | Freshwater rivers | — |
| Study design | Observational field survey + systematic review; 'space-for-time' substitution | PDF p.2, Introduction |
| Sample size | 287 total (168 from front, 119 from core) | PDF pp.2–3; Table 1 |
| Sampling | Electrofishing, July–August 2015 and 2017 | PDF p.2, Methods |
| Ecological context | Ireland has depauperate fish fauna, no native cyprinids | PDF p.7, Discussion |

#### E — Evidence

**Survey findings:**

| Finding | Source | Type |
|---------|--------|------|
| Four helminth taxa recorded in Irish dace: *P. tereticollis* (Acanthocephala), *D. sagittata* (Monogenea), unidentified nematodes, unidentified digenean trematodes | PDF p.3, Results; Table 3 (p.5) | Extracted |
| Invasion front: only 1 species (*P. tereticollis*), present only in 2015 (3.7%), absent in 2017 | PDF pp.3–4, Results | Extracted |
| *P. tereticollis* prevalence significantly higher at core than front (Z=4.05, P<0.001) | PDF p.4, Results | Extracted |
| Intensity did not differ significantly between regions (Z=0.63, P=0.53) | PDF p.4, Results | Extracted |
| 82% of dace were uninfected | PDF p.4, Results | Extracted |
| Community diversity greater at core (higher richness, Brillouin's, Simpson's) | Table 2, PDF p.4 | Extracted |

**Systematic review findings:**

| Finding | Source | Type |
|---------|--------|------|
| 3 helminth species in Ireland vs. 24 in Great Britain vs. 84 in Continental Europe | PDF p.1, Abstract; p.4, Results; Fig. 1 (p.6) | Extracted |
| 443 records of 109 helminth species from 20 European countries | PDF p.4, Results | Extracted |
| No evidence of co-introduced novel helminths; all Irish dace helminths are considered native to Ireland | PDF pp.5–6, Discussion | Extracted |

**Authors' conclusion (Abstract, PDF p.1):** "Our results support the hypotheses that invasive populations are less parasitized than native populations and that more recently established populations host fewer parasites" and "invasive species may continue to experience release from parasites long after initial invasion."

**Authors' conclusion (Conclusions section, PDF p.7):** "Our findings provide evidence that not only do recently established populations host less diverse parasite communities, but that enemy release may persist in invasive populations long after establishment."

Authors acknowledge limitations: sampling effort bias, geographic coverage bias in systematic review (PDF p.5, Discussion).

**Verdict: SUPPORTS the ERH**, with the notable finding that enemy release persists much longer than expected (120+ years), and enhanced release at the invasion front.

---

## 4. Hi-K Workbook Annotations

### Workbook structure

| Sheet | Content | Rows |
|-------|---------|------|
| **Relevant papers** | 248 annotated studies, 40 columns | 12–292 |
| **Glossary** | Term definitions for the annotation schema | 9 rows |
| **Reviews** | 29 review/meta-analysis papers | — |
| **Theoretical papers** | 12 theoretical papers | — |

**Search methodology:** ISI Web of Science, keywords: `enemy release AND (alien OR exotic OR introduc* OR invas* OR naturali?ed OR nonindigenous OR non-ind...)`. Three search rounds: 2010-02-17 (192 hits), 2013-03-14 (390 hits, 2009–2013), 2016-11-15 (398 hits, 2013–2016).

### Sub-hypothesis code system

Decoded from data patterns across 248 entries:

| Code | Comparison | Indicator | Enemy type |
|------|-----------|-----------|------------|
| **HAI** | Aliens in native vs. invaded range | Infestation | No differentiation |
| **HAD** | Aliens in native vs. invaded range | Damage | No differentiation |
| **ANI** | Aliens vs. natives (in invaded range) | Infestation | No differentiation |
| **AND** | Aliens vs. natives (in invaded range) | Damage | No differentiation |
| **P HA** | Aliens in native vs. invaded range | Performance | No differentiation |
| **P AN** | Aliens vs. natives (in invaded range) | Performance | No differentiation |
| **P A** | Only aliens | Performance | No differentiation |
| **INiI** | Invasive vs. non-invasive aliens | Infestation | No differentiation |
| **INiD** | Invasive vs. non-invasive aliens | Damage | No differentiation |
| Suffix **g** | (as above) | (as above) | Generalists only |
| Suffix **s** | (as above) | (as above) | Specialists only |

**Indicator definitions (inferred from column headers and data patterns; the Glossary sheet defines evidence types, habitat, and replicates but does not contain explicit indicator definitions):**
- **Infestation:** Parasite counts (richness, prevalence, intensity, abundance).
- **Damage:** Actual harm caused by enemies.
- **Performance:** Host fitness, condition, or competitive performance in relation to parasitism.

**Verdict definitions:** Supported / Undecided / Questioned (no "contradicted" category).

### Annotations for our studies

#### Kvach & Stepien (2008) — Row 86

| Field | Value |
|-------|-------|
| Sub-hypothesis | HAI |
| Verdict | Supported |
| Comparison | Aliens in native and invaded range |
| Indicator | Infestation |
| Enemy type | No differentiation |
| Taxonomic focus | Fishes (2 species) |
| Species | *Apollonia melanostoma*, *Proterorhinus semilunaris* |
| Geographic focus | North America, Europe, Asia |
| Habitat | Freshwater |
| Study type | Observational or correlational |
| Realism | Field |
| Replicates | 0 (comment: "4 sampling areas in invaded range, comparison to data in native range") |
| Focal species | 2 |

**Interpretation:** The expert annotators classified this as a straightforward HAI test — comparing parasite infestation between native and invaded ranges of the same host species. Verdict: Supported.

#### Lacerda et al. (2013) — Rows 182, 183, 184

This study has **three separate entries** because it tests three different sub-hypotheses with different results:

**Row 182: ANI sub-hypothesis**
| Field | Value |
|-------|-------|
| Sub-hypothesis | ANI |
| Verdict | Undecided |
| Comparison | Aliens and natives |
| Indicator | Infestation |
| Species compared | *C. piquiti* (inv), *H. malabaricus*, *R. vulpinus* |

**Row 183: HAI sub-hypothesis**
| Field | Value |
|-------|-------|
| Sub-hypothesis | HAI |
| Verdict | Questioned |
| Comparison | Aliens in native and invaded range |
| Indicator | Infestation |
| Species compared | *Cichla piquiti* |

**Row 184: P HA sub-hypothesis**
| Field | Value |
|-------|-------|
| Sub-hypothesis | P HA |
| Verdict | Supported |
| Comparison | Aliens in native and invaded range |
| Indicator | Performance |
| Species compared | *Cichla piquiti* |

**Interpretation:** The expert annotators recognized that this paper tests the ERH at multiple levels and that the evidence differs by sub-hypothesis. The infestation-based tests (ANI, HAI) produce Undecided or Questioned verdicts, while the performance-based test (P HA) is Supported. This directly reflects the paper's key finding: "release not from the enemy, but from its effects."

**This triple annotation is scientifically important.** It demonstrates that a single study can produce different verdicts depending on which aspect of the ERH is being tested. This must be preserved in the application — collapsing three entries into one would lose critical information.

#### Tierney et al. (2020) — NOT PRESENT

Confirmed absent from the workbook. The last search round was 2016-11-15; this paper was published in 2020.

**Our classification (following the Hi-K schema):**
| Field | Our annotation |
|-------|---------------|
| Sub-hypothesis | HAI (primary) |
| Verdict | Supported |
| Comparison | Aliens in native and invaded range |
| Indicator | Infestation |
| Enemy type | No differentiation |
| Species | *Leuciscus leuciscus* |
| Geographic focus | Europe |
| Habitat | Freshwater |
| Study type | Observational or correlational |
| Realism | Field |
| Focal species | 1 |

**Additional sub-hypothesis (not standard in Hi-K):** This study also tests an invasion-gradient hypothesis (front vs. core within the invaded range), which does not map cleanly to any Hi-K code. We note this as an extension.

**Attribution:** This annotation is **our classification**, not an expert annotation. This distinction must be preserved in the application.

### Verdict distributions for relevant sub-hypothesis codes

| Code | Total entries | Supported | Questioned | Undecided |
|------|:---:|:---:|:---:|:---:|
| HAI | 33 | 20 (61%) | 7 (21%) | 6 (18%) |
| ANI | 50 | 23 (46%) | 15 (30%) | 12 (24%) |
| P HA | 16 | 7 (44%) | 3 (19%) | 6 (38%) |
| P AN | 26 | 2 (8%) | 20 (77%) | 4 (15%) |
| HAD | 26 | 17 (65%) | 6 (23%) | 3 (12%) |
| AND | 49 | 23 (47%) | 18 (37%) | 8 (16%) |

**Notable pattern:** HAI and HAD (home-away comparisons) are most often Supported. P AN (performance comparison between aliens and natives) is overwhelmingly Questioned (77%). This broader context is relevant for understanding where our three studies sit within the ERH evidence landscape.

---

## 5. Cross-Study Comparison

### How the three studies differ

| Dimension | Kvach & Stepien (2008) | Lacerda et al. (2013) | Tierney et al. (2020) |
|-----------|----------------------|----------------------|----------------------|
| **Host species** | Round goby, Tubenose goby (Gobiidae) | *Cichla piquiti* (Cichlidae) | Common dace (Cyprinidae) |
| **Enemy type** | Metazoan parasites (all groups) | Endoparasites | Helminths |
| **Native range** | Ponto-Caspian basin | Tocantins River, Brazil | Continental Europe |
| **Invaded range** | Great Lakes, North America | Paraná River, Brazil | Ireland |
| **Time since invasion** | ~16 years (1990→2006) | ~20 years (early 1990s→2009–10) | 131 years (1889→2020), plus invasion front <5 years |
| **Comparison type** | Native vs. invaded range (via literature) | Native vs. invaded range (direct sampling) + aliens vs. natives in invaded range | Native vs. invaded (via systematic review) + invasion front vs. core |
| **What is measured** | Parasite richness, prevalence, intensity, abundance, faunal similarity | Parasite richness, prevalence, intensity, abundance, **plus host condition** | Helminth richness, prevalence, intensity, diversity indices |
| **Performance measured?** | No | Yes (relative condition factor) | No |
| **ERH supported?** | Yes | Partially — not for parasite numbers, yes for parasite effects | Yes |
| **Hi-K sub-hypothesis** | HAI | ANI + HAI + P HA | HAI (our annotation) |

### What they agree on

1. All three study freshwater fish parasitology in an invasion context.
2. All compare parasite communities between native and invaded contexts.
3. All use standard parasitological metrics (prevalence, intensity, richness).
4. Kvach (2008) and Tierney (2020) find clear evidence for reduced parasite diversity in invaded range → both support classical ERH.

### Where they diverge

1. **Lacerda (2013) finds no reduction in parasite richness** — the same number of species in both ranges. This directly contradicts the classical ERH operationalization used by the other two studies.
2. **Lacerda (2013) measures parasite effects on host**, which the other two do not. This reveals a different form of enemy release (reduced parasite effects, not reduced parasite numbers).
3. **Tierney (2020) adds a spatiotemporal dimension** (invasion front vs. core) that the other two lack, showing that release is enhanced at the invasion front and may persist for >120 years.
4. **Kvach (2008) uses literature-based comparison** for the native range (not direct sampling), while Lacerda (2013) sampled both ranges directly and Tierney (2020) used a combination of direct survey and systematic review.

---

## 6. Measurement vs. Meaning Differences

This section addresses Task 4 of the assignment: distinguishing differences in measurement from genuine differences in the meaning of the hypothesis.

### Meaning differences (different interpretation of what ERH predicts)

These are differences in what the studies consider the hypothesis to mean:

**Difference 1: What constitutes "enemy release"**

| Study | What "enemy release" means | Consequence |
|-------|---------------------------|-------------|
| Kvach (2008) | Fewer parasite *species* in invaded range | ERH = reduced parasite diversity |
| Lacerda (2013) | Reduced parasite *effects on host fitness* (not necessarily fewer parasites) | ERH = reduced parasite impact, even if parasite numbers are the same |
| Tierney (2020) | Fewer parasite species in invaded range (like Kvach) | ERH = reduced parasite diversity |

This is the most significant difference across the three studies. Kvach and Tierney share one interpretation (fewer enemies = release). Lacerda proposes a different interpretation (same enemies, less harm = release). This is a **meaning difference** — the studies disagree about what the hypothesis predicts.

**Difference 2: What counts as the "cause" in the causal claim**

| Study | Causal mechanism | Evidence design |
|-------|-----------------|----------------|
| Kvach (2008) | Enemies are *absent* → host succeeds | Compare presence/absence of parasites between ranges |
| Lacerda (2013) | Enemies have *less effect* → host succeeds | Compare parasite-condition relationship between ranges |
| Tierney (2020) | Enemies are *absent* → host succeeds, and this persists spatiotemporally | Compare diversity across invasion gradient |

Kvach and Tierney test whether enemies are absent. Lacerda tests whether enemies, even if present, have diminished effects. These are different causal mechanisms under the same umbrella hypothesis.

**Difference 3: Scope of comparisons tested**

| Study | Comparison | Hi-K sub-hypothesis |
|-------|-----------|-------------------|
| Kvach (2008) | Same species, different ranges | HAI |
| Lacerda (2013) | Same species different ranges AND invader vs. native species in invaded range | HAI + ANI |
| Tierney (2020) | Same species, different ranges + invasion gradient | HAI |

Lacerda tests both HAI and ANI, adding a dimension the others lack. The ANI comparison asks whether the invader has fewer parasites than co-occurring natives in the invaded range — a different question from whether the invader has fewer parasites than conspecifics in the native range. This is a **scope difference** rather than a pure meaning difference: all three studies share the HAI comparison, but Lacerda broadens the scope to include ANI. The underlying hypothesis (ERH) encompasses both predictions, and testing additional predictions does not change the meaning of the hypothesis itself.

### Measurement differences (same concept, different metrics)

These are differences in how the studies measure the same underlying construct:

**Difference 4: Parasite diversity metrics**

| Study | Diversity metric |
|-------|-----------------|
| Kvach (2008) | Species richness (count), Czekanowski-Sørensen Index (faunal similarity) |
| Lacerda (2013) | Infracommunity richness, prevalence, mean intensity, abundance |
| Tierney (2020) | Taxonomic richness, Simpson's Index, Brillouin's Index |

All three measure "how many parasites" but use different mathematical formulations. This is a measurement difference — the concept is the same (parasite diversity), the operationalization differs.

**Difference 5: Comparison method for native range**

| Study | How native range data is obtained |
|-------|-----------------------------------|
| Kvach (2008) | Published literature from Ponto-Caspian region |
| Lacerda (2013) | Direct field sampling in both ranges (but single site per range, different seasons) |
| Tierney (2020) | Systematic literature review across European range |

The construct being measured is the same (parasite community in native vs. invaded range), but the data collection methods differ. This affects comparability and reliability but does not change what is being tested.

**Difference 6: Taxonomic scope of parasites examined**

| Study | Parasites examined |
|-------|--------------------|
| Kvach (2008) | All metazoan parasites (ectoparasites and endoparasites) |
| Lacerda (2013) | Endoparasites only (ectoparasites excluded) |
| Tierney (2020) | Helminths only (a subset of endoparasites) |

Different taxonomic windows on the same host-parasite relationship. A measurement difference — the concept is "parasitic enemies" but the scope varies.

### Summary

| # | Difference | Type | Why |
|---|-----------|------|-----|
| 1 | What counts as "enemy release" (fewer enemies vs. less enemy effect) | **Meaning** | Different predictions about what the ERH claims |
| 2 | Causal mechanism (absence vs. reduced effect) | **Meaning** | Different causal pathways being tested |
| 3 | Scope of comparisons tested (HAI only vs. HAI + ANI) | **Scope** | Different breadth of predictions tested; shared HAI core |
| 4 | Diversity metrics (species count vs. indices vs. similarity) | Measurement | Same concept, different math |
| 5 | Native range data source (literature vs. direct sampling vs. systematic review) | Measurement | Same comparison, different data collection |
| 6 | Parasite taxonomic scope (all metazoan vs. endoparasites vs. helminths) | Measurement | Same enemy concept, different scope |

---

## 7. Evidence and Source-Reference Inventory

### Kvach & Stepien (2008)

| # | Claim | PDF page | Printed page | Section | Table/Figure |
|---|-------|----------|-------------|---------|-------------|
| K1 | ERH hypothesis statement | 1 | 23 | Abstract | — |
| K2 | ERH framing with Torchin et al. (2003) | 2 | 24 | Introduction | — |
| K3 | Sampling: 75 round goby + 10 tubenose, 4 localities, Oct–Nov 2006 | 2 | 24 | Materials and Methods | Fig. 1 |
| K4 | Parasitological indices defined (P, MI, A, ICS) | 3 | 25 | Materials and Methods | — |
| K5 | Most parasites are larval stages | 3 | 25 | Results | — |
| K6 | Lake Huron gobies parasite-free (n=15) | 3 | 25 | Results | Table 1 |
| K7 | Full parasite community data per locality | 4–5 | 26–27 | — | Table 1 |
| K8 | Comparative fauna across time periods | 6 | 28 | — | Table 2 |
| K9 | No trend toward increasing parasitism | 8 | 30 | Discussion | — |
| K10 | 22 species total (Great Lakes, cumulative) vs. 72 (native Black Sea) for round goby; 10 in present study | 1, 9, 10 | 23, 31, 32 | Abstract, Discussion, Summary | — |
| K11 | Goby-specific parasites absent in Great Lakes | 10 | 32 | Discussion | — |
| K12 | ICS similarity comparisons | 9 | 31 | — | Table 3 |
| K13 | Summary and conclusions — support for ERH | 11 | 33 | Summary and Conclusions | — |

**DOI:** 10.3394/0380-1330(2008)34[23:MPOIRA]2.0.CO;2

### Lacerda et al. (2013)

| # | Claim | PDF page | Section | Table/Figure |
|---|-------|----------|---------|-------------|
| L1 | ERH framing with Keane & Crawley (2002) predictions | 1 | Introduction | — |
| L2 | Two-scale approach (Colautti et al. 2006) | 2 | Introduction | — |
| L3 | Specific predictions stated | 2 | Introduction (final para) | — |
| L4 | Species and invasion history | 2 | Introduction | — |
| L5 | Sampling: 51 fish, two localities, Oct 2009 / Mar 2010 | 2 | Sampling | Fig. 1 |
| L6 | Condition factor method (Le Cren 1951) | 2 | Sampling | — |
| L7 | Statistical methods (GLM, GLZ, model selection) | 3–4 | Data analyses | — |
| L8 | Parasite species list with prevalence, intensity, abundance, condition effect | 5 | Results | Table 1 |
| L9 | *S. megalodiscus* negative on condition in native only (t=−3.06, P=0.004) | 4 | Results | Table 1 |
| L10 | *Contracaecum* negative on condition in both (t=−2.34, P=0.025) but more abundant in native (t=3.96, P<0.001) | 4 | Results | Fig. 2F |
| L11 | *Contracaecum* not different between invader and native in Paraná (U=296.5, P=0.229) | 4 | Results | Table 2 |
| L12 | Eye flukes higher in native host (U=1656.5, P=0.007) | 4 | Results | Fig. 3B |
| L13 | Total richness did not differ between native and invaded | 6 | Discussion | — |
| L14 | Specialist cestodes maintained in invaded range | 6–7 | Discussion | — |
| L15 | "Release from effect of the enemy" framing | 7–8 | Discussion | — |
| L16 | Conclusion: classical ERH not supported, modified version proposed | 9 | Discussion (final para) | — |

### Tierney et al. (2020)

| # | Claim | PDF page | Section | Table/Figure |
|---|-------|----------|---------|-------------|
| T1 | ERH definition | 1 | Abstract | — |
| T2 | Three research questions | 2 | Introduction (para 6) | — |
| T3 | Prediction: Ireland < GB < Continental Europe | 2 | Introduction (final para) | — |
| T4 | Introduction of dace to Ireland in 1889 | 2 | Introduction | — |
| T5 | Invasion of River Barrow in 1992 | 2 | Introduction | — |
| T6 | Sample sizes (n=287; 168 front, 119 core) | 2–3 | Methods | Table 1 |
| T7 | Statistical methods (binomial GLMM, negative binomial GLMM) | 3 | Methods | — |
| T8 | Systematic review search strategy | 3 | Methods | — |
| T9 | Four helminth taxa recorded in Irish dace | 3 | Results | — |
| T10 | Front: only *P. tereticollis* (1 species) | 3–4 | Results | — |
| T11 | 82% of dace uninfected | 4 | Results | — |
| T12 | *P. tereticollis* prevalence higher at core (Z=4.05, P<0.001) | 4 | Results | — |
| T13 | Intensity not different between regions (Z=0.63, P=0.53) | 4 | Results | — |
| T14 | Community diversity parameters | 4 | Results | Table 2 |
| T15 | Population biology per helminth | 5 | Results | Table 3 |
| T16 | Systematic review: 3 Ireland / 24 GB / 84 Continental Europe | 4 | Results | Fig. 1 (p.6) |
| T17 | 443 records, 109 species, 20 countries | 4 | Results | — |
| T18 | No co-introduced helminths | 5–6 | Discussion | — |
| T19 | Ireland depauperate fish fauna context | 7 | Discussion | — |
| T20 | Conclusions: enemy release supported, persists long-term | 7 | Conclusions | — |
| T21 | Systematic review limitations acknowledged | 5 | Discussion | — |

---

## 8. Missing Information and Unresolved Questions

### Critical issues

1. **Kvach (2008) DOI resolved.** DOI: 10.3394/0380-1330(2008)34[23:MPOIRA]2.0.CO;2 (verified via BioOne and ScienceDirect). **Resolved.**

2. **Kvach (2008) PDF is image-based (scanned).** PyMuPDF extracts zero text characters. The pipeline's `extract_text.py` will need either OCR (Tesseract), a text-based PDF from the publisher, or manual text entry. **Action required: decide approach.**

3. **Page number mapping for Kvach.** Printed page numbers (23–35) differ from PDF page numbers (1–13). Both must be tracked. The source references above use both. The application should display printed page numbers for user-facing references.

### Verification items

4. **Lacerda (2013) — *Austrodiplostomum* finding:** The authors note that only 3 fish were parasitized in Paraná, so the biological significance of the negative condition effect is unclear. This nuance should be preserved in the application.

5. **Lacerda (2013) — single site per range, different seasons.** The authors acknowledge this limitation. It affects the strength of the biogeographical comparison. Should be noted in the application.

6. **Tierney (2020) — systematic review limitations.** The authors acknowledge sampling effort bias and geographic coverage bias. The 3/24/84 species comparison is affected by uneven research effort across regions. Should be noted.

7. **Tierney (2020) — Hi-K annotation is ours, not expert.** We classified it as HAI/Supported. This may differ from what an expert annotator would assign. The invasion-gradient component has no Hi-K code.

### Open questions

8. **Sub-hypothesis code definitions:** The Hi-K workbook does not include explicit definitions for each code. We decoded the system from data patterns (Section 4). This interpretation should be verified against Hi Knowledge documentation if accessible.

9. **Should the application present sub-hypothesis codes (HAI, ANI, P HA)?** These are scientifically informative but add jargon. Decision: probably yes, with clear explanations, since they come from the expert workbook and directly illustrate how the ERH fragments into testable sub-claims.

10. **How to handle the Kvach reference quality.** Some page numbers from the scanned PDF extraction may be uncertain. Each should be verified against the printed page numbers visible in the scan.

---

## 9. Recommended Data Fields

Based on this audit, the structured data model should include:

### Per-study fields

```
Citation: authors, year, title, journal, volume, pages, doi
Color: consistent study color for the UI

HOCE:
  H — Hypothesis:
    summary (one sentence)
    detail (full framing)
    sub_hypotheses_tested (list of Hi-K codes, e.g., ["HAI"])
    source_ref (page, section)

  O — Operationalization:
    summary
    detail
    variables (list of {name, description, source_ref})
    methods (description)
    indicator_type ("infestation" | "performance" | "both")
    source_ref

  C — Context:
    summary
    species (scientific name, common name, role: invasive/native)
    native_range
    invaded_range
    ecosystem
    study_design
    sample_size
    invasion_timeline
    limitations (list)
    source_ref

  E — Evidence:
    summary
    verdict ("supports" | "contradicts" | "mixed" | "neutral")
    findings (list of {statement, attribution, source_ref})
    author_conclusion (text, source_ref)

Hi-K annotations (per sub-hypothesis, may be multiple per study):
  sub_hypothesis_code
  verdict
  comparison_type
  indicator
  enemy_type
  annotation_source ("expert" | "our_classification")
```

### Comparison fields

```
differences (list of):
  dimension (e.g., "What counts as enemy release")
  per_study_values (kvach2008, lacerda2013, tierney2020)
  type ("measurement" | "meaning")
  explanation
```

### Hypothesis fields

```
name, abbreviation, definition
source (name, url)
sub_hypotheses (list of {code, description})
predictions (list)
context
excel_file reference
```

### Key design decisions for the data model

- **Lacerda must have multiple Hi-K annotation entries** (3 sub-hypotheses with different verdicts). Do not collapse to a single entry.
- **Tierney's Hi-K annotation must be marked as "our_classification"**, not "expert".
- **Source references use printed page numbers** for user-facing display, with PDF page numbers stored separately for internal verification.
- **Attribution is per-finding**, not per-section — each finding's attribution type (extracted / author_conclusion / expert_annotation / our_comparison) is stored individually.
- **Limitations are stored per-study** in the context section, not hidden in footnotes.

---

## 10. Corrections Applied (Revision 2, 2026-12-23)

The following corrections were made after systematic verification of the original audit against source materials.

| # | Section | Original claim | Correction | Source |
|---|---------|---------------|-----------|--------|
| C1 | §2, Kvach | DOI: "[not visible]" | DOI: 10.3394/0380-1330(2008)34[23:MPOIRA]2.0.CO;2 | BioOne, ScienceDirect |
| C2 | §3.1 E, K10 | "10 parasite species in Great Lakes" | 22 total across all Great Lakes studies (10 in present study) | Abstract p.23; Summary p.32 |
| C3 | §3.1 E | "Tubenose goby: 2 species (Great Lakes)" | 7 species known from Great Lakes | Abstract p.23; Summary p.32 |
| C4 | §3.1 O | Historical data: "Muzzall et al. 1995, Camp et al. 1999" | Added Pronin et al. 1997 | Methods p.25 |
| C5 | §3.1 E | Authors' conclusion quote truncated | Completed: added "in the Great Lakes" and "which merits further investigation" | Summary p.33 |
| C6 | §3.2 E | "7 species in each" | Clarified: 10 total identified, 1 excluded as accidental, 7 per locality, 5 shared | Results p.4; Table 1 p.5 |
| C7 | §3.2 E | Austrodiplostomum: "only 3 fish parasitized in Paraná" | Corrected: 3 fish parasitized in Tocantins (native range), not Paraná | Discussion p.8; Table 1 p.5 |
| C8 | §3.2 E | Contracaecum t-values presented as one analysis | Noted: t=−2.34 (interaction GLM) and t=3.96 (condition model) are from separate GLM models | Results p.4 |
| C9 | §3.2 E | Authors' conclusion uses "S. megalodicus" | Added [sic] note; correct spelling is *S. megalodiscus* (Table 1, Methods); "megalodicus" is an apparent typo in the published paper's conclusion | p.5 vs p.9 |
| C10 | §3.3 E | Authors' conclusion attributed to "Abstract" only | Added separate Conclusions section wording from PDF p.7 | Conclusions p.7 |
| C11 | §4 | "Indicator definitions (from Glossary)" | Corrected: Glossary sheet defines evidence types, habitat, replicates — not indicator categories. Indicator definitions inferred from column headers and data patterns | Glossary sheet verified |
| C12 | §6 | Difference 3 classified as "Meaning" | Reclassified as "Scope" — all three studies share HAI; Lacerda adds ANI as additional breadth, not a different interpretation of the hypothesis | — |
