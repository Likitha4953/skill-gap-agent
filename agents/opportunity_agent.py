from matching.skill_matcher import skill_matcher
from matching.scoring import scoring_engine

class OpportunityAgent:
    def simulate_opportunity(self, candidate_profile: dict, all_jobs: list, new_skills: list) -> dict:
        # Original matches
        orig_skills = [s.get("name") for s in candidate_profile.get("skills", [])]
        
        def count_strong_matches(skills, threshold=80.0):
            count = 0
            job_scores = {}
            for job in all_jobs:
                all_job_skills = job.get("required_skills", []) + job.get("preferred_skills", [])
                matched, partial, _ = skill_matcher.match_skills(skills, all_job_skills)
                score_data = scoring_engine.calculate_score(candidate_profile, job, matched, partial)
                if score_data["total_score"] >= threshold:
                    count += 1
                job_scores[job["job_id"]] = score_data["total_score"]
            return count, job_scores

        orig_count, orig_scores = count_strong_matches(orig_skills)
        
        simulated_skills = list(set(orig_skills + new_skills))
        new_count, new_scores = count_strong_matches(simulated_skills)
        
        score_changes = {}
        for jid in orig_scores:
            before = orig_scores[jid]
            after = new_scores[jid]
            if after > before:
                # Find which job this is to give a better reason
                job = next((j for j in all_jobs if j["job_id"] == jid), None)
                matched_new = []
                if job:
                    job_skills = job.get("required_skills", []) + job.get("preferred_skills", [])
                    matched_new = [s for s in new_skills if any(js.lower() == s.lower() for js in job_skills)]
                
                reason_skills = matched_new if matched_new else new_skills
                score_changes[jid] = {
                    "before": before,
                    "after": after,
                    "reason": f"Adding {', '.join(reason_skills)} directly matched requirements/preferences for this role."
                }
                
        return {
            "skills_added": new_skills,
            "previous_strong_matches": orig_count,
            "new_strong_matches": new_count,
            "potential_gain": new_count - orig_count,
            "job_score_changes": score_changes
        }

    def get_highest_impact_skills(self, candidate_profile: dict, all_jobs: list, missing_skills: list) -> list:
        impacts = []
        for skill in missing_skills:
            res = self.simulate_opportunity(candidate_profile, all_jobs, [skill])
            gain = sum(c["after"] - c["before"] for c in res["job_score_changes"].values())
            impacts.append({
                "skill": skill,
                "score_gain": gain,
                "jobs_improved": len(res["job_score_changes"])
            })
        
        impacts.sort(key=lambda x: x["score_gain"], reverse=True)
        return [i["skill"] for i in impacts if i["score_gain"] > 0]

opportunity_agent = OpportunityAgent()
