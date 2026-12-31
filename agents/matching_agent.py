from matching.skill_matcher import skill_matcher
from matching.scoring import scoring_engine

class MatchingAgent:
    def process_matches(self, candidate_profile: dict, jobs: list) -> list:
        cand_skills = [s.get("name") for s in candidate_profile.get("skills", [])]
        
        results = []
        for job in jobs:
            all_job_skills = job.get("required_skills", []) + job.get("preferred_skills", [])
            
            matched, partial, missing = skill_matcher.match_skills(cand_skills, all_job_skills)
            
            score_data = scoring_engine.calculate_score(candidate_profile, job, matched, partial)
            
            # Identify missing required vs preferred
            missing_req = [s for s in missing if s in job.get("required_skills", [])]
            missing_pref = [s for s in missing if s in job.get("preferred_skills", [])]
            
            results.append({
                "job": job,
                "score": score_data["total_score"],
                "breakdown": score_data["breakdown"],
                "matched_skills": matched,
                "partial_matches": partial,
                "missing_required": missing_req,
                "missing_preferred": missing_pref
            })
            
        # Sort by score descending
        results.sort(key=lambda x: x["score"], reverse=True)
        return results

matching_agent = MatchingAgent()
