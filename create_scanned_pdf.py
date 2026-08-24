import pymupdf as fitz

def create_scanned_pdf_demo():
    pdf_path = "sample_resumes/scanned_resume_demo.pdf"
    doc = fitz.open()
    page = doc.new_page()
    # Draw shapes/graphics without adding text stream
    shape = page.new_shape()
    shape.draw_rect(fitz.Rect(50, 50, 550, 750))
    shape.finish(color=(0.5, 0.5, 0.5), fill=(0.95, 0.95, 0.95))
    shape.commit()
    
    doc.save(pdf_path)
    doc.close()
    print(f"Created {pdf_path}")

if __name__ == "__main__":
    create_scanned_pdf_demo()
