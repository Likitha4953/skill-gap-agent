from config.settings import settings

class ScoringEngine:
    def calculate_score(self, candidate: dict, job: dict, matched_skills: list, partial_skills: list) -> dict:
        req_skills = job.get("required_skills", [])
        pref_skills = job.get("preferred_skills", [])
        total_skills = len(req_skills) + (0.5 * len(pref_skills))
        
        if total_skills == 0:
            skill_score = 100.0
        else:
            # Required skills carry more weight
            req_matched = [s for s in matched_skills if s in req_skills]
            pref_matched = [s for s in matched_skills if s in pref_skills]
            req_partial = [s for s in partial_skills if s in req_skills]
            
            skill_points = len(req_matched) + (0.5 * len(pref_matched)) + (0.5 * len(req_partial))
            skill_score = min(100.0, (skill_points / total_skills) * 100)

        # Basic text-based heuristic for experience and education
        exp_score = 50.0  # Default
        job_exp = job.get("experience_level", "").lower()
        cand_exp = " ".join(candidate.get("experience", [])).lower()
        
        if job_exp == "entry" and "intern" in cand_exp:
            exp_score = 100.0
        elif job_exp in ["mid", "senior"] and cand_exp:
            exp_score = 80.0
            
        edu_score = 100.0 if candidate.get("education") else 50.0
        
        loc_score = 100.0
        job_loc = job.get("location", "").lower()
        cand_loc = candidate.get("location", "").lower()
        if job_loc and cand_loc and job_loc not in cand_loc and cand_loc not in job_loc and job.get("work_mode", "").lower() != "remote":
            loc_score = 50.0

        int_score = 50.0
        if any(job.get("title", "").lower() in i.lower() for i in candidate.get("interests", [])):
            int_score = 100.0

        total_score = (
            settings.WEIGHT_SKILLS * skill_score +
            settings.WEIGHT_EXPERIENCE * exp_score +
            settings.WEIGHT_EDUCATION * edu_score +
            settings.WEIGHT_LOCATION * loc_score +
            settings.WEIGHT_INTEREST * int_score
        )
        
        return {
            "total_score": round(total_score, 1),
            "breakdown": {
                "skills": round(skill_score, 1),
                "experience": round(exp_score, 1),
                "education": round(edu_score, 1),
                "location": round(loc_score, 1),
                "interest": round(int_score, 1)
            }
        }

scoring_engine = ScoringEngine()
