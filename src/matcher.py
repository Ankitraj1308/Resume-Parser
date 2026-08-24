import re
from typing import Dict, List, Any
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from src.skill_extractor import extract_skills_from_text

class JobMatcher:
    def __init__(self):
        pass

    def calculate_tfidf_similarity(self, resume_text: str, jd_text: str) -> float:
        """
        Computes cosine similarity between TF-IDF representations of resume and JD text.
        """
        if not resume_text or not jd_text:
            return 0.0
        
        try:
            vectorizer = TfidfVectorizer(stop_words='english', max_features=5000)
            tfidf_matrix = vectorizer.fit_transform([resume_text, jd_text])
            similarity = cosine_similarity(tfidf_matrix[0:1], tfidf_matrix[1:2])[0][0]
            return float(similarity)
        except Exception as e:
            print(f"Error in TF-IDF similarity: {e}")
            return 0.0

    def match(self, resume_text: str, jd_text: str, resume_skills: List[str] = None) -> Dict[str, Any]:
        """
        Compares resume text and skills against a job description.
        Returns match percentage, matching skills, missing skills, match level, and recommendations.
        """
        if not jd_text.strip():
            return {
                "error": "Job description is empty. Please paste a valid job description to perform matching."
            }

        # Extract skills from JD
        jd_skills_data = extract_skills_from_text(jd_text)
        jd_skills = set(jd_skills_data["flat_list"])

        # Extract skills from Resume if not provided
        if resume_skills is None:
            resume_skills_data = extract_skills_from_text(resume_text)
            res_skills = set(resume_skills_data["flat_list"])
        else:
            res_skills = set(resume_skills)

        # Find skill overlap
        matching_skills = sorted(list(res_skills.intersection(jd_skills)))
        missing_skills = sorted(list(jd_skills.difference(res_skills)))
        
        # Calculate Skill Overlap Score
        if len(jd_skills) > 0:
            skill_match_ratio = len(matching_skills) / len(jd_skills)
        else:
            skill_match_ratio = 0.5  # Neutral default if no specific skills found in JD

        # Calculate TF-IDF Text Similarity
        tfidf_sim = self.calculate_tfidf_similarity(resume_text, jd_text)

        # Weighted combined score: 60% skill overlap + 40% TF-IDF text similarity
        combined_score = (0.6 * skill_match_ratio + 0.4 * tfidf_sim) * 100
        
        # Clamp score between 0 and 100
        final_score = int(round(max(0, min(100, combined_score))))

        # Determine Match Recommendation Category
        if final_score >= 80:
            recommendation = "Strong Match"
            badge_color = "#2e7d32"  # Green
            advice = "Your background is an excellent fit for this position! Highlight your key achievements in these matching technical areas during your interview."
        elif final_score >= 65:
            recommendation = "Good Match"
            badge_color = "#1565c0"  # Blue
            advice = "You possess a solid foundation for this role. Consider tailoring your resume to emphasize the missing skills if you have experience with them."
        elif final_score >= 50:
            recommendation = "Moderate Match"
            badge_color = "#f57c00"  # Orange
            advice = "You match several key requirements, but there are notable skill gaps. Highlight transferable skills or projects related to the role."
        else:
            recommendation = "Low Match"
            badge_color = "#c62828"  # Red
            advice = "The candidate profile shows limited overlap with this job description. Consider acquiring or adding more relevant skills listed in the job post."

        # Top recommended skills to add (up to 5 missing skills)
        recommended_skills = missing_skills[:6]

        return {
            "match_score": final_score,
            "recommendation": recommendation,
            "badge_color": badge_color,
            "matching_skills": matching_skills,
            "missing_skills": missing_skills,
            "recommended_skills": recommended_skills,
            "jd_skills_count": len(jd_skills),
            "matching_skills_count": len(matching_skills),
            "advice": advice
        }

def match_resume_to_jd(resume_text: str, jd_text: str, resume_skills: List[str] = None) -> Dict[str, Any]:
    """Helper function to run JobMatcher."""
    matcher = JobMatcher()
    return matcher.match(resume_text, jd_text, resume_skills)
