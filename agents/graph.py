from typing import TypedDict, List, Dict, Any, Optional
from langgraph.graph import StateGraph, END
from agents.profile_agent import profile_agent
from agents.job_retrieval_agent import job_retrieval_agent
from agents.matching_agent import matching_agent
from agents.gap_analysis_agent import gap_analysis_agent
from agents.training_agent import training_agent

# Define the State
class WorkflowState(TypedDict):
    raw_input: str
    candidate_profile: dict
    all_jobs: list
    match_results: list
    selected_job_id: Optional[str]
    gap_analysis: dict
    training_recommendations: list
    opportunity_analysis: dict
    overall_summary: str
    audit_trail: list

def parse_profile_node(state: WorkflowState) -> WorkflowState:
    text = state.get("raw_input", "")
    profile = profile_agent.extract_profile(text)
    state["candidate_profile"] = profile
    state["audit_trail"].append("Extracted structured profile from raw input.")
    return state

def retrieve_jobs_node(state: WorkflowState) -> WorkflowState:
    profile = state["candidate_profile"]
    jobs = job_retrieval_agent.retrieve_jobs(profile)
    state["all_jobs"] = jobs
    state["audit_trail"].append(f"Retrieved {len(jobs)} relevant jobs based on profile.")
    return state

def calculate_matches_node(state: WorkflowState) -> WorkflowState:
    profile = state["candidate_profile"]
    jobs = state["all_jobs"]
    results = matching_agent.process_matches(profile, jobs)
    state["match_results"] = results
    state["audit_trail"].append(f"Calculated match scores for {len(results)} jobs.")
    return state

def analyze_gaps_node(state: WorkflowState) -> WorkflowState:
    results = state.get("match_results", [])
    jobs = state.get("all_jobs", [])
    
    # We analyze gaps for all matched jobs to allow user to switch context in UI
    analysis = gap_analysis_agent.analyze_gaps(results, jobs)
    state["gap_analysis"] = analysis
    state["audit_trail"].append(f"Performed gap analysis across matched jobs.")
    
    if results:
        top_match = results[0]
        state["overall_summary"] = gap_analysis_agent.generate_overall_summary(top_match, state["candidate_profile"])
        
    return state

def recommend_training_node(state: WorkflowState) -> WorkflowState:
    analysis = state.get("gap_analysis", {})
    results = state.get("match_results", [])
    
    if results:
        top_job_id = results[0]["job"]["job_id"]
        gaps = analysis.get(top_job_id, {}).get("explanations", [])
        recs = training_agent.recommend_courses(gaps)
        state["training_recommendations"] = recs
        state["audit_trail"].append(f"Generated {len(recs)} training recommendations for top gaps.")
    
    return state

# Build the Graph
def build_graph():
    workflow = StateGraph(WorkflowState)
    
    workflow.add_node("parse_profile", parse_profile_node)
    workflow.add_node("retrieve_jobs", retrieve_jobs_node)
    workflow.add_node("calculate_matches", calculate_matches_node)
    workflow.add_node("analyze_gaps", analyze_gaps_node)
    workflow.add_node("recommend_training", recommend_training_node)
    
    workflow.set_entry_point("parse_profile")
    workflow.add_edge("parse_profile", "retrieve_jobs")
    workflow.add_edge("retrieve_jobs", "calculate_matches")
    workflow.add_edge("calculate_matches", "analyze_gaps")
    workflow.add_edge("analyze_gaps", "recommend_training")
    workflow.add_edge("recommend_training", END)
    
    return workflow.compile()

agent_graph = build_graph()
