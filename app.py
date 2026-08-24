import streamlit as st
import json
from pathlib import Path
from src.document_parser import parse_document
from src.resume_parser import parse_resume
from src.matcher import match_resume_to_jd
from src.utils import create_skill_chips_html, create_missing_skill_chips_html

BASE_DIR = Path(__file__).resolve().parent

# Page configuration
st.set_page_config(
    page_title="AI Resume Parser & Analyzer",
    page_icon="📄",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS styling for modern UI
st.markdown("""
<style>
    /* Main Theme Adjustments */
    .main {
        padding-top: 1rem;
    }
    
    /* Header Gradient */
    .header-container {
        background: linear-gradient(135deg, #1e3c72 0%, #2a5298 100%);
        padding: 24px;
        border-radius: 12px;
        color: white;
        margin-bottom: 24px;
        box-shadow: 0 4px 12px rgba(0,0,0,0.1);
    }
    
    .header-title {
        font-size: 32px;
        font-weight: 700;
        margin: 0;
        color: #ffffff;
    }
    
    .header-subtitle {
        font-size: 16px;
        color: #e0e0e0;
        margin-top: 8px;
    }
    
    /* Custom Card */
    .custom-card {
        background-color: #ffffff;
        border: 1px solid #e0e0e0;
        border-radius: 10px;
        padding: 20px;
        margin-bottom: 20px;
        box-shadow: 0 2px 8px rgba(0,0,0,0.04);
    }
    
    /* Metric Card */
    .metric-container {
        background: #f8f9fa;
        border-left: 4px solid #1e3c72;
        padding: 12px 16px;
        border-radius: 6px;
        margin-bottom: 12px;
    }
    
    .metric-label {
        font-size: 12px;
        color: #6c757d;
        text-transform: uppercase;
        font-weight: 600;
    }
    
    .metric-value {
        font-size: 16px;
        font-weight: 600;
        color: #212529;
    }

    /* Section Badges */
    .badge {
        display: inline-block;
        padding: 4px 8px;
        font-size: 12px;
        font-weight: 600;
        border-radius: 4px;
        color: white;
        margin-right: 6px;
    }
    
    /* Match Score Container */
    .score-box {
        text-align: center;
        padding: 20px;
        border-radius: 12px;
        background: #f0f4f8;
        border: 2px solid #1e3c72;
        margin-bottom: 20px;
    }
</style>
""", unsafe_allow_html=True)

# App Header
st.markdown("""
<div class="header-container">
    <div class="header-title">AI Resume Parser & Analyzer</div>
    <div class="header-subtitle">
        Upload a resume to automatically extract candidate information, analyze technical skills, and perform smart job description matching.
    </div>
</div>
""", unsafe_allow_html=True)

# Initialize Session State variables
if 'parsed_result' not in st.session_state:
    st.session_state['parsed_result'] = None
if 'raw_text' not in st.session_state:
    st.session_state['raw_text'] = None
if 'file_name' not in st.session_state:
    st.session_state['file_name'] = None

# Sample Job Descriptions for 1-click testing
SAMPLE_JDS = {
    "Select Sample JD": "",
    "Full-Stack Software Engineer": """We are seeking a Full-Stack Software Engineer with 2+ years of experience in Python, JavaScript, and Web Frameworks.
Key Requirements:
- Proficient in Python, JavaScript, React, and Node.js or FastAPI / Django.
- Hands-on experience with SQL databases like PostgreSQL or MySQL.
- Familiarity with Docker, Git, CI/CD, and AWS cloud deployment.
- Strong knowledge of Data Structures, Algorithms, and REST APIs.
- Experience with Machine Learning or pandas is a plus.""",

    "Senior Data Scientist": """Looking for a Senior Data Scientist to design predictive models and NLP applications.
Key Requirements:
- 3+ years experience with Python, R, and SQL.
- Expertise in Machine Learning, Deep Learning, Natural Language Processing (NLP), PyTorch, TensorFlow, and Scikit-learn.
- Strong background in Pandas, NumPy, Data Visualization, and Feature Engineering.
- Experience with Docker, AWS SageMaker, and Hugging Face Transformers.
- Excellent communication and data-driven problem solving skills."""
}

# Sidebar Content
with st.sidebar:
    st.markdown("## 📄 Resume Analyzer")
    st.title("Control Panel")
    st.markdown("---")
    
    st.subheader("💡 Quick Sample Testing")
    st.markdown("Don't have a resume file handy? Load a pre-built sample:")
    
    sample_choice = st.selectbox(
        "Load Sample Resume",
        ["-- Choose a Sample --", "Alex Mercer (PDF - Software Engineer)", "Priya Sharma (DOCX - Data Scientist)", "Scanned Resume Demo (Error Handling)"]
    )
    
    sample_file_map = {
        "Alex Mercer (PDF - Software Engineer)": BASE_DIR / "sample_resumes/sample_software_engineer.pdf",
        "Priya Sharma (DOCX - Data Scientist)": BASE_DIR / "sample_resumes/sample_data_scientist.docx",
        "Scanned Resume Demo (Error Handling)": BASE_DIR / "sample_resumes/scanned_resume_demo.pdf"
    }

    st.markdown("---")
    st.subheader("🛠️ Tech Stack Info")
    st.markdown("""
    - **Parser Engine**: PyMuPDF & python-docx
    - **NLP Engine**: spaCy & Regex
    - **Skill DB**: JSON Categorized DB
    - **Matching**: TF-IDF & Cosine Similarity
    - **100% Offline**: No API keys required
    """)

# Top Input Columns: File Upload & Job Description
col1, col2 = st.columns([1, 1], gap="large")

with col1:
    st.subheader("1. Resume Upload")
    uploaded_file = st.file_uploader(
        "Choose a PDF or DOCX resume",
        type=["pdf", "docx"],
        help="Supports PDF (.pdf) and Word (.docx) formats."
    )
    
    # Check if user selected sample resume from sidebar
    file_bytes = None
    file_name = None
    
    if uploaded_file is not None:
        file_bytes = uploaded_file.read()
        file_name = uploaded_file.name
    elif sample_choice in sample_file_map:
        sample_path = sample_file_map[sample_choice]
        if sample_path.exists():
            with sample_path.open("rb") as f:
                file_bytes = f.read()
            file_name = sample_path.name
            st.info(f"Loaded sample file: `{file_name}`")
    
    analyze_btn = st.button("🚀 Analyze Resume", type="primary", use_container_width=True)

with col2:
    st.subheader("2. Job Description Matching")
    
    jd_sample_choice = st.selectbox("Load Sample Job Description", list(SAMPLE_JDS.keys()))
    default_jd_text = SAMPLE_JDS[jd_sample_choice] if jd_sample_choice != "Select Sample JD" else ""
    
    jd_input = st.text_area(
        "Paste Job Description here:",
        value=default_jd_text,
        height=180,
        placeholder="Paste job description requirements, key skills, and qualifications here..."
    )
    
    match_btn = st.button("🎯 Match Resume with Job", use_container_width=True)

# Parse Resume Action
if analyze_btn:
    if file_bytes is None:
        st.error("Please upload a resume file or select a sample resume from the sidebar.")
    else:
        with st.spinner("Extracting text and analyzing resume..."):
            doc_result = parse_document(file_name, file_bytes)
            
            if doc_result["error"]:
                st.error(f"⚠️ {doc_result['error']}")
                st.session_state['parsed_result'] = None
            elif doc_result["is_scanned"]:
                st.warning(
                    "⚠️ **Scanned or Image-only PDF Detected!**\n\n"
                    "PyMuPDF extracted minimal or no text from this file. "
                    "This resume appears to be a scanned image or flattened graphic. "
                    "An OCR (Optical Character Recognition) engine would be required to extract text from scanned documents."
                )
                st.session_state['parsed_result'] = None
            else:
                raw_text = doc_result["text"]
                if not raw_text.strip():
                    st.warning("No readable text was found in this document. Try a text-based PDF or DOCX file.")
                    st.session_state['parsed_result'] = None
                else:
                    parsed_data = parse_resume(raw_text)
                    st.session_state['parsed_result'] = parsed_data
                    st.session_state['raw_text'] = raw_text
                    st.session_state['file_name'] = file_name
                    st.success(f"Successfully analyzed `{file_name}`!")

# Render Parsed Resume Results
if st.session_state['parsed_result'] is not None:
    res = st.session_state['parsed_result']
    info = res["candidate_info"]
    skills_data = res["skills"]
    match_res = None
    
    st.markdown("---")
    
    # Main Tabs
    tab_summary, tab_matching, tab_raw = st.tabs([
        "📋 Candidate Overview", 
        "🎯 Job Match Dashboard", 
        "📄 Raw Extracted Text"
    ])
    
    # TAB 1: CANDIDATE OVERVIEW
    with tab_summary:
        st.subheader("Candidate Information")
        
        # 6 Key Candidate Attributes in Metrics
        m1, m2, m3, m4, m5, m6 = st.columns(6)
        with m1:
            st.metric("Full Name", info["name"])
        with m2:
            st.metric("Total Experience", info["total_experience"])
        with m3:
            st.metric("Email", info["email"])
        with m4:
            st.metric("Phone", info["phone"])
        with m5:
            st.metric("Location", info["location"])
        with m6:
            st.metric("Detected Skills", skills_data["count"])

        st.markdown("<br>", unsafe_allow_html=True)
        
        # Social & Profile Links
        col_link1, col_link2 = st.columns(2)
        with col_link1:
            if info["linkedin"] != "Not Found":
                st.markdown(f"🔗 **LinkedIn:** [{info['linkedin']}]({info['linkedin']})")
            else:
                st.markdown("🔗 **LinkedIn:** *Not Found*")
        with col_link2:
            if info["github"] != "Not Found":
                st.markdown(f"💻 **GitHub:** [{info['github']}]({info['github']})")
            else:
                st.markdown("💻 **GitHub:** *Not Found*")
                
        # Candidate Resume Summary Card
        st.markdown("### 📝 Generated Resume Summary")
        st.info(res["summary"])

        # Categorized Skills Display
        st.markdown("### 🛠️ Extracted Skills Breakdown")
        if skills_data["categorized"]:
            for category, skill_list in skills_data["categorized"].items():
                st.markdown(f"**{category}** ({len(skill_list)})")
                st.markdown(create_skill_chips_html(skill_list), unsafe_allow_html=True)
        else:
            st.write("No matching technical skills detected from the database.")

        st.markdown("<br>", unsafe_allow_html=True)
        
        # Detailed Resume Sections (Education, Experience, Projects, Certifications)
        sec_col1, sec_col2 = st.columns(2)
        
        with sec_col1:
            with st.expander("🎓 Education Background", expanded=True):
                for item in res["education"]:
                    st.markdown(f"- {item}")
                    
            with st.expander("🚀 Projects & Work", expanded=True):
                for item in res["projects"]:
                    st.markdown(f"- {item}")
                    
        with sec_col2:
            with st.expander("💼 Work Experience", expanded=True):
                for item in res["experience"]:
                    st.markdown(f"- {item}")
                    
            with st.expander("📜 Certifications & Training", expanded=True):
                for item in res["certifications"]:
                    st.markdown(f"- {item}")

    # TAB 2: JOB MATCH DASHBOARD
    with tab_matching:
        st.subheader("Job Match Analysis")
        
        if not jd_input.strip() and not match_btn:
            st.info("👈 Paste a Job Description in Section 2 above and click **Match Resume with Job** to view alignment score.")
        else:
            match_res = match_resume_to_jd(
                resume_text=st.session_state['raw_text'],
                jd_text=jd_input,
                resume_skills=skills_data["flat_list"]
            )
            
            if "error" in match_res:
                st.error(match_res["error"])
            else:
                score = match_res["match_score"]
                recommendation = match_res["recommendation"]
                badge_color = match_res["badge_color"]
                
                # Match Score Hero Banner
                col_score1, col_score2 = st.columns([1, 2])
                
                with col_score1:
                    st.markdown(f"""
                    <div style="background-color: #f8f9fa; border: 2px solid {badge_color}; border-radius: 12px; padding: 20px; text-align: center;">
                        <span style="font-size: 14px; text-transform: uppercase; letter-spacing: 1px; color: #555;">Resume Match Score</span>
                        <div style="font-size: 48px; font-weight: 800; color: {badge_color}; margin: 8px 0;">{score}%</div>
                        <span style="background-color: {badge_color}; color: white; padding: 6px 16px; border-radius: 20px; font-weight: 600; font-size: 14px;">
                            {recommendation}
                        </span>
                    </div>
                    """, unsafe_allow_html=True)
                    
                with col_score2:
                    st.markdown("#### Alignment Assessment")
                    st.progress(score / 100.0)
                    st.write(f"**Advice:** {match_res['advice']}")
                    
                    mc1, mc2 = st.columns(2)
                    mc1.metric("Matching Requirements", f"{match_res['matching_skills_count']} skills")
                    mc2.metric("JD Skills Identified", f"{match_res['jd_skills_count']} skills")

                st.markdown("<br>", unsafe_allow_html=True)
                
                # Matching vs Missing Skills Columns
                skill_col1, skill_col2 = st.columns(2)
                
                with skill_col1:
                    st.markdown("### ✅ Matching Skills Found")
                    st.markdown(create_skill_chips_html(match_res["matching_skills"]), unsafe_allow_html=True)
                    
                with skill_col2:
                    st.markdown("### ❌ Missing Skills in Resume")
                    st.markdown(create_missing_skill_chips_html(match_res["missing_skills"]), unsafe_allow_html=True)

                st.markdown("<br>", unsafe_allow_html=True)
                
                # Recommended Skills Card
                if match_res["recommended_skills"]:
                    st.markdown("### 💡 Recommended Skills to Highlight / Acquire")
                    st.warning(
                        "To boost candidate match percentage for this specific job posting, consider adding or highlighting experience with: " +
                        ", ".join([f"**{s}**" for s in match_res["recommended_skills"]])
                    )

    # TAB 3: RAW EXTRACTED TEXT
    with tab_raw:
        st.subheader("Raw Document Text")
        st.text_area("Extracted Plain Text", value=st.session_state['raw_text'], height=400)

    export_data = {
        "source_file": st.session_state["file_name"],
        "candidate_profile": res,
        "job_match": match_res,
        "note": "This is an automated, approximate analysis and not a hiring decision."
    }
    st.download_button(
        "⬇️ Download Analysis (JSON)",
        data=json.dumps(export_data, indent=2),
        file_name="resume_analysis.json",
        mime="application/json",
        use_container_width=True,
    )

# Footer
st.markdown("---")
st.markdown(
    "<div style='text-align: center; color: #888888; font-size: 13px;'>"
    "Built for Internship Portfolio Demonstration | Powered by Python, Streamlit, PyMuPDF, python-docx & scikit-learn"
    "</div>",
    unsafe_allow_html=True
)
