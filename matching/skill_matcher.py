from services.embedding_service import embedding_service
import numpy as np

class SkillMatcher:
    def __init__(self, threshold=0.85, partial_threshold=0.65):
        self.threshold = threshold
        self.partial_threshold = partial_threshold

    def match_skills(self, candidate_skills: list[str], job_skills: list[str]) -> tuple[list[str], list[str], list[str]]:
        """
        Returns: matched, partial_matches, missing
        """
        if not job_skills:
            return [], [], []
            
        if not candidate_skills:
            return [], [], job_skills

        # Compute embeddings
        cand_embeds = embedding_service.get_embeddings(candidate_skills)
        job_embeds = embedding_service.get_embeddings(job_skills)
        
        matched = []
        partial = []
        missing = []
        
        for i, j_skill in enumerate(job_skills):
            j_vec = job_embeds[i]
            best_sim = 0.0
            
            # Exact match check first
            if j_skill.lower() in [s.lower() for s in candidate_skills]:
                matched.append(j_skill)
                continue
                
            # Semantic match
            for c_vec in cand_embeds:
                sim = embedding_service.cosine_similarity(j_vec, c_vec)
                if sim > best_sim:
                    best_sim = sim
                    
            if best_sim >= self.threshold:
                matched.append(j_skill)
            elif best_sim >= self.partial_threshold:
                partial.append(j_skill)
            else:
                missing.append(j_skill)
                
        return matched, partial, missing

skill_matcher = SkillMatcher()
