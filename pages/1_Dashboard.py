import streamlit as st
import os

# Set page config
st.set_page_config(
    page_title="RecruitAI - Candidate Analysis Dashboard",
    page_icon="📊",
    layout="wide"
)

# Imports
from backend.database import get_all_candidates, get_candidate_details, update_recruiter_notes
from backend.charts import create_gauge_chart, create_skills_bar_chart, create_radar_chart
from backend.helpers import load_css

# Load styling
load_css()

# Sidebar Branding
st.sidebar.markdown("<br>", unsafe_allow_html=True)
logo_path = os.path.join("assets", "logo.png")
if os.path.exists(logo_path):
    st.sidebar.image(logo_path, use_container_width=True)
st.sidebar.markdown(
    """
    <div style='text-align: center; margin-top: -10px; margin-bottom: 20px;'>
        <h3 style='margin: 0; color: #f8fafc; font-size: 1.4rem; font-weight: 700;'>RecruitAI</h3>
        <span style='color: #6366f1; font-size: 0.8rem; font-weight: 600; text-transform: uppercase; letter-spacing: 0.05em;'>SaaS Platform</span>
    </div>
    """,
    unsafe_allow_html=True
)

st.title("📊 Candidate Match Dashboard")
st.markdown("Detailed breakdown of candidate compatibility, technical scoring, and skill gaps.")

# Get all candidates in the system
candidates = get_all_candidates()

if not candidates:
    st.info(
        "👋 No candidates analyzed yet. "
        "Please navigate back to the **Home** page using the sidebar to upload a resume and job description to begin."
    )
else:
    # Build candidate selection list
    candidate_options = {f"{c['name']} (Score: {int(c['overall_score'])}%)": c['id'] for c in candidates}
    candidate_names = list(candidate_options.keys())
    
    # Determine default candidate selection
    default_idx = 0
    if st.session_state.get("latest_candidate_id"):
        for idx, cid in enumerate(candidate_options.values()):
            if cid == st.session_state.latest_candidate_id:
                default_idx = idx
                break
                
    selected_name = st.sidebar.selectbox(
        "Select Candidate Profile",
        options=candidate_names,
        index=default_idx
    )
    
    candidate_id = candidate_options[selected_name]
    candidate = get_candidate_details(candidate_id)
    
    if candidate:
        # Save selected candidate as latest for state consistency
        st.session_state.latest_candidate_id = candidate_id
        
        # ------------------ TOP SUMMARY SECTION ------------------
        # Recommendation Styling Badge
        rec_val = candidate.get("recommendation", "Consider")
        badge_class = "badge-consider"
        if rec_val == "Strong Hire":
            badge_class = "badge-strong-hire"
        elif rec_val == "Hire":
            badge_class = "badge-hire"
        elif rec_val == "No Hire":
            badge_class = "badge-no-hire"
            
        st.markdown(
            f"""
            <div class='recruitai-card'>
                <div style='display: flex; justify-content: space-between; align-items: center; flex-wrap: wrap;'>
                    <div>
                        <h2 style='margin: 0; display: flex; align-items: center;'>
                            <i data-lucide='user' class='lucide-icon' style='width:28px; height:28px; color:#6366f1; margin-right:10px;'></i>
                            {candidate.get('name', 'N/A')}
                        </h2>
                        <p style='margin: 5px 0 0 0; opacity: 0.7;'>Analyzed on: {candidate.get('timestamp', 'N/A')}</p>
                    </div>
                    <div>
                        <span class='badge {badge_class}' style='font-size: 0.9rem; padding: 0.5rem 1.2rem;'>{rec_val}</span>
                    </div>
                </div>
                <hr style='opacity: 0.1; margin: 1.25rem 0;'>
                <h4 style='display: flex; align-items: center;'>
                    <i data-lucide='sparkles' class='lucide-icon' style='color:#d946ef; margin-right:8px;'></i>
                    AI Executive Summary
                </h4>
                <p style='font-style: italic; line-height: 1.6; color: #cbd5e1;'>"{candidate.get('summary', 'No summary generated.')}"</p>
            </div>
            """,
            unsafe_allow_html=True
        )
        
        # ------------------ METRICS & CHARTS GRID ------------------
        col_charts_left, col_charts_right = st.columns(2)
        
        with col_charts_left:
            st.markdown("### Match Analytics")
            
            # Row of Metric Numbers
            col_m1, col_m2, col_m3 = st.columns(3)
            with col_m1:
                st.markdown(
                    f"""
                    <div class='recruitai-card metric-box'>
                        <div class='metric-value'>{int(candidate.get('overall_score', 0))}%</div>
                        <div class='metric-label'>Overall Match</div>
                    </div>
                    """,
                    unsafe_allow_html=True
                )
            with col_m2:
                st.markdown(
                    f"""
                    <div class='recruitai-card metric-box'>
                        <div class='metric-value'>{int(candidate.get('technical_score', 0))}%</div>
                        <div class='metric-label'>Technical Fit</div>
                    </div>
                    """,
                    unsafe_allow_html=True
                )
            with col_m3:
                st.markdown(
                    f"""
                    <div class='recruitai-card metric-box'>
                        <div class='metric-value'>{int(candidate.get('ats_score', 0))}%</div>
                        <div class='metric-label'>ATS Score</div>
                    </div>
                    """,
                    unsafe_allow_html=True
                )
                
            st.markdown("<br>", unsafe_allow_html=True)
            
            # Gauge & Skill Charts side-by-side
            sub_col_1, sub_col_2 = st.columns(2)
            with sub_col_1:
                gauge_fig = create_gauge_chart(candidate.get('overall_score', 0))
                st.plotly_chart(gauge_fig, use_container_width=True)
            with sub_col_2:
                matched_count = len(candidate.get("matched_skills", []))
                missing_count = len(candidate.get("missing_skills", []))
                skills_bar_fig = create_skills_bar_chart(matched_count, missing_count)
                st.plotly_chart(skills_bar_fig, use_container_width=True)
                
        with col_charts_right:
            st.markdown("### Fit Dimensions")
            
            # Radar metrics setup
            radar_metrics = {
                "Skill Match": min(100, int((matched_count / max(1, matched_count + missing_count)) * 100)),
                "Tech Fit": int(candidate.get("technical_score", 0)),
                "ATS Score": int(candidate.get("ats_score", 0)),
                "Experience Fit": min(100, int(candidate.get("overall_score", 0) * 1.05)),
                "Project Alignment": min(100, int(candidate.get("technical_score", 0) * 0.95))
            }
            radar_fig = create_radar_chart(radar_metrics)
            st.plotly_chart(radar_fig, use_container_width=True)
            
            # Rationale card with Lucide icons
            st.markdown(
                f"""
                <div class='recruitai-card' style='margin-top: -10px;'>
                    <h5 style='display: flex; align-items: center;'>
                        <i data-lucide='thumbs-up' class='lucide-icon' style='color:#6366f1; width:18px; height:18px; margin-right:6px;'></i>
                        Recommendation Rationale
                    </h5>
                    <p style='font-size: 0.9rem; line-height: 1.5; color: #94a3b8;'>{candidate.get('reason_for_recommendation', 'N/A')}</p>
                    <p style='font-size: 0.85rem; margin-top: 10px; font-weight: 500;'>Interview Difficulty: <span style='color: #06b6d4;'>{candidate.get('interview_difficulty', 'Medium')}</span></p>
                </div>
                """,
                unsafe_allow_html=True
            )

        st.markdown("---")
        
        # ------------------ SKILLS INTEL SECTION ------------------
        st.markdown("### Skills Intelligence Map")
        col_skills_1, col_skills_2 = st.columns(2)
        
        with col_skills_1:
            st.markdown(
                """
                <h4 style='display: flex; align-items: center;'>
                    <i data-lucide='check-square' class='lucide-icon' style='color:#10b981; margin-right:8px;'></i>
                    Matched Skills
                </h4>
                """,
                unsafe_allow_html=True
            )
            matched_html = ""
            for skill in candidate.get("matched_skills", []):
                matched_html += f"<span class='skill-tag skill-tag-matched'>{skill}</span>"
            if not matched_html:
                matched_html = "<p style='font-style: italic; opacity: 0.6;'>No matching skills identified.</p>"
            st.markdown(f"<div>{matched_html}</div>", unsafe_allow_html=True)
            
        with col_skills_2:
            st.markdown(
                """
                <h4 style='display: flex; align-items: center;'>
                    <i data-lucide='alert-triangle' class='lucide-icon' style='color:#f43f5e; margin-right:8px;'></i>
                    Missing/Recommended Skills
                </h4>
                """,
                unsafe_allow_html=True
            )
            missing_html = ""
            for skill in candidate.get("missing_skills", []):
                missing_html += f"<span class='skill-tag skill-tag-missing'>{skill}</span>"
            if not missing_html:
                missing_html = "<p style='font-style: italic; opacity: 0.6;'>No missing skills identified.</p>"
            st.markdown(f"<div>{missing_html}</div>", unsafe_allow_html=True)

        st.markdown("---")
        
        # ------------------ TIMELINES SECTION ------------------
        col_cv_1, col_cv_2 = st.columns(2)
        
        with col_cv_1:
            st.markdown(
                """
                <h4 style='display: flex; align-items: center; margin-bottom: 20px;'>
                    <i data-lucide='history' class='lucide-icon' style='margin-right:8px;'></i>
                    Experience History
                </h4>
                """,
                unsafe_allow_html=True
            )
            experience_list = candidate.get("experience", [])
            if not experience_list:
                st.write("No experience history found.")
            else:
                for exp in experience_list:
                    role_title = exp.get("role", "Software Engineer")
                    company = exp.get("company", "Company")
                    duration = exp.get("duration", "")
                    description = exp.get("description", "")
                    
                    st.markdown(
                        f"""
                        <div class='timeline-item'>
                            <div class='timeline-title'>{role_title}</div>
                            <div class='timeline-meta'>{company} | {duration}</div>
                            <p style='font-size: 0.9rem; color: #cbd5e1; margin-top: 5px;'>{description}</p>
                        </div>
                        """,
                        unsafe_allow_html=True
                    )
                    
        with col_cv_2:
            st.markdown(
                """
                <h4 style='display: flex; align-items: center; margin-bottom: 20px;'>
                    <i data-lucide='award' class='lucide-icon' style='margin-right:8px;'></i>
                    Projects & Education
                </h4>
                """,
                unsafe_allow_html=True
            )
            
            # Projects Timeline
            project_list = candidate.get("projects", [])
            if project_list:
                st.markdown(
                    """
                    <h5 style='margin-bottom: 10px; display: flex; align-items: center; color: #a5b4fc;'>
                        <i data-lucide='folder-git-2' class='lucide-icon' style='width:16px; height:16px; color:#a5b4fc; margin-right:6px;'></i>
                        Projects
                    </h5>
                    """, 
                    unsafe_allow_html=True
                )
                for proj in project_list:
                    st.markdown(
                        f"""
                        <div class='recruitai-card' style='padding: 1.2rem; margin-bottom: 0.8rem;'>
                            <div style='font-weight: 600; font-size: 0.95rem; color: #8b5cf6;'>{proj.get('title', 'Project')}</div>
                            <p style='font-size: 0.85rem; color: #cbd5e1; margin: 5px 0 0 0;'>{proj.get('description', '')}</p>
                        </div>
                        """,
                        unsafe_allow_html=True
                    )
            
            # Education Timeline
            education_list = candidate.get("education", [])
            if education_list:
                st.markdown(
                    """
                    <h5 style='margin-top: 20px; margin-bottom: 10px; display: flex; align-items: center; color: #a5b4fc;'>
                        <i data-lucide='graduation-cap' class='lucide-icon' style='width:16px; height:16px; color:#a5b4fc; margin-right:6px;'></i>
                        Education
                    </h5>
                    """, 
                    unsafe_allow_html=True
                )
                for edu in education_list:
                    degree = edu.get("degree", "Degree")
                    inst = edu.get("institution", "Institution")
                    year = edu.get("year", "")
                    st.markdown(
                        f"""
                        <div class='timeline-item' style='padding-bottom: 0.8rem;'>
                            <div class='timeline-title' style='font-size: 0.95rem;'>{degree}</div>
                            <div class='timeline-meta' style='font-size: 0.8rem; color: #06b6d4;'>{inst} ({year})</div>
                        </div>
                        """,
                        unsafe_allow_html=True
                    )

        st.markdown("---")

        # ------------------ INTERVIEW PREPARATION & ALTERNATES ------------------
        col_prep_1, col_prep_2 = st.columns(2)
        
        with col_prep_1:
            st.markdown(
                """
                <h4 style='display: flex; align-items: center; margin-bottom: 15px;'>
                    <i data-lucide='help-circle' class='lucide-icon' style='margin-right:8px;'></i>
                    Target Interview Questions
                </h4>
                """,
                unsafe_allow_html=True
            )
            questions = candidate.get("suggested_interview_questions", [])
            if not questions:
                st.write("No specific interview questions suggested.")
            else:
                for idx, q in enumerate(questions):
                    st.markdown(
                        f"""
                        <div class='recruitai-card' style='padding: 0.9rem 1.3rem; margin-bottom: 0.6rem; border-left: 4px solid #8b5cf6;'>
                            <span style='font-weight: 500; font-size: 0.9rem; color: #f8fafc;'>{idx+1}. {q}</span>
                        </div>
                        """,
                        unsafe_allow_html=True
                    )
                    
        with col_prep_2:
            st.markdown(
                """
                <h4 style='display: flex; align-items: center; margin-bottom: 15px;'>
                    <i data-lucide='compass' class='lucide-icon' style='margin-right:8px;'></i>
                    Suitable Job Alternates
                </h4>
                """,
                unsafe_allow_html=True
            )
            roles = candidate.get("suitable_job_roles", [])
            if not roles:
                st.write("No alternate suitable job roles suggested.")
            else:
                for role in roles:
                    st.markdown(
                        f"""
                        <div class='skill-tag' style='font-size: 0.9rem; padding: 0.4rem 0.8rem; margin: 0.3rem; border-color: rgba(99, 102, 241, 0.4); background: rgba(99, 102, 241, 0.05); color:#f8fafc;'>
                            💼 &nbsp; {role}
                        </div>
                        """,
                        unsafe_allow_html=True
                    )

        st.markdown("---")

        # ------------------ RECRUITER NOTES SECTION ------------------
        st.markdown(
            """
            <h3 style='display: flex; align-items: center; margin-bottom: 10px;'>
                <i data-lucide='edit-3' class='lucide-icon' style='width:24px; height:24px; color:#6366f1; margin-right:8px;'></i>
                Recruiter Notes Workspace
            </h3>
            """,
            unsafe_allow_html=True
        )
        st.write("Collaborate on reviews and save notes directly inside this candidate's history file.")
        
        notes_textarea = st.text_area(
            "Recruiter Comments & Assessment Notes",
            value=candidate.get("recruiter_notes", ""),
            height=120,
            placeholder="Write custom comments, reference checks notes, salary requirements, or hiring pipeline notes here...",
            label_visibility="collapsed"
        )
        
        if st.button("💾 Save Notes", type="primary"):
            try:
                success = update_recruiter_notes(candidate_id, notes_textarea)
                if success:
                    st.success("Successfully updated notes in the SQLite database!")
                else:
                    st.error("Failed to update notes. Candidate record not found.")
            except Exception as e:
                st.error(f"Database error saving notes: {str(e)}")

# Footer
st.markdown(
    """
    <div class='footer-text'>
        RecruitAI - AI-Powered Talent Intelligence Platform. Designed with Notion + Lenovo Design Language.
    </div>
    """,
    unsafe_allow_html=True
)
