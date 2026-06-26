import sqlite3
import json
import os
from typing import List, Dict, Any, Optional
from datetime import datetime

# Path to database file
DB_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "database")
DB_PATH = os.path.join(DB_DIR, "recruitai.db")

def get_db_connection() -> sqlite3.Connection:
    """Establish and return a SQLite database connection with row factory enabled."""
    os.makedirs(DB_DIR, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn

def init_db() -> None:
    """Initialize the normalized database schema if it doesn't already exist."""
    conn = get_db_connection()
    cursor = conn.cursor()

    # Create Core Candidates table
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS candidates (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        overall_score REAL,
        technical_score REAL,
        ats_score REAL,
        recommendation TEXT,
        reason_for_recommendation TEXT,
        interview_difficulty TEXT,
        summary TEXT,
        recruiter_notes TEXT DEFAULT '',
        strengths TEXT, -- Store list as JSON text
        weaknesses TEXT, -- Store list as JSON text
        timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
    );
    """)

    # Create Skills table (Normalized)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS candidate_skills (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        candidate_id INTEGER NOT NULL,
        skill_name TEXT NOT NULL,
        is_matched INTEGER NOT NULL, -- 1 for Matched, 0 for Missing
        FOREIGN KEY (candidate_id) REFERENCES candidates (id) ON DELETE CASCADE
    );
    """)

    # Create Experience table (Normalized)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS candidate_experience (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        candidate_id INTEGER NOT NULL,
        role TEXT,
        company TEXT,
        duration TEXT,
        description TEXT,
        FOREIGN KEY (candidate_id) REFERENCES candidates (id) ON DELETE CASCADE
    );
    """)

    # Create Education table (Normalized)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS candidate_education (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        candidate_id INTEGER NOT NULL,
        degree TEXT,
        institution TEXT,
        year TEXT,
        FOREIGN KEY (candidate_id) REFERENCES candidates (id) ON DELETE CASCADE
    );
    """)

    # Create Projects table (Normalized)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS candidate_projects (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        candidate_id INTEGER NOT NULL,
        title TEXT,
        description TEXT,
        FOREIGN KEY (candidate_id) REFERENCES candidates (id) ON DELETE CASCADE
    );
    """)

    # Create Interview Questions table (Normalized)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS candidate_questions (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        candidate_id INTEGER NOT NULL,
        question TEXT NOT NULL,
        FOREIGN KEY (candidate_id) REFERENCES candidates (id) ON DELETE CASCADE
    );
    """)

    # Create Suitable Roles table (Normalized)
    cursor.execute("""
    CREATE TABLE IF NOT EXISTS candidate_roles (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        candidate_id INTEGER NOT NULL,
        role_name TEXT NOT NULL,
        FOREIGN KEY (candidate_id) REFERENCES candidates (id) ON DELETE CASCADE
    );
    """)

    conn.commit()
    conn.close()

def save_candidate_analysis(data: Dict[str, Any]) -> int:
    """
    Saves candidate details and analysis metrics in a single transactional write.
    
    Args:
        data: Parsed Gemini response dictionary.
        
    Returns:
        candidate_id: ID of the newly inserted candidate.
    """
    conn = get_db_connection()
    cursor = conn.cursor()

    try:
        # Extract main metrics
        name = data.get("candidate_name", "Unknown Candidate")
        overall_score = float(data.get("overall_match_score", 0))
        technical_score = float(data.get("technical_score", 0))
        ats_score = float(data.get("ats_score", 0))
        recommendation = data.get("recommendation", "Consider")
        reason = data.get("reason_for_recommendation", "")
        difficulty = data.get("interview_difficulty", "Medium")
        summary = data.get("ai_summary", "")
        recruiter_notes = data.get("recruiter_notes", "")
        
        # Serialize lists to JSON string for main table
        strengths = json.dumps(data.get("strengths", []))
        weaknesses = json.dumps(data.get("weaknesses", []))

        # Insert Core Candidate Info
        cursor.execute("""
        INSERT INTO candidates (
            name, overall_score, technical_score, ats_score, 
            recommendation, reason_for_recommendation, 
            interview_difficulty, summary, recruiter_notes, strengths, weaknesses, timestamp
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (
            name, overall_score, technical_score, ats_score,
            recommendation, reason, difficulty, summary, recruiter_notes,
            strengths, weaknesses, datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        ))
        
        candidate_id = cursor.lastrowid
        assert candidate_id is not None

        # Insert All Skills (is_matched = 0)
        all_skills = data.get("skills", [])
        matched_skills = data.get("matched_skills", [])
        missing_skills = data.get("missing_skills", [])

        # Deduplicate and mark appropriately
        skills_set = set(all_skills)
        matched_set = set(matched_skills)
        missing_set = set(missing_skills)

        # Merge them safely
        for skill in skills_set | matched_set | missing_set:
            if not skill:
                continue
            is_matched = 1 if skill in matched_set else 0
            cursor.execute("""
            INSERT INTO candidate_skills (candidate_id, skill_name, is_matched)
            VALUES (?, ?, ?)
            """, (candidate_id, skill, is_matched))

        # Insert Education
        for edu in data.get("education", []):
            if not isinstance(edu, dict):
                continue
            cursor.execute("""
            INSERT INTO candidate_education (candidate_id, degree, institution, year)
            VALUES (?, ?, ?, ?)
            """, (candidate_id, edu.get("degree", ""), edu.get("institution", ""), edu.get("year", "")))

        # Insert Experience
        for exp in data.get("experience", []):
            if not isinstance(exp, dict):
                continue
            cursor.execute("""
            INSERT INTO candidate_experience (candidate_id, role, company, duration, description)
            VALUES (?, ?, ?, ?, ?)
            """, (candidate_id, exp.get("role", ""), exp.get("company", ""), exp.get("duration", ""), exp.get("description", "")))

        # Insert Projects
        for proj in data.get("projects", []):
            if not isinstance(proj, dict):
                continue
            cursor.execute("""
            INSERT INTO candidate_projects (candidate_id, title, description)
            VALUES (?, ?, ?)
            """, (candidate_id, proj.get("title", ""), proj.get("description", "")))

        # Insert Suggested Questions
        for q in data.get("suggested_interview_questions", []):
            if not q:
                continue
            cursor.execute("""
            INSERT INTO candidate_questions (candidate_id, question)
            VALUES (?, ?)
            """, (candidate_id, q))

        # Insert Suitable Roles
        for role in data.get("suitable_job_roles", []):
            if not role:
                continue
            cursor.execute("""
            INSERT INTO candidate_roles (candidate_id, role_name)
            VALUES (?, ?)
            """, (candidate_id, role))

        conn.commit()
        return candidate_id

    except Exception as e:
        conn.rollback()
        raise e
    finally:
        conn.close()

def get_all_candidates() -> List[Dict[str, Any]]:
    """Retrieve summarized rows of all candidates in the database."""
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("""
    SELECT id, name, overall_score, technical_score, ats_score, 
           recommendation, timestamp, recruiter_notes
    FROM candidates
    ORDER BY timestamp DESC
    """)
    rows = cursor.fetchall()
    conn.close()
    return [dict(row) for row in rows]

def get_candidate_details(candidate_id: int) -> Optional[Dict[str, Any]]:
    """
    Query candidate and assemble all relationships from child tables.
    
    Args:
        candidate_id: Primary key of the candidate.
        
    Returns:
        candidate: Fully populated dictionary or None.
    """
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Get primary core entry
    cursor.execute("SELECT * FROM candidates WHERE id = ?", (candidate_id,))
    row = cursor.fetchone()
    if not row:
        conn.close()
        return None
        
    candidate = dict(row)
    
    # Deserialize strength/weakness lists
    try:
        candidate["strengths"] = json.loads(candidate.get("strengths") or "[]")
    except Exception:
        candidate["strengths"] = []
        
    try:
        candidate["weaknesses"] = json.loads(candidate.get("weaknesses") or "[]")
    except Exception:
        candidate["weaknesses"] = []

    # Get Skills
    cursor.execute("SELECT skill_name, is_matched FROM candidate_skills WHERE candidate_id = ?", (candidate_id,))
    skills_rows = cursor.fetchall()
    candidate["skills"] = [r["skill_name"] for r in skills_rows]
    candidate["matched_skills"] = [r["skill_name"] for r in skills_rows if r["is_matched"] == 1]
    candidate["missing_skills"] = [r["skill_name"] for r in skills_rows if r["is_matched"] == 0]

    # Get Education
    cursor.execute("SELECT degree, institution, year FROM candidate_education WHERE candidate_id = ?", (candidate_id,))
    candidate["education"] = [dict(r) for r in cursor.fetchall()]

    # Get Experience
    cursor.execute("SELECT role, company, duration, description FROM candidate_experience WHERE candidate_id = ?", (candidate_id,))
    candidate["experience"] = [dict(r) for r in cursor.fetchall()]

    # Get Projects
    cursor.execute("SELECT title, description FROM candidate_projects WHERE candidate_id = ?", (candidate_id,))
    candidate["projects"] = [dict(r) for r in cursor.fetchall()]

    # Get Questions
    cursor.execute("SELECT question FROM candidate_questions WHERE candidate_id = ?", (candidate_id,))
    candidate["suggested_interview_questions"] = [r["question"] for r in cursor.fetchall()]

    # Get Suitable Roles
    cursor.execute("SELECT role_name FROM candidate_roles WHERE candidate_id = ?", (candidate_id,))
    candidate["suitable_job_roles"] = [r["role_name"] for r in cursor.fetchall()]

    conn.close()
    return candidate

def delete_candidate(candidate_id: int) -> bool:
    """Delete a candidate. Cascading foreign keys will clear sub-tables."""
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("DELETE FROM candidates WHERE id = ?", (candidate_id,))
        conn.commit()
        return cursor.rowcount > 0
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        conn.close()

def update_recruiter_notes(candidate_id: int, notes: str) -> bool:
    """Update custom recruiter comments for a candidate."""
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("UPDATE candidates SET recruiter_notes = ? WHERE id = ?", (notes, candidate_id))
        conn.commit()
        return cursor.rowcount > 0
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        conn.close()

def get_analytics_summary() -> Dict[str, Any]:
    """Calculate aggregated stats, distributions, and top/missing skill counts."""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Simple aggregates
    cursor.execute("SELECT COUNT(*) as count, AVG(overall_score) as avg_score, MAX(overall_score) as max_score, MIN(overall_score) as min_score FROM candidates")
    aggs = dict(cursor.fetchone())
    
    # If no candidates are in the database yet, return empty defaults
    if aggs["count"] == 0:
        conn.close()
        return {
            "total_candidates": 0,
            "average_score": 0.0,
            "highest_score": 0.0,
            "lowest_score": 0.0,
            "score_distribution": [],
            "recommendation_distribution": {},
            "most_common_skills": {},
            "most_missing_skills": {}
        }
        
    # Get overall scores for histogram
    cursor.execute("SELECT overall_score FROM candidates")
    scores = [r["overall_score"] for r in cursor.fetchall()]

    # Recommendation counts
    cursor.execute("SELECT recommendation, COUNT(*) as count FROM candidates GROUP BY recommendation")
    rec_dist = {r["recommendation"]: r["count"] for r in cursor.fetchall()}

    # Top skills matched (limit to top 15)
    cursor.execute("""
        SELECT skill_name, COUNT(*) as count 
        FROM candidate_skills 
        WHERE is_matched = 1 
        GROUP BY skill_name 
        ORDER BY count DESC 
        LIMIT 15
    """)
    top_skills = {r["skill_name"]: r["count"] for r in cursor.fetchall()}

    # Top skills missing (limit to top 15)
    cursor.execute("""
        SELECT skill_name, COUNT(*) as count 
        FROM candidate_skills 
        WHERE is_matched = 0 
        GROUP BY skill_name 
        ORDER BY count DESC 
        LIMIT 15
    """)
    missing_skills = {r["skill_name"]: r["count"] for r in cursor.fetchall()}

    conn.close()

    return {
        "total_candidates": aggs["count"],
        "average_score": round(aggs["avg_score"] or 0.0, 1),
        "highest_score": aggs["max_score"] or 0.0,
        "lowest_score": aggs["min_score"] or 0.0,
        "score_distribution": scores,
        "recommendation_distribution": rec_dist,
        "most_common_skills": top_skills,
        "most_missing_skills": missing_skills
    }
