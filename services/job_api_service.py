import json
import os
import httpx
from config.settings import settings

class JobApiService:
    def __init__(self):
        self.app_id = settings.ADZUNA_APP_ID
        self.app_key = settings.ADZUNA_APP_KEY
        
    def get_local_jobs(self) -> list:
        base_dir = os.path.dirname(os.path.dirname(__file__))
        jobs_path = os.path.join(base_dir, "data", "jobs.json")
        try:
            with open(jobs_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            print(f"Error loading local jobs: {e}")
            return []

    def search_jobs(self, query: str, location: str = "in") -> list:
        # Fallback to demo mode if explicitly set, or if API keys are missing
        if settings.DEMO_MODE or not self.app_id or not self.app_key or self.app_id == "your_adzuna_app_id":
            return self.get_local_jobs()
            
        # Adzuna API Integration
        url = f"https://api.adzuna.com/v1/api/jobs/{location}/search/1"
        params = {
            "app_id": self.app_id,
            "app_key": self.app_key,
            "results_per_page": 20,
            "what": query,
            "content-type": "application/json"
        }
        
        try:
            # Using synchronous HTTP client for simplicity in this agent architecture
            response = httpx.get(url, params=params, timeout=10.0)
            response.raise_for_status()
            data = response.json()
            return self._normalize_adzuna_jobs(data.get("results", []))
        except Exception as e:
            print(f"Adzuna API failed, falling back to local jobs: {e}")
            return self.get_local_jobs()
            
    def _normalize_adzuna_jobs(self, results: list) -> list:
        normalized = []
        for i, job in enumerate(results):
            # Extract skills heuristically or default to query (Adzuna doesn't provide structured skills usually)
            description = job.get("description", "")
            
            # This is a very simplified normalization for live data
            normalized.append({
                "job_id": str(job.get("id", f"LIVE_{i}")),
                "title": job.get("title", "Unknown Title"),
                "company": job.get("company", {}).get("display_name", "Unknown Company"),
                "location": job.get("location", {}).get("display_name", "Unknown Location"),
                "work_mode": "Unknown",
                "description": description,
                "required_skills": [], # Would need LLM extraction in a real robust pipeline
                "preferred_skills": [],
                "education": ["Any"],
                "experience_level": "Unknown",
                "salary_range": f"{job.get('salary_min', 'N/A')} - {job.get('salary_max', 'N/A')}",
                "source": "Adzuna API",
                "source_url": job.get("redirect_url", ""),
                "posted_date": job.get("created", ""),
                "data_type": "live_api"
            })
        return normalized

job_api_service = JobApiService()
