import streamlit as st
import os
import io
import time
from config.settings import settings
from agents.graph import agent_graph
from agents.opportunity_agent import opportunity_agent
from utils.parsers import DocumentParser, SpeechParser

st.set_page_config(page_title="Skill-Gap Matching Agent", page_icon="🎯", layout="wide")

def initialize_session_state():
    if 'workflow_state' not in st.session_state:
        st.session_state.workflow_state = None
    if 'processing' not in st.session_state:
        st.session_state.processing = False
    if 'simulated_opportunity' not in st.session_state:
        st.session_state.simulated_opportunity = None

def run_workflow(raw_input: str):
    st.session_state.processing = True
    try:
        # We start the graph
        initial_state = {
            "raw_input": raw_input,
            "candidate_profile": {},
            "all_jobs": [],
            "match_results": [],
            "selected_job_id": None,
            "gap_analysis": {},
            "training_recommendations": [],
            "opportunity_analysis": {},
            "overall_summary": "",
            "audit_trail": ["Workflow started."]
        }
        
        final_state = agent_graph.invoke(initial_state)
        st.session_state.workflow_state = final_state
        st.session_state.simulated_opportunity = None
    except Exception as e:
        st.error(f"Error during processing: {e}")
    finally:
        st.session_state.processing = False

initialize_session_state()

# -- Sidebar: Input Methods --
with st.sidebar:
    st.title("🎯 Candidate Input")
    st.markdown("Upload your profile or describe your skills.")
    
    input_method = st.radio("Method", ["Resume (PDF/Image)", "Free Text", "Voice"])
    
    raw_text = None
    
    if input_method == "Resume (PDF/Image)":
        uploaded_file = st.file_uploader("Upload Resume", type=["pdf", "png", "jpg", "jpeg"])
        if st.button("Process Resume") and uploaded_file:
            with st.spinner("Extracting text..."):
                if uploaded_file.name.lower().endswith(".pdf"):
                    raw_text = DocumentParser.parse_pdf(uploaded_file.read())
                else:
                    raw_text = DocumentParser.parse_image(uploaded_file.read())
    elif input_method == "Free Text":
        free_text = st.text_area("Describe your background, skills, and interests:", height=200)
        if st.button("Process Text") and free_text:
            raw_text = free_text
    elif input_method == "Voice":
        if SpeechParser.is_available():
            st.markdown("Use your microphone to describe your background.")
            if st.button("🎤 Start Recording"):
                with st.spinner("Listening..."):
                    raw_text = SpeechParser.recognize_speech_from_mic()
                    st.info(f"Captured: {raw_text}")
        else:
            st.warning("⚠️ Voice input is currently unavailable because the required dependencies (SpeechRecognition, PyAudio) are not installed. Please use 'Resume' or 'Free Text' instead.")

    if raw_text:
        run_workflow(raw_text)

# -- Main Application --
if not st.session_state.workflow_state:
    st.title("Turn Your Skills Into Your Next Opportunity")
    st.markdown("Upload your resume, discover relevant jobs, identify the skills you're missing, and get a personalized path to close the gap.")
    st.info("👈 Please provide your profile using the sidebar to begin.")
else:
    state = st.session_state.workflow_state
    
    tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
        "👤 Profile", "🎯 Matches", "⚠️ Gap Analysis", "📚 Training & Roadmap", "🚀 Simulator", "🔍 Audit & Explain"
    ])
    
    with tab1:
        st.header("Extracted Profile")
        profile = state.get("candidate_profile", {})
        
        st.subheader(profile.get("name", "Unknown Candidate"))
        st.write(f"**Location:** {profile.get('location', 'Not specified')}")
        
        st.markdown("### Skills")
        for skill in profile.get("skills", []):
            with st.expander(f"{skill.get('name')} - {int(skill.get('confidence', 0)*100)}% Confidence"):
                st.write("**Evidence:**")
                for ev in skill.get("evidence", []):
                    st.write(f"- {ev}")
                    
        st.markdown("### Experience & Projects")
        for exp in profile.get("experience", []) + profile.get("projects", []):
            st.write(f"- {exp}")

    with tab2:
        st.header("Job Matches")
        st.success(state.get("overall_summary", ""))
        
        matches = state.get("match_results", [])
        for match in matches:
            job = match["job"]
            score = match["score"]
            with st.expander(f"[{score}%] {job['title']} at {job['company']}"):
                col1, col2 = st.columns(2)
                with col1:
                    st.write("**Match Breakdown:**")
                    st.json(match["breakdown"])
                    st.write("**Matched Skills:**", ", ".join(match["matched_skills"]))
                    st.write("**Missing Required:**", ", ".join(match["missing_required"]))
                with col2:
                    st.write("**Job Description:**")
                    st.write(job["description"][:200] + "...")
                    st.write(f"Location: {job['location']} | Salary: {job['salary_range']}")
                    st.markdown(f"[View full posting]({job['source_url']})")

    with tab3:
        st.header("Skill Gap Analysis")
        matches = state.get("match_results", [])
        if matches:
            top_match = matches[0]
            job = top_match["job"]
            st.subheader(f"Gaps for: {job['title']} at {job['company']}")
            
            analysis = state.get("gap_analysis", {}).get(job["job_id"], {})
            explanations = analysis.get("explanations", [])
            
            if not explanations:
                st.success("No major skill gaps identified for this role!")
            else:
                for gap in explanations:
                    color = "red" if gap["priority"] == "HIGH" else "orange" if gap["priority"] == "MEDIUM" else "gray"
                    with st.expander(f"[{gap['priority']}] {gap['skill_name']} ({gap['type']})"):
                        st.write(f"**Status:** {gap['status']}")
                        st.write(f"**Evidence:** {gap['evidence']}")
                        st.write(f"**Why it matters:** {gap['why_it_matters']}")
                        st.write(f"**Role context:** {gap['why_it_affects_this_job']}")
                        
    with tab4:
        st.header("Training Recommendations")
        recs = state.get("training_recommendations", [])
        if not recs:
            st.info("No critical training needed right now.")
        else:
            for rec in recs:
                course = rec["course"]
                with st.expander(f"{course['title']} by {course['provider']} (Addresses: {rec['skill_addressed']})"):
                    st.write(f"**Level:** {course['level']} | **Duration:** {course['duration_hours']} hrs | **Cost:** {course['cost']}")
                    st.write(f"**Why recommended:**")
                    for reason in rec['why_recommended']:
                        st.write(f"- {reason}")
                    st.markdown(f"[Go to Course]({course['url']})")
                    
        st.markdown("---")
        st.subheader("Personalized Roadmap")
        if recs:
            st.write("**Week 1-2:** Focus on highest priority gap -", recs[0]["skill_addressed"])
            st.write(f"Action: Complete '{recs[0]['course']['title']}' ({recs[0]['course']['duration_hours']} hours).")
            if len(recs) > 1:
                st.write("**Week 3-4:** Focus on secondary gap -", recs[1]["skill_addressed"])
                st.write(f"Action: Complete '{recs[1]['course']['title']}' ({recs[1]['course']['duration_hours']} hours).")
        else:
            st.write("Keep refining your existing skills by building projects!")

    with tab5:
        st.header("Opportunity Simulator")
        st.write("What if you acquired new skills? Select skills to simulate how your job matches change.")
        
        matches = state.get("match_results", [])
        all_missing = set()
        for m in matches:
            for req in m.get("missing_required", []):
                all_missing.add(req)
            for pref in m.get("missing_preferred", []):
                all_missing.add(pref)
                
        if all_missing:
            highest_impact = opportunity_agent.get_highest_impact_skills(
                state["candidate_profile"],
                state["all_jobs"],
                list(all_missing)
            )
            default_selection = highest_impact[:2] if highest_impact else []
            
            ordered_options = highest_impact + [s for s in all_missing if s not in highest_impact]
            selected_skills = st.multiselect("Select skills to 'learn' (sorted by impact):", ordered_options, default=default_selection)
            
            if st.button("Run Simulation"):
                sim_res = opportunity_agent.simulate_opportunity(
                    state["candidate_profile"],
                    state["all_jobs"],
                    selected_skills
                )
                st.session_state.simulated_opportunity = sim_res
                
            if st.session_state.simulated_opportunity:
                res = st.session_state.simulated_opportunity
                st.metric("Previous Strong Matches (>80%)", res["previous_strong_matches"])
                st.metric("New Strong Matches", res["new_strong_matches"], delta=res["potential_gain"])
                
                st.write("### Impact on Jobs")
                for jid, changes in res["job_score_changes"].items():
                    job_title = next((j["title"] for j in state["all_jobs"] if j["job_id"] == jid), "Unknown")
                    st.write(f"**{job_title}**: {changes['before']}% ➡️ {changes['after']}%")
                    st.caption(f"*{changes['reason']}*")
        else:
            st.info("You don't have any missing skills identified from the top matches!")

    with tab6:
        st.header("🔍 Explainability Audit Trail")
        st.write("The system must never be a black box. Here is the verifiable trace of its decisions.")
        
        for idx, event in enumerate(state.get("audit_trail", [])):
            st.write(f"{idx+1}. {event}")
            
        st.markdown("### Decision Rules")
        st.write("- **Match Calculation:** Uses deterministic cosine similarity on embeddings for skill semantic matching. Scores are 50% skills, 20% experience, 15% education, 10% location, 5% interest. (No LLM hallucinations).")
        st.write("- **Gap Detection:** Strictly identifies missing requirements by comparing the normalized candidate skills against structured job data.")
        st.write("- **Course Ranking:** Prioritizes courses that address `HIGH` priority required gaps in the shortest duration.")
