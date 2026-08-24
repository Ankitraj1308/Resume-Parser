import re
import json
import os
from typing import Dict, List, Set, Tuple

def clean_text(text: str) -> str:
    """
    Cleans and normalizes extracted text from documents.
    Removes null bytes, standardizes quotes, dashes, and extra line breaks.
    """
    if not text:
        return ""
    
    # Remove null bytes and control characters except tabs/newlines
    text = re.sub(r'[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]', '', text)
    
    # Replace unicode quotes and dashes with ASCII equivalents
    text = text.replace('\u2013', '-').replace('\u2014', '-')
    text = text.replace('\u201c', '"').replace('\u201d', '"')
    text = text.replace('\u2018', "'").replace('\u2019', "'")
    text = text.replace('\u00a0', ' ')  # Non-breaking space
    
    # Normalize multiple spaces and blank lines
    text = re.sub(r'[ \t]+', ' ', text)
    text = re.sub(r'\n\s*\n+', '\n\n', text)
    
    return text.strip()

def load_skills_db(json_path: str = "data/skills.json") -> Dict[str, List[str]]:
    """
    Loads skills database from JSON file safely with fallback.
    """
    if os.path.exists(json_path):
        try:
            with open(json_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            print(f"Error loading skills.json: {e}")
    
    # Fallback basic skills if file not found
    return {
        "Programming Languages": ["Python", "Java", "JavaScript", "C++", "C#", "SQL", "HTML", "CSS"],
        "Web Development": ["React", "Node.js", "Express", "Django", "Flask", "FastAPI"],
        "Databases": ["PostgreSQL", "MySQL", "MongoDB", "SQLite"],
        "Data Science & AI": ["Machine Learning", "Deep Learning", "NLP", "Pandas", "NumPy", "Scikit-learn"],
        "Cloud & Tools": ["Git", "GitHub", "Docker", "AWS", "Linux"]
    }

def get_flat_skill_set(skills_db: Dict[str, List[str]]) -> Set[str]:
    """
    Flattens the categorized skills DB into a unique set of skills.
    """
    flat_set = set()
    for category, skill_list in skills_db.items():
        for skill in skill_list:
            flat_set.add(skill)
    return flat_set

def create_skill_chips_html(skills: List[str], color_theme: str = "blue") -> str:
    """
    Generates HTML string to render modern skill chips/badges in Streamlit.
    """
    if not skills:
        return "<p style='color: #888888; font-style: italic;'>No skills detected.</p>"
    
    chips_html = '<div style="display: flex; flex-wrap: wrap; gap: 8px; margin-top: 6px; margin-bottom: 12px;">'
    for skill in sorted(skills):
        chips_html += f'<span style="background: linear-gradient(135deg, #2b5876 0%, #4e4376 100%); color: #ffffff; padding: 5px 12px; border-radius: 16px; font-size: 13px; font-weight: 500; display: inline-block; box-shadow: 0 2px 4px rgba(0,0,0,0.1);">{skill}</span>'
    chips_html += '</div>'
    return chips_html

def create_missing_skill_chips_html(skills: List[str]) -> str:
    """
    Generates HTML string for missing skills badges in orange/red tag style.
    """
    if not skills:
        return "<p style='color: #2e7d32; font-weight: 500;'>🎉 No missing skills detected! Great alignment!</p>"
    
    chips_html = '<div style="display: flex; flex-wrap: wrap; gap: 8px; margin-top: 6px; margin-bottom: 12px;">'
    for skill in sorted(skills):
        chips_html += f'<span style="background: linear-gradient(135deg, #e53935 0%, #e35d5b 100%); color: #ffffff; padding: 5px 12px; border-radius: 16px; font-size: 13px; font-weight: 500; display: inline-block; box-shadow: 0 2px 4px rgba(0,0,0,0.1);">{skill}</span>'
    chips_html += '</div>'
    return chips_html

