import re
import os
from typing import Dict, List, Set, Tuple, Any
from src.utils import load_skills_db

class SkillExtractor:
    def __init__(self, skills_json_path: str = "data/skills.json"):
        self.skills_db = load_skills_db(skills_json_path)
        self.compiled_patterns = self._precompile_patterns()

    def _precompile_patterns(self) -> Dict[str, List[Tuple[str, re.Pattern]]]:
        """
        Precompiles regex patterns for every skill to ensure fast and accurate matching.
        Handles tricky skill names like C++, C#, .NET, R, Go, Node.js safely.
        """
        patterns_by_category = {}
        
        for category, skill_list in self.skills_db.items():
            compiled_list = []
            for skill in skill_list:
                escaped_skill = re.escape(skill)
                
                # Special cases for skills with special characters or very short names
                if skill.lower() in ["c", "r"]:
                    # Exact word boundary, requiring non-alphanumeric or start/end
                    pattern = re.compile(rf'(?:^|(?<=[^a-zA-Z0-9_#+.]))\b{escaped_skill}\b(?:$|(?=[^a-zA-Z0-9_#+.]))', re.IGNORECASE)
                elif skill.lower() in ["c++", "c#", ".net"]:
                    pattern = re.compile(rf'(?:^|(?<=\s)){escaped_skill}(?:$|(?=[\s,.;:]))', re.IGNORECASE)
                elif skill.lower() in ["go", "golang"]:
                    pattern = re.compile(rf'\b(golang|go\s+language)\b|\bgo\b(?=\s*(?:developer|engineer|programming|code|backend))', re.IGNORECASE)
                else:
                    # General word boundary pattern
                    pattern = re.compile(rf'\b{escaped_skill}\b', re.IGNORECASE)
                
                compiled_list.append((skill, pattern))
            patterns_by_category[category] = compiled_list
            
        return patterns_by_category

    def extract_skills(self, text: str) -> Dict[str, Any]:
        """
        Extracts skills from text, categorized by domain and as a flat list.
        """
        if not text:
            return {"categorized": {}, "flat_list": [], "count": 0}
        
        categorized_found = {}
        flat_skills_found = set()
        
        for category, skill_patterns in self.compiled_patterns.items():
            matched_in_category = []
            for skill_name, pattern in skill_patterns:
                if pattern.search(text):
                    matched_in_category.append(skill_name)
                    flat_skills_found.add(skill_name)
            
            if matched_in_category:
                categorized_found[category] = sorted(list(set(matched_in_category)))
                
        return {
            "categorized": categorized_found,
            "flat_list": sorted(list(flat_skills_found)),
            "count": len(flat_skills_found)
        }

# Global singleton helper
_extractor_instance = None

def get_skill_extractor(skills_json_path: str = "data/skills.json") -> SkillExtractor:
    global _extractor_instance
    if _extractor_instance is None:
        _extractor_instance = SkillExtractor(skills_json_path)
    return _extractor_instance

def extract_skills_from_text(text: str) -> Dict[str, Any]:
    """
    Convenience helper function to extract skills from text.
    """
    extractor = get_skill_extractor()
    return extractor.extract_skills(text)
