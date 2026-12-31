class GapCalculator:
    def identify_gaps(self, match_result: dict, all_jobs: list) -> list:
        job = match_result.get("job", {})
        missing_req = match_result.get("missing_required", [])
        missing_pref = match_result.get("missing_preferred", [])
        
        gaps = []
        for skill in missing_req:
            # Calculate how many jobs require this skill to determine priority
            req_count = sum(1 for j in all_jobs if skill in j.get("required_skills", []))
            
            priority = "HIGH"
            if req_count <= len(all_jobs) * 0.1:
                priority = "MEDIUM"
                
            gaps.append({
                "skill_name": skill,
                "status": "Missing",
                "evidence": f"No explicit {skill} experience found.",
                "why_it_matters": f"{skill} is required by {req_count} relevant jobs in the dataset.",
                "why_it_affects_this_job": f"This role explicitly requires {skill} for its day-to-day operations.",
                "candidate_context": "The candidate's profile lacks evidence for this specific requirement.",
                "priority": priority,
                "type": "required"
            })
            
        for skill in missing_pref:
            gaps.append({
                "skill_name": skill,
                "status": "Missing",
                "evidence": f"No explicit {skill} experience found.",
                "why_it_matters": f"{skill} is a preferred skill that could provide a competitive advantage.",
                "why_it_affects_this_job": f"The employer lists {skill} as preferred.",
                "candidate_context": "Adding this skill would boost the match score.",
                "priority": "LOW",
                "type": "preferred"
            })
            
        return gaps

gap_calculator = GapCalculator()
