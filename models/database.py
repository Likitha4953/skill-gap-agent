import sqlite3
import os
import json
from config.settings import settings

def get_db_connection():
    db_dir = os.path.dirname(settings.DB_PATH)
    if not os.path.exists(db_dir):
        os.makedirs(db_dir)
    conn = sqlite3.connect(settings.DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db_connection()
    c = conn.cursor()
    
    # Candidates
    c.execute('''
        CREATE TABLE IF NOT EXISTS candidates (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            location TEXT,
            profile_json TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')

    # Jobs
    c.execute('''
        CREATE TABLE IF NOT EXISTS jobs (
            job_id TEXT PRIMARY KEY,
            title TEXT,
            company TEXT,
            location TEXT,
            work_mode TEXT,
            description TEXT,
            required_skills TEXT,
            preferred_skills TEXT,
            education TEXT,
            experience_level TEXT,
            salary_range TEXT,
            source TEXT,
            source_url TEXT,
            posted_date TEXT,
            data_type TEXT
        )
    ''')

    # Courses
    c.execute('''
        CREATE TABLE IF NOT EXISTS courses (
            course_id TEXT PRIMARY KEY,
            title TEXT,
            provider TEXT,
            skills TEXT,
            level TEXT,
            duration_hours INTEGER,
            cost TEXT,
            url TEXT,
            certificate BOOLEAN,
            project_based BOOLEAN
        )
    ''')

    # Candidate Skills
    c.execute('''
        CREATE TABLE IF NOT EXISTS candidate_skills (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            candidate_id INTEGER,
            skill_name TEXT,
            confidence REAL,
            evidence TEXT,
            FOREIGN KEY (candidate_id) REFERENCES candidates(id)
        )
    ''')

    # Match Results
    c.execute('''
        CREATE TABLE IF NOT EXISTS match_results (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            candidate_id INTEGER,
            job_id TEXT,
            match_score REAL,
            breakdown_json TEXT,
            explanation TEXT,
            FOREIGN KEY (candidate_id) REFERENCES candidates(id),
            FOREIGN KEY (job_id) REFERENCES jobs(job_id)
        )
    ''')

    conn.commit()
    conn.close()

if __name__ == "__main__":
    init_db()
