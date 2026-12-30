"""Pydantic models for EcoAIRE pipeline output."""

from typing import List, Literal, Optional

from pydantic import BaseModel


class SourceRef(BaseModel):
    pdf_page_index: int  # 0-based: first PDF page = 0
    printed_page: Optional[str] = None
    section: Optional[str] = None
    table: Optional[str] = None
    figure: Optional[str] = None
    quote: Optional[str] = None


class Finding(BaseModel):
    id: Optional[str] = None
    statement: str
    attribution: Literal[
        "extracted", "author_conclusion",
        "expert_annotation", "our_comparison"
    ]
    source_refs: List[SourceRef]


class Variable(BaseModel):
    name: str
    description: str
    source_refs: List[SourceRef]


class HoceComponent(BaseModel):
    summary: str
    detail: str
    source_refs: List[SourceRef]


class Species(BaseModel):
    scientific_name: str
    common_name: Optional[str] = None
    role: str


class HikAnnotation(BaseModel):
    hypothesis_id: str
    sub_hypothesis: str
    verdict: str
    comparison: str
    indicator: str
    enemy_type: str
    annotation_source: Literal["expert", "our_classification"]
    workbook_file: Optional[str] = None
    workbook_sheet: Optional[str] = None
    workbook_row: Optional[int] = None


class HoceAnalysis(BaseModel):
    hypothesis_id: str
    hypothesis: HoceComponent
    operationalization: HoceComponent
    variables: List[Variable]
    methods: str
    indicator_type: str
    context: HoceComponent
    evidence: HoceComponent
    verdict: Literal["supports", "contradicts", "mixed", "neutral", "not_tested"]
    verdict_rationale: Optional[str] = None
    findings: List[Finding]
    author_conclusions: List[Finding]


class Study(BaseModel):
    id: str
    color: str
    authors: str
    year: int
    title: str
    journal: Optional[str] = None
    volume: Optional[str] = None
    pages: Optional[str] = None
    doi: Optional[str] = None
    species: List[Species] = []
    native_range: Optional[str] = None
    invaded_range: Optional[str] = None
    ecosystem: Optional[str] = None
    study_design: Optional[str] = None
    sample_size: Optional[str] = None
    invasion_timeline: Optional[str] = None
    limitations: List[str] = []
    hoce_analyses: List[HoceAnalysis] = []
    hik_annotations: List[HikAnnotation] = []


class StudyValue(BaseModel):
    study_id: str
    value: str
    status: Literal[
        "applicable", "not_applicable",
        "not_reported", "unclear"
    ] = "applicable"
    source_refs: List[SourceRef] = []
    finding_ids: List[str] = []


class Comparison(BaseModel):
    id: str
    hypothesis_id: str
    dimension: str
    type: Literal["meaning", "scope", "measurement", "methodological"]
    per_study: List[StudyValue]
    explanation: str
    source_refs: List[SourceRef]
    verified: bool = False


class SubHypothesis(BaseModel):
    code: str
    comparison: str
    indicator: str
    description: str


class Hypothesis(BaseModel):
    id: str
    name: str
    abbreviation: str
    definition: str
    source_name: str
    source_url: str
    sub_hypotheses: List[SubHypothesis]
    predictions: List[str]


class PipelineOutput(BaseModel):
    hypotheses: List[Hypothesis]
    studies: List[Study]
    comparisons: List[Comparison]
