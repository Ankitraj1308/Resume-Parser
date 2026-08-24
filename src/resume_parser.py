import re
import datetime
from typing import Dict, List, Any
from src.skill_extractor import extract_skills_from_text

class ResumeParser:
    def __init__(self, raw_text: str):
        self.text = raw_text or ""
        self.lines = [line.strip() for line in self.text.split('\n') if line.strip()]

    def extract_email(self) -> str:
        """Extracts candidate email using regex."""
        email_pattern = r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}'
        match = re.search(email_pattern, self.text)
        return match.group(0) if match else "Not Found"

    def extract_phone(self) -> str:
        """Extracts candidate phone number using regex."""
        phone_patterns = [
            r'\+?\d{1,3}[-.\s]?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}', # Standard US/International
            r'\+?\d{10,13}', # Continuous digits with optional country code
            r'\(\d{3}\)\s*\d{3}[-.\s]?\d{4}'
        ]
        for pattern in phone_patterns:
            matches = re.finditer(pattern, self.text)
            for match in matches:
                phone_candidate = match.group(0).strip()
                # Exclude strings that look like years or ZIP codes
                digits_only = re.sub(r'\D', '', phone_candidate)
                if 10 <= len(digits_only) <= 13:
                    return phone_candidate
        return "Not Found"

    def extract_linkedin(self) -> str:
        """Extracts LinkedIn profile URL."""
        linkedin_pattern = r'(?:https?://)?(?:www\.)?linkedin\.com/in/[a-zA-Z0-9_-]+/?'
        match = re.search(linkedin_pattern, self.text, re.IGNORECASE)
        if match:
            url = match.group(0)
            return url if url.startswith('http') else 'https://' + url
        return "Not Found"

    def extract_github(self) -> str:
        """Extracts GitHub profile URL."""
        github_pattern = r'(?:https?://)?(?:www\.)?github\.com/[a-zA-Z0-9_-]+/?'
        match = re.search(github_pattern, self.text, re.IGNORECASE)
        if match:
            url = match.group(0)
            return url if url.startswith('http') else 'https://' + url
        return "Not Found"

    def extract_location(self) -> str:
        """Extracts a location using lightweight contact-line heuristics."""
        location_pattern = r'\b([A-Z][a-zA-Z\s]+,\s*[A-Z]{2,}|[A-Z][a-zA-Z\s]+,\s*[A-Z][a-zA-Z]+)\b'
        matches = re.findall(location_pattern, self.text[:800])
        for match in matches:
            match_str = match if isinstance(match, str) else match[0]
            if not any(kw in match_str.lower() for kw in ["university", "institute", "experience", "education"]):
                return match_str.strip()
                
        return "Not Found"

    def extract_name(self) -> str:
        """Extracts candidate name using top lines, spaCy PERSON entity, and heuristics."""
        ignore_words = {
            "resume", "curriculum", "vitae", "cv", "page", "email", "phone", "contact",
            "profile", "summary", "experience", "education", "skills", "projects",
            "certifications", "objective", "work", "address", "linkedin", "github"
        }

        # Check top 5 lines for a candidate name
        top_lines = self.lines[:5]
        
        # Heuristic for a title-case name at the top of a resume.
        for line in top_lines:
            # Skip line if it contains email, phone, or website URL
            if "@" in line or "http" in line or "www." in line or re.search(r'\d{5,}', line):
                continue
            
            words = line.split()
            # Clean words
            clean_words = [re.sub(r'[^a-zA-Z]', '', w) for w in words]
            clean_words = [w for w in clean_words if w]
            
            if 2 <= len(clean_words) <= 4:
                if not any(w.lower() in ignore_words for w in clean_words):
                    if all(w[0].isupper() for w in clean_words):
                        return " ".join(clean_words).title()

        return "Candidate Name Not Detected"

    def segment_sections(self) -> Dict[str, List[str]]:
        """
        Segments the resume text into standard section categories:
        Summary, Experience, Education, Projects, Certifications, Skills.
        """
        section_keywords = {
            "summary": [r'\b(?:summary|profile|about me|professional summary|executive summary|objective)\b'],
            "experience": [r'\b(?:experience|work experience|employment|employment history|work history|professional experience|internships)\b'],
            "education": [r'\b(?:education|academic background|academic qualifications|degrees|scholastic achievements)\b'],
            "projects": [r'\b(?:projects|personal projects|key projects|academic projects|technical projects)\b'],
            "certifications": [r'\b(?:certifications|certificates|licenses|training|credentials|professional certifications)\b'],
            "skills": [r'\b(?:skills|technical skills|technologies|proficiencies|core competencies|areas of expertise)\b']
        }

        sections = {
            "summary": [],
            "experience": [],
            "education": [],
            "projects": [],
            "certifications": [],
            "skills": [],
            "other": []
        }

        current_section = "summary"
        
        for line in self.lines:
            line_clean = line.strip()
            line_lower = line_clean.lower()
            
            # Check if this line is a section header (usually short, <= 6 words)
            words = line_clean.split()
            if len(words) <= 6:
                header_detected = None
                for sec_name, patterns in section_keywords.items():
                    for pattern in patterns:
                        if re.search(pattern, line_lower):
                            header_detected = sec_name
                            break
                    if header_detected:
                        break
                
                if header_detected:
                    current_section = header_detected
                    continue
            
            sections[current_section].append(line_clean)

        return sections

    def estimate_total_experience(self) -> str:
        """
        Estimates total work experience in years by analyzing date patterns (years / months).
        """
        # Prefer date ranges from the experience section. This prevents education
        # dates from inflating the estimate (for example, 2017-2021 study).
        experience_text = "\n".join(self.segment_sections()["experience"])
        date_source = experience_text or self.text
        year_matches = re.findall(r'\b(20\d{2}|19\d{2})\b', date_source)
        if not year_matches:
            return "Entry Level / Not Specified"
        
        years = [int(y) for y in year_matches if 1980 <= int(y) <= datetime.datetime.now().year + 1]
        if not years:
            return "Entry Level / Not Specified"
        
        min_year = min(years)
        max_year = max(years)
        
        current_year = datetime.datetime.now().year
        # If 'present', 'current', or 'now' appears near dates, max year is current year
        if re.search(r'\b(present|current|now)\b', date_source, re.IGNORECASE):
            max_year = max(max_year, current_year)
            
        diff = max_year - min_year
        if diff <= 0:
            return "Less than 1 Year"
        elif diff == 1:
            return "1 Year"
        else:
            return f"~{diff} Years"

    def generate_summary(self, name: str, skills: List[str], exp_years: str, education: List[str]) -> str:
        """
        Generates a concise professional resume summary based on extracted candidate details.
        """
        top_skills = ", ".join(skills[:5]) if skills else "various technical skills"
        edu_info = education[0] if education else "relevance in higher education"
        
        summary = (
            f"{name} is a professional with estimated experience of {exp_years}. "
            f"Demonstrates proficiency in key technical areas including {top_skills}. "
            f"Extracted background highlights qualifications in {edu_info}."
        )
        return summary

    def parse(self) -> Dict[str, Any]:
        """
        Performs full parse and returns structured result.
        """
        email = self.extract_email()
        phone = self.extract_phone()
        linkedin = self.extract_linkedin()
        github = self.extract_github()
        location = self.extract_location()
        name = self.extract_name()
        
        sections = self.segment_sections()
        skills_data = extract_skills_from_text(self.text)
        exp_years = self.estimate_total_experience()
        
        # Prepare section lists
        education_list = sections["education"] if sections["education"] else ["Education details not explicitly sectioned."]
        experience_list = sections["experience"] if sections["experience"] else ["Work experience details not explicitly sectioned."]
        projects_list = sections["projects"] if sections["projects"] else ["No separate projects section detected."]
        certifications_list = sections["certifications"] if sections["certifications"] else ["No separate certifications section detected."]
        
        summary = self.generate_summary(
            name=name,
            skills=skills_data["flat_list"],
            exp_years=exp_years,
            education=education_list
        )

        return {
            "candidate_info": {
                "name": name,
                "email": email,
                "phone": phone,
                "location": location,
                "linkedin": linkedin,
                "github": github,
                "total_experience": exp_years
            },
            "skills": skills_data,
            "education": education_list,
            "experience": experience_list,
            "projects": projects_list,
            "certifications": certifications_list,
            "summary": summary,
            "raw_sections": sections
        }

def parse_resume(raw_text: str) -> Dict[str, Any]:
    """Helper function to instantiate and run ResumeParser."""
    parser = ResumeParser(raw_text)
    return parser.parse()
