import json
import os
from services.llm_service import llm_service
from models.schemas import CandidateProfile

class ProfileAgent:
    def __init__(self):
        # Load skill aliases for normalization
        base_dir = os.path.dirname(os.path.dirname(__file__))
        skills_path = os.path.join(base_dir, "data", "skills.json")
        self.skill_aliases = {}
        if os.path.exists(skills_path):
            with open(skills_path, 'r', encoding='utf-8') as f:
                self.skill_aliases = json.load(f)

    def extract_profile(self, text: str) -> dict:
        prompt = f"""
        Extract the candidate's profile from the following text into structured JSON.
        
        Rules for Skills:
        1. Distinguish between knowing/using a skill vs just mentioning it in passing or wanting to learn it.
        2. Provide confidence (0.0 to 1.0) and exactly where in the text (evidence) you found it.
        
        Text:
        {text}
        """
        
        # Pydantic model to dict for Gemini schema
        schema = CandidateProfile.model_json_schema()
        
        profile_data = llm_service.generate_json(prompt, schema=schema)
        
        if not profile_data:
            # Fallback for offline demo mode
            profile_data = {
                "name": "Extracted Candidate",
                "location": "Unknown",
                "skills": [{"name": "Python", "confidence": 0.8, "evidence": ["Fallback Mode Extraction"]}]
            }

        # Normalize skills
        self._normalize_skills(profile_data)
        return profile_data
        
    def _normalize_skills(self, profile_data: dict):
        if "skills" not in profile_data:
            return
            
        for skill_entry in profile_data["skills"]:
            raw_name = skill_entry.get("name", "")
            # Basic normalization (case insensitive match if possible)
            for alias, canonical in self.skill_aliases.items():
                if raw_name.lower() == alias.lower() or raw_name.lower() == canonical.lower():
                    skill_entry["name"] = canonical
                    break

profile_agent = ProfileAgent()
