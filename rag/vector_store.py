import faiss
import numpy as np
from typing import List, Dict, Any
from services.embedding_service import embedding_service
import json
import os
from config.settings import settings

class VectorStore:
    def __init__(self, dimension: int = 384): # all-MiniLM-L6-v2 dimension
        self.dimension = dimension
        self.job_index = faiss.IndexFlatL2(dimension)
        self.job_metadata: List[Dict[str, Any]] = []
        
        self.course_index = faiss.IndexFlatL2(dimension)
        self.course_metadata: List[Dict[str, Any]] = []
        
    def add_jobs(self, jobs: List[Dict[str, Any]]):
        if not jobs:
            return
        
        texts = [f"{j.get('title', '')} {j.get('description', '')} {' '.join(j.get('required_skills', []))}" for j in jobs]
        embeddings = embedding_service.get_embeddings(texts)
        faiss.normalize_L2(embeddings)
        self.job_index.add(embeddings)
        self.job_metadata.extend(jobs)
        
    def add_courses(self, courses: List[Dict[str, Any]]):
        if not courses:
            return
        
        texts = [f"{c.get('title', '')} {' '.join(c.get('skills', []))}" for c in courses]
        embeddings = embedding_service.get_embeddings(texts)
        faiss.normalize_L2(embeddings)
        self.course_index.add(embeddings)
        self.course_metadata.extend(courses)
        
    def search_jobs(self, query: str, top_k: int = 5) -> List[Dict[str, Any]]:
        if self.job_index.ntotal == 0:
            return []
        
        query_embedding = embedding_service.get_embedding(query)
        query_embedding = np.expand_dims(query_embedding, axis=0)
        faiss.normalize_L2(query_embedding)
        
        distances, indices = self.job_index.search(query_embedding, min(top_k, self.job_index.ntotal))
        
        results = []
        for i, idx in enumerate(indices[0]):
            if idx != -1:
                job = self.job_metadata[idx]
                job['similarity_score'] = float(1 - distances[0][i] / 2) # rough conversion from L2 to cosine sim if normalized
                results.append(job)
        return results

    def search_courses_by_skill(self, skill_name: str, top_k: int = 3) -> List[Dict[str, Any]]:
        if self.course_index.ntotal == 0:
            return []
            
        query_embedding = embedding_service.get_embedding(skill_name)
        query_embedding = np.expand_dims(query_embedding, axis=0)
        faiss.normalize_L2(query_embedding)
        
        distances, indices = self.course_index.search(query_embedding, min(top_k, self.course_index.ntotal))
        
        results = []
        for i, idx in enumerate(indices[0]):
            if idx != -1:
                course = self.course_metadata[idx].copy()
                course['relevance_score'] = float(1 - distances[0][i] / 2)
                results.append(course)
        return results

# Initialize a global vector store
vector_store = VectorStore()

# Load demo data into vector store on startup
def load_demo_data():
    base_dir = os.path.dirname(os.path.dirname(__file__))
    
    jobs_path = os.path.join(base_dir, "data", "jobs.json")
    if os.path.exists(jobs_path):
        with open(jobs_path, 'r', encoding='utf-8') as f:
            jobs = json.load(f)
            vector_store.add_jobs(jobs)
            
    courses_path = os.path.join(base_dir, "data", "courses.json")
    if os.path.exists(courses_path):
        with open(courses_path, 'r', encoding='utf-8') as f:
            courses = json.load(f)
            vector_store.add_courses(courses)

load_demo_data()
