from rag.vector_store import vector_store
from services.job_api_service import job_api_service

class JobRetrievalAgent:
    def retrieve_jobs(self, candidate_profile: dict) -> list:
        # Build search query from profile
        skills = [s.get("name") for s in candidate_profile.get("skills", [])]
        interests = candidate_profile.get("interests", [])
        
        query_parts = []
        if skills:
            query_parts.append(" ".join(skills))
        if interests:
            query_parts.append(" ".join(interests))
            
        query = " ".join(query_parts)
        if not query:
            query = "Software Developer" # Fallback
            
        location = candidate_profile.get("location", "India")
        
        # 1. Try Adzuna Live API
        api_jobs = job_api_service.search_jobs(query, location)
        if api_jobs:
            return api_jobs
            
        # 2. Fallback to Vector Search on local curated jobs
        # In a real app, we'd add API jobs to vector store dynamically.
        # Here we just search the pre-loaded curated jobs.
        local_jobs = vector_store.search_jobs(query, top_k=10)
        
        # Filter by location heuristically if possible
        if location and location.lower() != "unknown" and location.lower() != "india":
            filtered = [j for j in local_jobs if location.lower() in j.get("location", "").lower()]
            if filtered:
                return filtered
                
        return local_jobs

job_retrieval_agent = JobRetrievalAgent()
