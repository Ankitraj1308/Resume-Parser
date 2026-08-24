# AI Resume Parser & Analyzer 📄🤖

An end-to-end, lightweight **AI Resume Parser & Job Description Analyzer** built with **Python**, **Streamlit**, **PyMuPDF**, **python-docx**, regular expressions, and **scikit-learn**.

This project automatically extracts candidate information from resumes in PDF and Word formats, categorizes technical skills, estimates work experience, and calculates a match percentage against job descriptions using TF-IDF vectorization and cosine similarity.

---

## 📌 Project Overview & Problem Statement

### Problem
Recruiters and HR professionals receive hundreds of resumes per job posting. Manually reading each resume to check contact details, technical skills, education, and job relevance is time-consuming and inefficient.

### Solution
The **AI Resume Parser & Analyzer** automates the resume screening workflow:
1. Parses PDF and DOCX resume files into structured text.
2. Extracts critical candidate details (Name, Email, Phone, Location, Social Profiles, Skills, Experience, Education, Projects, Certifications).
3. Detects scanned/image-only PDFs and warns the user gracefully.
4. Generates a concise candidate profile summary.
5. Matches candidate resumes against job descriptions using lightweight local NLP techniques (TF-IDF & Cosine Similarity), producing match scores, matching skills, missing skills, and actionable recommendations.

---

## ✨ Key Features

- **Document Parsing**: Extract text seamlessly from `.pdf` and `.docx` files.
- **Scanned PDF Detection**: Automatically detects scanned or image-only PDFs and provides friendly error guidance.
- **Contact & Entity Extraction**: Uses transparent local heuristics and regular expressions to extract Full Name, Email, Phone Number, Location, LinkedIn URL, and GitHub URL.
- **Categorized Technical Skill Extraction**: Matches candidate skills against a comprehensive, extensible JSON database across 8 technical domains (Languages, Web, Databases, Data Science/AI, Cloud/DevOps, Software Engineering, etc.).
- **Work Experience Estimation**: Automatically calculates total years of experience by analyzing date ranges.
- **Automated Candidate Summary**: Generates a professional 3-4 sentence resume summary.
- **Job Description Matching**:
  - TF-IDF Vectorization & Cosine Similarity score calculation.
  - Skill overlap analysis (Matching vs. Missing skills).
  - Categorized match recommendations (*Strong Match*, *Good Match*, *Moderate Match*, *Low Match*).
  - Actionable skill recommendations to boost resume alignment.
- **100% Free & Offline**: Works completely on your local machine without requiring paid API keys (No OpenAI or cloud API dependencies).
- **Downloadable Results**: Exports the extracted profile and, when provided, job-match analysis as JSON.

---

## 🛠️ Technology Stack

- **Web Interface**: [Streamlit](https://streamlit.io/) (Clean, modern UI dashboard)
- **PDF Extraction**: [PyMuPDF / fitz](https://pymupdf.readthedocs.io/)
- **DOCX Extraction**: [python-docx](https://python-docx.readthedocs.io/)
- **Natural Language Processing**: Lightweight local regular-expression and section-detection heuristics (`re`)
- **Text Similarity & Matching**: [scikit-learn](https://scikit-learn.org/) (TF-IDF Vectorizer & Cosine Similarity)
- **Data Structures & Processing**: Python standard libraries, `json`, `math`

---

## 📁 Project Architecture

```
Resume Parser/
│
├── app.py                      # Main Streamlit web application
├── requirements.txt            # Project dependencies list
├── create_samples.py           # Script to generate sample PDF & DOCX resumes
├── create_scanned_pdf.py       # Script to generate scanned PDF demo
├── test_app.py                 # Pipeline test suite
├── README.md                   # Project documentation
├── .gitignore                  # Git ignore configuration
│
├── src/                        # Source code modules
│   ├── __init__.py             # Package initializer
│   ├── document_parser.py      # PDF & DOCX text extraction & scanned file detection
│   ├── resume_parser.py        # Entity extraction (Name, Email, Phone, Location, URLs, Sections)
│   ├── skill_extractor.py      # Regex & word boundary skill matcher
│   ├── matcher.py              # TF-IDF & Cosine Similarity Job Description matcher
│   └── utils.py                # Helper functions for text cleaning & HTML chips
│
├── data/
│   └── skills.json             # Extensible skills database (Categorized by domain)
│
└── sample_resumes/             # Pre-built sample files for quick testing
    ├── sample_software_engineer.pdf
    ├── sample_data_scientist.docx
    └── scanned_resume_demo.pdf
```

---

## 🚀 Installation & Setup

Follow these simple steps to run the application locally:

### 1. Prerequisites
- Python 3.9 or higher installed on your system.

### 2. Clone or Navigate to Project Folder
```bash
cd "Resume Parser"
```

### 3. Create and Activate Virtual Environment
On macOS / Linux:
```bash
python3 -m venv venv
source venv/bin/activate
```
On Windows:
```cmd
python -m venv venv
venv\Scripts\activate
```

### 4. Install Dependencies
```bash
pip install -r requirements.txt
```

### 5. Generate Sample Resumes (Optional but Recommended)
```bash
python create_samples.py
python create_scanned_pdf.py
```

---

## 💻 How to Run the Application

Start the Streamlit web server:
```bash
streamlit run app.py
```

Once executed, open your browser at the URL provided in the terminal (usually `http://localhost:8501`).

---

## 📖 Example Workflow

1. **Upload Resume**:
   - Drag & drop a PDF or DOCX resume, or select one of the built-in sample resumes from the sidebar control panel.
2. **Click "Analyze Resume"**:
   - View extracted Candidate Details, Contact Info, Total Experience, Extracted Skills badges, Education, Experience, Projects, Certifications, and AI-generated Resume Summary.
3. **Paste Job Description**:
   - Paste a job description into Section 2 or choose a sample Job Description from the dropdown menu.
4. **Click "Match Resume with Job"**:
   - View the visual **Match Score Gauge** (e.g. 87% - Strong Match), matching skills badges, missing skills badges, and top recommended skills to add to your resume.

---

## 🖼️ Application Interface Overview

*(Insert screenshots of your application here)*

- **Dashboard Tab 1**: Candidate Overview & Skill Breakdown
- **Dashboard Tab 2**: Job Description Matching & Recommendation Matrix
- **Sidebar**: Quick Sample File Switcher & Tech Stack Information

---

## 🔮 Future Improvements

- Add Tesseract OCR support to extract text directly from scanned PDF images.
- Support batch resume parsing (upload multiple resumes at once and rank candidate profiles).
- Export parsed resume data to JSON or CSV for HR database integration.

## ⚠️ Important Limitations

- Extraction is rule-based and works best on text-based, clearly sectioned English resumes; it is not a replacement for human review.
- Image-only/scanned PDFs are detected and reported, but OCR is intentionally not included in this lightweight offline MVP.
- The job-match percentage is an approximate blend of detected-skill overlap and TF-IDF text similarity. It must not be used as an automated hiring decision.
- The parser does not retain uploaded files or candidate data after the Streamlit session ends.

---

## 🧑‍💻 Author & Acknowledgments

- **Developed for**: Internship Portfolio & Technical Evaluation
- **License**: MIT License
