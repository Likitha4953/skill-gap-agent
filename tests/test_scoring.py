import pytest
from matching.scoring import scoring_engine
from matching.skill_matcher import skill_matcher
from matching.gap_calculator import gap_calculator

def test_score_calculation_perfect_match():
    candidate = {
        "experience": ["Mid level developer"],
        "education": [{"degree": "B.Tech"}],
        "location": "Bengaluru",
        "interests": ["Backend Development"]
    }
    job = {
        "required_skills": ["Python", "SQL"],
        "preferred_skills": ["Docker"],
        "experience_level": "Mid",
        "location": "Bengaluru",
        "work_mode": "Hybrid",
        "title": "Backend Developer"
    }
    
    # Simulate a scenario where all skills match perfectly
    matched_skills = ["Python", "SQL", "Docker"]
    partial_skills = []
    
    res = scoring_engine.calculate_score(candidate, job, matched_skills, partial_skills)
    
    assert res["breakdown"]["skills"] == 100.0
    assert res["breakdown"]["experience"] == 80.0 # mid level
    assert res["breakdown"]["education"] == 100.0
    assert res["breakdown"]["location"] == 100.0
    assert res["breakdown"]["interest"] == 100.0

def test_gap_calculator():
    match_result = {
        "job": {
            "required_skills": ["Python", "AWS"],
            "preferred_skills": ["Docker"]
        },
        "missing_required": ["AWS"],
        "missing_preferred": ["Docker"]
    }
    all_jobs = [
        {"required_skills": ["Python", "AWS"]},
        {"required_skills": ["Java", "AWS"]},
        {"required_skills": ["C++"]},
        {"required_skills": ["Go", "AWS"]}
    ]
    
    gaps = gap_calculator.identify_gaps(match_result, all_jobs)
    
    assert len(gaps) == 2
    
    aws_gap = next(g for g in gaps if g["skill_name"] == "AWS")
    assert aws_gap["type"] == "required"
    assert aws_gap["priority"] == "HIGH" # Required by 3/4 jobs > 10%
    
    docker_gap = next(g for g in gaps if g["skill_name"] == "Docker")
    assert docker_gap["type"] == "preferred"
    assert docker_gap["priority"] == "LOW"

def test_skill_matcher_exact():
    cand_skills = ["Python", "SQL"]
    job_skills = ["python", "AWS"]
    
    # we don't mock embeddings here, but exact match skips embedding calculation for "python"
    matched, partial, missing = skill_matcher.match_skills(cand_skills, job_skills)
    
    assert "python" in matched
    assert "AWS" in missing
