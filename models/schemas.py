from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any

class SkillEvidence(BaseModel):
    name: str
    confidence: float
    evidence: List[str]

class Education(BaseModel):
    degree: Optional[str] = None
    branch: Optional[str] = None
    year: Optional[str] = None
    institution: Optional[str] = None

class CandidateProfile(BaseModel):
    name: Optional[str] = None
    education: Optional[Education] = None
    location: Optional[str] = None
    skills: List[SkillEvidence] = []
    projects: List[str] = []
    experience: List[str] = []
    interests: List[str] = []
    certifications: List[str] = []

class Job(BaseModel):
    job_id: str
    title: str
    company: str
    location: str
    work_mode: str
    description: str
    required_skills: List[str]
    preferred_skills: List[str]
    education: List[str]
    experience_level: str
    salary_range: str
    source: str
    source_url: str
    posted_date: str
    data_type: str

class Course(BaseModel):
    course_id: str
    title: str
    provider: str
    skills: List[str]
    level: str
    duration_hours: int
    cost: str
    url: str
    certificate: bool
    project_based: bool

class MatchScoreBreakdown(BaseModel):
    skills: float
    experience: float
    education: float
    location: float
    interest: float

class JobMatchResult(BaseModel):
    job_id: str
    job_title: str
    company: str
    location: str
    match_score: float
    breakdown: MatchScoreBreakdown
    matched_skills: List[str]
    partial_matches: List[str]
    missing_required_skills: List[str]
    missing_preferred_skills: List[str]
    explanation: str

class GapAnalysisExplanation(BaseModel):
    skill_name: str
    status: str
    evidence: str
    why_it_matters: str
    why_it_affects_this_job: str
    candidate_context: str
    priority: str

class GapAnalysisResult(BaseModel):
    job_id: str
    matched_skills: List[str]
    partial_matches: List[str]
    missing_required_skills: List[str]
    missing_preferred_skills: List[str]
    explanations: List[GapAnalysisExplanation]

class TrainingRecommendation(BaseModel):
    course: Course
    skill_addressed: str
    relevance_score: float
    why_recommended: List[str]

class RoadmapStep(BaseModel):
    week: int
    focus: str
    tasks: List[str]
    course_ids: List[str]

class OpportunitySimulation(BaseModel):
    skills_added: List[str]
    previous_strong_matches: int
    new_strong_matches: int
    potential_gain: int
    job_score_changes: Dict[str, Dict[str, Any]] # job_id -> {"before": float, "after": float, "reason": str}
