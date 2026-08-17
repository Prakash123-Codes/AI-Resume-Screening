<<<<<<< HEAD
# 🧠 AI Resume Screening

An AI-powered Streamlit app that matches a resume against a job description using semantic similarity (Sentence Transformers), highlights matching/missing skills, estimates ATS-friendliness, and generates a downloadable PDF report.

## Features

- ✅ Upload Resume (PDF)
- ✅ Paste Job Description
- ✅ AI Resume Matching (Sentence Transformers)
- ✅ Match Score (%)
- ✅ Missing Skills Detection
- ✅ Resume Skill Extraction
- ✅ Strengths & Weaknesses
- ✅ Improvement Suggestions
- ✅ ATS Score (heuristic estimate)
- ✅ Download PDF Report
- ✅ Modern Streamlit UI

## Project Structure

```
AI-Resume-Screening/
│
├── app.py                     # Streamlit entry point
├── requirements.txt
├── README.md
├── .gitignore
├── config.py                  # App settings, scoring weights, skill list
│
├── models/
│   └── resume_match.py        # Semantic matching + ATS scoring logic
│
├── utils/
│   ├── pdf_reader.py          # PDF text extraction (PyPDF2)
│   ├── skill_extractor.py     # Keyword + spaCy-based skill extraction
│   └── report_generator.py    # PDF report generation (ReportLab)
│
├── assets/
│   └── style.css              # Custom Streamlit styling
│
├── sample_data/
│   ├── sample_resume.pdf
│   └── job_description.txt
│
└── screenshots/
```

## Setup

Works on Python 3.10–3.14.

1. **Clone the repo & create a virtual environment**
   ```bash
   git clone <your-repo-url>
   cd AI-Resume-Screening
   python -m venv venv
   source venv/bin/activate   # Windows: venv\Scripts\activate
   ```

2. **Install core dependencies**
   ```bash
   pip install -r requirements.txt
   ```
   These are all packages with published Python 3.14 wheels (Streamlit, Sentence-Transformers, scikit-learn, PyTorch, PyPDF2, ReportLab, pandas), so this installs cleanly with no C compiler required.

3. **(Optional) install spaCy**
   ```bash
   pip install -r requirements-optional.txt
   python -m spacy download en_core_web_sm
   ```
   spaCy only powers an extra noun-chunk fallback in skill extraction — the app works fully without it, using keyword-based skill matching instead. spaCy's Python 3.14 wheel support has been inconsistent across releases; if this step fails, just skip it.

4. **Run the app**
   ```bash
   streamlit run app.py
   ```

5. Open the local URL Streamlit prints (usually `http://localhost:8501`), upload the sample resume from `sample_data/`, paste in `sample_data/job_description.txt`, and click **Analyze Match**.

### Troubleshooting

- **`WinError 2` / "system cannot find the file specified" during install** — this means pip is trying to compile a package from source because no prebuilt wheel matches your Python version, and no C compiler is installed. Upgrading to the latest `pip` (`python -m pip install --upgrade pip`) usually resolves it, since older pip versions don't know how to find newer wheels. If it persists on a specific package, check that package's PyPI page for which Python versions it publishes wheels for.
- **`No module named spacy`** — expected if you skipped step 3. The app runs fine without it.

## How it works

1. **Text extraction** — `utils/pdf_reader.py` pulls raw text out of the uploaded PDF via PyPDF2.
2. **Semantic similarity** — `models/resume_match.py` embeds both the resume and job description with a Sentence-Transformers model (`all-MiniLM-L6-v2` by default) and computes cosine similarity.
3. **Skill matching** — `utils/skill_extractor.py` matches a curated keyword list (extendable in `config.py`) against both texts to find overlapping and missing skills.
4. **ATS score** — a heuristic (not a real ATS) that checks for contact info, standard section headers, reasonable length, and absence of formatting artifacts that commonly break real-world parsers.
5. **Report** — `utils/report_generator.py` renders all of the above into a downloadable PDF via ReportLab.

## Notes & Limitations

- The **ATS score is a heuristic approximation** based on common parseability signals — it does not replicate the scoring logic of any specific commercial ATS product.
- Scanned/image-only PDFs won't extract text correctly (no OCR is included). Use a text-based PDF.
- The skill dictionary in `config.py` is a starting point — extend `SKILL_KEYWORDS` for your target domain (e.g. add design, marketing, or finance terms).

## Tech Stack

- Python
- Streamlit
- Sentence Transformers
- Scikit-learn
- PyPDF2
- spaCy
- ReportLab
- Pandas

## License

This project is provided as-is for educational and portfolio purposes.
=======
# AI-Resume-Screening
AI-powered resume screening tool built with Streamlit. Matches resumes against job descriptions using Sentence Transformers, detects matching/missing skills, estimates ATS-friendliness, and generates downloadable PDF reports.
>>>>>>> 7c7272d6320667d8ca8b6c83420e4432eeb8d6a0
