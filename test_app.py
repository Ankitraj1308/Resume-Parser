import os
from src.document_parser import parse_document
from src.resume_parser import parse_resume
from src.matcher import match_resume_to_jd

def test_pipeline():
    pdf_path = "sample_resumes/sample_software_engineer.pdf"
    docx_path = "sample_resumes/sample_data_scientist.docx"
    scanned_path = "sample_resumes/scanned_resume_demo.pdf"
    
    print("--- Testing PDF Extraction ---")
    with open(pdf_path, "rb") as f:
        pdf_bytes = f.read()
    pdf_res = parse_document("sample_software_engineer.pdf", pdf_bytes)
    assert pdf_res["error"] is None
    assert pdf_res["is_scanned"] is False
    print(f"Extracted PDF length: {len(pdf_res['text'])} chars")
    
    parsed_pdf = parse_resume(pdf_res["text"])
    print("Candidate Name:", parsed_pdf["candidate_info"]["name"])
    print("Email:", parsed_pdf["candidate_info"]["email"])
    print("Phone:", parsed_pdf["candidate_info"]["phone"])
    print("Skills Found:", parsed_pdf["skills"]["flat_list"])
    print("Total Exp:", parsed_pdf["candidate_info"]["total_experience"])
    
    print("\n--- Testing DOCX Extraction ---")
    with open(docx_path, "rb") as f:
        docx_bytes = f.read()
    docx_res = parse_document("sample_data_scientist.docx", docx_bytes)
    assert docx_res["error"] is None
    assert docx_res["text"]
    print(f"Extracted DOCX length: {len(docx_res['text'])} chars")
    
    parsed_docx = parse_resume(docx_res["text"])
    print("Candidate Name:", parsed_docx["candidate_info"]["name"])
    print("Email:", parsed_docx["candidate_info"]["email"])
    print("Skills Found:", parsed_docx["skills"]["flat_list"])

    print("\n--- Testing Scanned PDF Detection ---")
    with open(scanned_path, "rb") as f:
        scanned_bytes = f.read()
    scanned_res = parse_document("scanned_resume_demo.pdf", scanned_bytes)
    print("Is Scanned:", scanned_res["is_scanned"])
    assert scanned_res["is_scanned"] is True

    print("\n--- Testing Invalid File Handling ---")
    invalid_res = parse_document("not_a_resume.txt", b"plain text")
    assert invalid_res["error"] is not None
    broken_pdf_res = parse_document("broken.pdf", b"not a PDF")
    assert broken_pdf_res["error"] is not None

    print("\n--- Testing Job Matcher ---")
    sample_jd = """Seeking Software Engineer with Python, React, PostgreSQL, Docker, AWS, and REST API experience."""
    match_res = match_resume_to_jd(pdf_res["text"], sample_jd, parsed_pdf["skills"]["flat_list"])
    print("Match Score:", match_res["match_score"], "%")
    print("Recommendation:", match_res["recommendation"])
    print("Matching Skills:", match_res["matching_skills"])
    print("Missing Skills:", match_res["missing_skills"])
    assert 0 <= match_res["match_score"] <= 100
    assert "error" in match_resume_to_jd(pdf_res["text"], "")

    print("\n✅ All unit and pipeline tests passed successfully!")

if __name__ == "__main__":
    test_pipeline()
