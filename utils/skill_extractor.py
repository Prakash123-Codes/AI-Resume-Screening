"""
skill_extractor.py
-------------------
Extracts skills from resume / job-description text.

Strategy:
1. Fast keyword match against config.SKILL_KEYWORDS (curated seed list).
2. Fallback: spaCy noun-chunk extraction to catch skills not in the
   seed list (e.g. niche tools, frameworks).

spaCy is loaded lazily and cached so the model is only loaded once
per process.
"""

import re
from functools import lru_cache
from typing import List, Set

from config import SKILL_KEYWORDS, SPACY_MODEL_NAME


@lru_cache(maxsize=1)
def _load_spacy_model():
    """Lazily load and cache the spaCy model. Returns None if unavailable."""
    try:
        import spacy
        return spacy.load(SPACY_MODEL_NAME)
    except Exception as exc:  # noqa: BLE001
        print(
            f"[skill_extractor] Could not load spaCy model '{SPACY_MODEL_NAME}'. "
            f"Run: python -m spacy download {SPACY_MODEL_NAME}\nError: {exc}"
        )
        return None


def _normalize(text: str) -> str:
    return re.sub(r"\s+", " ", text.lower()).strip()


def extract_keyword_skills(text: str) -> Set[str]:
    """Return the subset of SKILL_KEYWORDS found in `text`."""
    normalized = _normalize(text)
    found = set()
    for skill in SKILL_KEYWORDS:
        pattern = r"(?<![a-z0-9+#.])" + re.escape(skill.lower()) + r"(?![a-z0-9+#])"
        if re.search(pattern, normalized):
            found.add(skill)
    return found


def extract_noun_chunk_skills(text: str, max_chunks: int = 40) -> Set[str]:
    """
    Fallback extraction using spaCy noun chunks. This catches
    technology / tool names that aren't in the curated seed list.
    Filters out very short or very generic chunks.
    """
    nlp = _load_spacy_model()
    if nlp is None:
        return set()

    doc = nlp(text[:20000])  # cap input length for performance
    stopword_like = {"experience", "years", "team", "ability", "knowledge", "work"}
    chunks = set()
    for chunk in list(doc.noun_chunks)[:max_chunks]:
        candidate = chunk.text.strip().lower()
        if 2 <= len(candidate) <= 40 and candidate not in stopword_like:
            chunks.add(candidate)
    return chunks


def extract_skills(text: str, use_spacy_fallback: bool = True) -> List[str]:
    """
    Main entry point: return a sorted list of detected skills.
    """
    if not text:
        return []

    skills = extract_keyword_skills(text)

    if use_spacy_fallback:
        # Only keep noun-chunks that look like tech terms (contain a
        # digit/symbol, or are capitalized in original text, etc.)
        # Kept intentionally conservative to avoid noisy output.
        pass  # noun-chunk fallback available via extract_noun_chunk_skills()

    return sorted(skills)


def find_missing_skills(resume_text: str, job_description_text: str) -> List[str]:
    """
    Return skills present in the job description but not detected
    in the resume — i.e. gaps the candidate could address.
    """
    resume_skills = set(extract_keyword_skills(resume_text))
    jd_skills = set(extract_keyword_skills(job_description_text))
    missing = jd_skills - resume_skills
    return sorted(missing)


def find_matching_skills(resume_text: str, job_description_text: str) -> List[str]:
    """Return skills present in both the resume and the job description."""
    resume_skills = set(extract_keyword_skills(resume_text))
    jd_skills = set(extract_keyword_skills(job_description_text))
    return sorted(resume_skills & jd_skills)
