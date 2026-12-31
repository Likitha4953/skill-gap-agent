from rag.vector_store import vector_store

class TrainingAgent:
    def recommend_courses(self, gaps: list) -> list:
        recommendations = []
        
        # Prioritize HIGH and required gaps
        high_gaps = [g for g in gaps if g["priority"] == "HIGH"]
        if not high_gaps:
            high_gaps = gaps
            
        seen_courses = set()
        
        for gap in high_gaps:
            skill = gap["skill_name"]
            # Search course vector store
            courses = vector_store.search_courses_by_skill(skill, top_k=2)
            
            for course in courses:
                cid = course["course_id"]
                if cid not in seen_courses:
                    seen_courses.add(cid)
                    
                    recommendations.append({
                        "course": course,
                        "skill_addressed": skill,
                        "relevance_score": round(course.get("relevance_score", 0) * 100, 1),
                        "why_recommended": [
                            f"{skill} is missing from your profile.",
                            f"It addresses a {gap['priority']}-priority gap.",
                            f"The course takes ~{course.get('duration_hours')} hours to complete."
                        ]
                    })
                    
        # Sort by relevance and duration (efficiency)
        recommendations.sort(key=lambda x: (x["relevance_score"], -x["course"].get("duration_hours", 100)), reverse=True)
        return recommendations

training_agent = TrainingAgent()
