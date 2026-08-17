"""
config.py
---------
Central configuration for the AI Resume Screening app.
Keep secrets (API keys, tokens) OUT of this file — use environment
variables or a local .env file (already excluded via .gitignore) instead.
"""

import os

# ------------------------------------------------------------------
# App metadata
# ------------------------------------------------------------------
APP_TITLE = "AI Resume Screening"
APP_ICON = "🧠"
APP_LAYOUT = "wide"

# ------------------------------------------------------------------
# NLP / Model settings
# ------------------------------------------------------------------
# Sentence-Transformers model used for semantic similarity between
# the resume text and the job description.
EMBEDDING_MODEL_NAME = os.getenv("EMBEDDING_MODEL_NAME", "all-MiniLM-L6-v2")

# spaCy model used for tokenization / noun-phrase & entity extraction
SPACY_MODEL_NAME = os.getenv("SPACY_MODEL_NAME", "en_core_web_sm")

# ------------------------------------------------------------------
# Scoring weights
# ------------------------------------------------------------------
# Final match score = (SEMANTIC_WEIGHT * semantic_similarity)
#                    + (SKILL_WEIGHT * skill_overlap_ratio)
SEMANTIC_WEIGHT = 0.6
SKILL_WEIGHT = 0.4

# ATS score heuristic weights (formatting / parseability signals)
ATS_WEIGHTS = {
    "has_contact_info": 15,
    "has_standard_sections": 25,
    "keyword_density": 30,
    "reasonable_length": 15,
    "no_unusual_formatting": 15,
}

# ------------------------------------------------------------------
# Skill dictionary
# ------------------------------------------------------------------
# A small curated seed list. Extend this freely — the extractor also
# falls back to noun-chunk / entity extraction for anything not listed.
SKILL_KEYWORDS = [
    # Programming languages
    "python", "java", "c++", "c#", "javascript", "typescript", "sql",
    "r", "go", "rust", "php", "ruby", "swift", "kotlin", "scala", "matlab",
    "html", "css",
    # Frameworks / libraries
    "react", "angular", "vue", "node.js", "django", "flask", "fastapi",
    "spring boot", ".net", "next.js", "express.js",
    # Data / ML / AI
    "machine learning", "deep learning", "nlp", "computer vision",
    "tensorflow", "pytorch", "keras", "scikit-learn", "pandas",
    "numpy", "opencv", "data analysis", "data visualization",
    "data science", "statistics", "a/b testing", "predictive modeling",
    "big data", "data engineering", "etl", "data mining",
    # Cloud / DevOps
    "aws", "azure", "gcp", "docker", "kubernetes", "git", "github",
    "ci/cd", "jenkins", "linux", "bash", "terraform", "ansible",
    # Databases
    "mongodb", "postgresql", "mysql", "redis", "elasticsearch",
    "oracle", "nosql", "database management",
    # BI / analytics tools
    "power bi", "tableau", "excel", "looker", "google analytics",
    "sap", "salesforce",
    # Methodology
    "agile", "scrum", "kanban", "rest api", "graphql", "microservices",
    "project management", "product management",
    # Design
    "figma", "adobe photoshop", "adobe illustrator", "ui/ux", "sketch",
    "canva",
    # Business / soft skills commonly listed as requirements
    "communication", "teamwork", "leadership", "problem solving",
    "critical thinking", "time management", "customer service",
    "sales", "marketing", "seo", "content writing", "copywriting",
    "negotiation", "public speaking", "financial modeling",
    "accounting", "bookkeeping", "budgeting", "forecasting",
    "supply chain", "logistics", "operations management",
    "human resources", "recruiting", "training and development",
]

# ------------------------------------------------------------------
# File / upload limits
# ------------------------------------------------------------------
MAX_RESUME_FILE_SIZE_MB = 5
ALLOWED_RESUME_EXTENSIONS = [".pdf"]

# ------------------------------------------------------------------
# Report generation
# ------------------------------------------------------------------
REPORT_OUTPUT_DIR = "reports"
os.makedirs(REPORT_OUTPUT_DIR, exist_ok=True)
