import os
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, HRFlowable
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
import docx

def create_sample_pdf():
    os.makedirs("sample_resumes", exist_ok=True)
    pdf_path = "sample_resumes/sample_software_engineer.pdf"
    
    doc = SimpleDocTemplate(pdf_path, pagesize=letter, rightMargin=40, leftMargin=40, topMargin=40, bottomMargin=40)
    styles = getSampleStyleSheet()
    
    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=22,
        leading=26,
        textColor=colors.HexColor('#1a237e')
    )
    
    contact_style = ParagraphStyle(
        'ContactInfo',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=10,
        leading=14,
        textColor=colors.HexColor('#424242')
    )
    
    heading_style = ParagraphStyle(
        'SecHeading',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=14,
        leading=18,
        textColor=colors.HexColor('#0d47a1'),
        spaceBefore=10,
        spaceAfter=4
    )
    
    body_style = ParagraphStyle(
        'BodyTextCustom',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=10,
        leading=14,
        textColor=colors.HexColor('#212121')
    )

    story = []
    
    # Header
    story.append(Paragraph("Alex Mercer", title_style))
    story.append(Paragraph("Email: alex.mercer@example.com | Phone: +1 (555) 234-5678 | Location: San Francisco, CA", contact_style))
    story.append(Paragraph("LinkedIn: https://linkedin.com/in/alexmercer-dev | GitHub: https://github.com/alexmercer", contact_style))
    story.append(Spacer(1, 10))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor('#1976d2'), spaceBefore=2, spaceAfter=8))
    
    # Summary
    story.append(Paragraph("PROFESSIONAL SUMMARY", heading_style))
    story.append(Paragraph(
        "Passionate Full-Stack & Machine Learning Software Engineer with 3+ years of experience building scalable web applications, REST APIs, and data-driven intelligent systems. Proficient in Python, React, PostgreSQL, and AWS.",
        body_style
    ))
    
    # Technical Skills
    story.append(Paragraph("TECHNICAL SKILLS", heading_style))
    story.append(Paragraph("<b>Programming Languages:</b> Python, JavaScript, TypeScript, SQL, C++, HTML, CSS", body_style))
    story.append(Paragraph("<b>Frameworks & Web:</b> React, Node.js, Express, Django, FastAPI, Tailwind CSS", body_style))
    story.append(Paragraph("<b>Databases & Cloud:</b> PostgreSQL, MongoDB, Redis, AWS, Docker, Git, CI/CD", body_style))
    story.append(Paragraph("<b>Data & AI:</b> Machine Learning, Pandas, NumPy, Scikit-learn, TensorFlow, REST API", body_style))
    
    # Work Experience
    story.append(Paragraph("WORK EXPERIENCE", heading_style))
    story.append(Paragraph("<b>Software Engineer</b> - CloudTech Solutions (2022 - Present)", body_style))
    story.append(Paragraph("• Architected microservices with Python FastAPI and PostgreSQL, serving 100k+ active users.", body_style))
    story.append(Paragraph("• Built dynamic user interface components using React and TypeScript with optimized performance.", body_style))
    story.append(Paragraph("• Deployed Docker containers to AWS ECS with automated CI/CD GitHub Actions pipelines.", body_style))
    story.append(Spacer(1, 6))
    story.append(Paragraph("<b>Junior Developer</b> - Innovate Labs (2021 - 2022)", body_style))
    story.append(Paragraph("• Developed backend endpoints using Django and Node.js for internal analytics dashboard.", body_style))
    story.append(Paragraph("• Integrated MongoDB for high-throughput logging and data aggregation.", body_style))
    
    # Education
    story.append(Paragraph("EDUCATION", heading_style))
    story.append(Paragraph("<b>B.S. in Computer Science</b> - University of California, Berkeley (2017 - 2021)", body_style))
    story.append(Paragraph("Relevant Coursework: Data Structures, Algorithms, System Design, Artificial Intelligence, Web Development.", body_style))
    
    # Projects
    story.append(Paragraph("PROJECTS", heading_style))
    story.append(Paragraph("<b>AI Powered Resume Analyzer</b>", body_style))
    story.append(Paragraph("• Built an NLP resume parsing application using Python, Streamlit, PyMuPDF, and Scikit-learn.", body_style))
    story.append(Paragraph("<b>Smart Expense Tracker App</b>", body_style))
    story.append(Paragraph("• Full-stack web application developed with React, Node.js, and PostgreSQL.", body_style))
    
    # Certifications
    story.append(Paragraph("CERTIFICATIONS", heading_style))
    story.append(Paragraph("• AWS Certified Solutions Architect – Associate", body_style))
    story.append(Paragraph("• TensorFlow Developer Certificate", body_style))
    
    doc.build(story)
    print(f"Created {pdf_path}")

def create_sample_docx():
    os.makedirs("sample_resumes", exist_ok=True)
    docx_path = "sample_resumes/sample_data_scientist.docx"
    
    doc = docx.Document()
    
    # Title
    doc.add_heading("Priya Sharma", level=0)
    p_contact = doc.add_paragraph()
    p_contact.add_run("Email: priya.sharma@example.com | Phone: +91 98765 43210 | Location: Bengaluru, India\n")
    p_contact.add_run("LinkedIn: https://linkedin.com/in/priyasharma-ds | GitHub: https://github.com/priyasharma")
    
    # Summary
    doc.add_heading("Summary", level=1)
    doc.add_paragraph("Data Scientist with 4 years of experience specializing in Machine Learning, Natural Language Processing, and Predictive Modeling. Proven track record of turning complex data into business insights using Python, PyTorch, and SQL.")
    
    # Skills
    doc.add_heading("Skills", level=1)
    doc.add_paragraph("Languages: Python, R, SQL, C++\n"
                      "Machine Learning & AI: Deep Learning, NLP, Natural Language Processing, Computer Vision, TensorFlow, PyTorch, Scikit-learn\n"
                      "Data Processing: Pandas, NumPy, SciPy, Matplotlib, Seaborn, Tableau\n"
                      "Tools & Cloud: Git, Docker, AWS, Postman, Jupyter Notebook")
    
    # Work Experience
    doc.add_heading("Work Experience", level=1)
    p_exp1 = doc.add_paragraph()
    p_exp1.add_run("Senior Data Scientist - Analytics AI Corp (2022 - Present)\n").bold = True
    p_exp1.add_run("• Developed NLP sentiment analysis model using Hugging Face Transformers with 94% accuracy.\n"
                   "• Scaled model training pipeline using PyTorch and AWS SageMaker.")
    
    p_exp2 = doc.add_paragraph()
    p_exp2.add_run("Data Analyst - Global Tech Services (2020 - 2022)\n").bold = True
    p_exp2.add_run("• Created interactive executive dashboards using Tableau and SQL.\n"
                   "• Optimized data ETL pipelines with Pandas and PostgreSQL.")
    
    # Education
    doc.add_heading("Education", level=1)
    doc.add_paragraph("Master of Science in Data Science - Indian Institute of Technology (2018 - 2020)\n"
                      "Bachelor of Technology in Electrical Engineering (2014 - 2018)")
    
    # Projects & Certifications
    doc.add_heading("Projects", level=1)
    doc.add_paragraph("Customer Churn Prediction Model - Python, Scikit-learn, Docker")
    
    doc.add_heading("Certifications", level=1)
    doc.add_paragraph("Professional Data Engineer - Google Cloud Certification")
    
    doc.save(docx_path)
    print(f"Created {docx_path}")

if __name__ == "__main__":
    create_sample_pdf()
    create_sample_docx()
