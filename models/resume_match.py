"""
resume_match.py
----------------
Core matching logic: computes semantic similarity between a resume
and a job description using Sentence-Transformers embeddings, blends
it with keyword/skill overlap, and derives a heuristic ATS score.
"""

import re
from dataclasses import dataclass, field
from functools import lru_cache
from typing import List

from sklearn.metrics.pairwise import cosine_similarity

from config import ATS_WEIGHTS, EMBEDDING_MODEL_NAME, SEMANTIC_WEIGHT, SKILL_WEIGHT
from utils.skill_extractor import find_matching_skills, find_missing_skills


@dataclass
class MatchResult:
    match_score: float                 # 0-100, overall resume <-> JD fit
    semantic_similarity: float         # 0-100
    skill_overlap_ratio: float         # 0-100
    matching_skills: List[str] = field(default_factory=list)
    missing_skills: List[str] = field(default_factory=list)
    ats_score: float = 0.0             # 0-100
    strengths: List[str] = field(default_factory=list)
    weaknesses: List[str] = field(default_factory=list)
    suggestions: List[str] = field(default_factory=list)


@lru_cache(maxsize=1)
def _load_embedding_model():
    """Lazily load and cache the Sentence-Transformers model."""
    from sentence_transformers import SentenceTransformer
    return SentenceTransformer(EMBEDDING_MODEL_NAME)


def compute_semantic_similarity(text_a: str, text_b: str) -> float:
    """
    Return cosine similarity between the embeddings of two texts,
    scaled to a 0-100 range.
    """
    if not text_a.strip() or not text_b.strip():
        return 0.0

    model = _load_embedding_model()
    embeddings = model.encode([text_a, text_b])
    similarity = cosine_similarity([embeddings[0]], [embeddings[1]])[0][0]
    # cosine_similarity returns a numpy float32/float64 scalar. Casting to a
    # native Python float before rounding avoids ugly floating-point noise
    # like 21.440000534057617 when the value is later formatted as a string.
    similarity = float(similarity)
    # Cosine similarity for sentence embeddings is typically in [0, 1]
    # but can dip slightly negative; clamp defensively.
    similarity = max(0.0, min(1.0, similarity))
    return round(similarity * 100, 2)


def compute_skill_overlap(resume_text: str, jd_text: str) -> float:
    """Return the % of job-description skills that appear in the resume."""
    matching = find_matching_skills(resume_text, jd_text)
    missing = find_missing_skills(resume_text, jd_text)
    total = len(matching) + len(missing)
    if total == 0:
        return 0.0
    return round((len(matching) / total) * 100, 2)


def estimate_ats_score(resume_text: str) -> float:
    """
    Heuristic ATS-friendliness score. This is NOT a substitute for a
    real Applicant Tracking System — it approximates common
    parseability signals recruiters and ATS tools care about.
    """
    score = 0.0
    lower = resume_text.lower()

    # 1. Contact info present (email / phone pattern)
    has_email = bool(re.search(r"[\w.+-]+@[\w-]+\.[\w.-]+", resume_text))
    has_phone = bool(re.search(r"(\+?\d[\d\-\s()]{8,}\d)", resume_text))
    if has_email or has_phone:
        score += ATS_WEIGHTS["has_contact_info"]

    # 2. Standard section headers
    standard_sections = ["experience", "education", "skills", "projects", "summary"]
    present_sections = sum(1 for s in standard_sections if s in lower)
    score += ATS_WEIGHTS["has_standard_sections"] * (present_sections / len(standard_sections))

    # 3. Keyword density (rough proxy: unique word ratio isn't ideal,
    #    so we just check the resume isn't keyword-stuffed or empty)
    word_count = len(resume_text.split())
    if 150 <= word_count <= 1200:
        score += ATS_WEIGHTS["keyword_density"]
    elif word_count > 0:
        score += ATS_WEIGHTS["keyword_density"] * 0.5

    # 4. Reasonable length (avoid 1-page-too-sparse or 10-page resumes)
    if 200 <= word_count <= 1000:
        score += ATS_WEIGHTS["reasonable_length"]
    elif word_count > 0:
        score += ATS_WEIGHTS["reasonable_length"] * 0.5

    # 5. No unusual formatting artifacts (tables/columns often extract
    #    as garbled text with excessive tabs / broken spacing)
    weird_char_ratio = len(re.findall(r"[^\x00-\x7F]", resume_text)) / max(len(resume_text), 1)
    if weird_char_ratio < 0.02:
        score += ATS_WEIGHTS["no_unusual_formatting"]

    return round(min(score, 100.0), 2)


def _derive_strengths_weaknesses(result: MatchResult) -> None:
    """Populate strengths / weaknesses / suggestions in-place on the result."""
    strengths, weaknesses, suggestions = [], [], []

    if result.semantic_similarity >= 70:
        strengths.append("Strong overall alignment between resume content and job description.")
    elif result.semantic_similarity < 40:
        weaknesses.append("Resume content is only loosely related to the job description's focus.")
        suggestions.append("Rewrite your summary/experience bullets to mirror the language used in the job posting.")

    if result.matching_skills:
        strengths.append(
            f"Matches {len(result.matching_skills)} key skill(s) required by the role: "
            + ", ".join(result.matching_skills[:8]) + ("..." if len(result.matching_skills) > 8 else "")
        )

    if result.missing_skills:
        weaknesses.append(
            f"Missing {len(result.missing_skills)} skill(s) mentioned in the job description: "
            + ", ".join(result.missing_skills[:8]) + ("..." if len(result.missing_skills) > 8 else "")
        )
        suggestions.append(
            "Consider adding relevant projects, certifications, or coursework that demonstrate: "
            + ", ".join(result.missing_skills[:5])
        )

    if result.ats_score < 60:
        weaknesses.append("Resume formatting may not be fully ATS-friendly.")
        suggestions.append("Use standard section headers (Experience, Education, Skills), avoid tables/columns, and include clear contact info.")
    else:
        strengths.append("Resume structure looks ATS-friendly.")

    if not strengths:
        strengths.append("No strong standout matches detected yet — consider tailoring the resume further.")
    if not suggestions:
        suggestions.append("Keep tailoring bullet points to closely mirror the job description's key terms.")

    result.strengths = strengths
    result.weaknesses = weaknesses
    result.suggestions = suggestions


def match_resume_to_job(resume_text: str, job_description_text: str) -> MatchResult:
    """
    Full pipeline: semantic similarity + skill overlap + ATS score +
    strengths/weaknesses/suggestions, bundled into a MatchResult.
    """
    semantic_similarity = compute_semantic_similarity(resume_text, job_description_text)
    skill_overlap = compute_skill_overlap(resume_text, job_description_text)
    ats_score = estimate_ats_score(resume_text)

    overall = (SEMANTIC_WEIGHT * semantic_similarity) + (SKILL_WEIGHT * skill_overlap)

    result = MatchResult(
        match_score=round(overall, 2),
        semantic_similarity=semantic_similarity,
        skill_overlap_ratio=skill_overlap,
        matching_skills=find_matching_skills(resume_text, job_description_text),
        missing_skills=find_missing_skills(resume_text, job_description_text),
        ats_score=ats_score,
    )
    _derive_strengths_weaknesses(result)
    return result
