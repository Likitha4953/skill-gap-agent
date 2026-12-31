from matching.gap_calculator import gap_calculator
from services.llm_service import llm_service
import json

class GapAnalysisAgent:
    def analyze_gaps(self, match_results: list, all_jobs: list) -> dict:
        analysis = {}
        for result in match_results:
            job_id = result["job"]["job_id"]
            gaps = gap_calculator.identify_gaps(result, all_jobs)
            
            # Use LLM to refine the natural language explanation if available
            # In a production app, we would batch this or only do it on-demand for a single job
            # Here we just use the deterministic deterministic explanations for speed, 
            # and only use LLM for an overall summary.
            
            analysis[job_id] = {
                "job_id": job_id,
                "matched_skills": result["matched_skills"],
                "partial_matches": result["partial_matches"],
                "missing_required_skills": result["missing_required"],
                "missing_preferred_skills": result["missing_preferred"],
                "explanations": gaps
            }
            
        return analysis
        
    def generate_overall_summary(self, top_match: dict, candidate: dict) -> str:
        prompt = f"""
        Based on the candidate's profile and their top job match, provide a 2-3 sentence 
        encouraging summary of their standing and their biggest skill gap.
        
        Candidate Skills: {[s.get('name') for s in candidate.get('skills', [])]}
        Top Job: {top_match['job'].get('title')}
        Matched: {top_match.get('matched_skills')}
        Missing Required: {top_match.get('missing_required')}
        """
        
        if llm_service.is_available():
            # In this case we just want text, so we'll construct a simple schema 
            # or just use the json parser with a strict structure.
            try:
                res = llm_service.generate_json(prompt, schema={"type": "object", "properties": {"summary": {"type": "string"}}})
                return res.get("summary", "Summary generation failed.")
            except:
                pass
                
        return f"You are a strong match for {top_match['job'].get('title')} with skills like {', '.join(top_match.get('matched_skills', []))}. Consider learning {', '.join(top_match.get('missing_required', ['new skills']))} to improve your chances."

gap_analysis_agent = GapAnalysisAgent()
