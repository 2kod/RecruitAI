import streamlit as st
import pandas as pd
import io
import os

# Set page config
st.set_page_config(
    page_title="RecruitAI - Candidate Database",
    page_icon="🗃️",
    layout="wide"
)

# Imports
from backend.database import get_all_candidates, get_candidate_details, delete_candidate
from backend.helpers import load_css, generate_pdf_report

# Load custom styles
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

st.title("🗃️ Candidate Database")
st.markdown("Search, filter, and export the platform candidate evaluations and ratings.")

# Retrieve candidates from SQLite
candidates_raw = get_all_candidates()

if not candidates_raw:
    st.info(
        "👋 No candidates are currently stored in the database. "
        "Go back to the **Home** page to analyze a resume."
    )
else:
    # ------------------ FILTER CONTROLS SIDEBAR ------------------
    st.sidebar.markdown(
        """
        <h3 style='display: flex; align-items: center; font-size: 1.2rem; margin-bottom: 15px;'>
            <i data-lucide='sliders' class='lucide-icon' style='width:18px; height:18px; color:#6366f1; margin-right:8px;'></i>
            Filter Candidates
        </h3>
        """,
        unsafe_allow_html=True
    )
    
    # Text Search Filter
    search_query = st.sidebar.text_input(
        "Search Name / Skills",
        placeholder="Type name, python, docker...",
        help="Searches for keywords in candidate name or associated skills."
    ).strip().lower()

    # Match Score Range Filter
    score_range = st.sidebar.slider(
        "Overall Match Score Range",
        min_value=0,
        max_value=100,
        value=(0, 100),
        step=5
    )

    # Recommendation Level Filter
    available_recs = ["Strong Hire", "Hire", "Consider", "No Hire"]
    selected_recs = st.sidebar.multiselect(
        "Recommendation Level",
        options=available_recs,
        default=available_recs
    )

    # ------------------ DATA PROCESSING ------------------
    # Gather detailed records to check skills for text search (if search query is active)
    candidates_processed = []
    for c in candidates_raw:
        details = get_candidate_details(c["id"])
        if not details:
            continue
            
        skills_lower = [s.lower() for s in details.get("skills", [])]
        name_lower = c["name"].lower()
        rec = c["recommendation"]
        score = c["overall_score"]
        
        # Apply Search Filter (matches name or list of skills)
        if search_query:
            match_name = search_query in name_lower
            match_skills = any(search_query in s for s in skills_lower)
            if not (match_name or match_skills):
                continue
                
        # Apply Score Range Filter
        if not (score_range[0] <= score <= score_range[1]):
            continue
            
        # Apply Recommendation Filter
        if rec not in selected_recs:
            continue
            
        # If passed all checks, append details
        candidates_processed.append({
            "ID": c["id"],
            "Name": c["name"],
            "Match Score": int(c["overall_score"]),
            "Technical Score": int(c["technical_score"]),
            "ATS Score": int(c["ats_score"]),
            "Recommendation": c["recommendation"],
            "Timestamp": c["timestamp"],
            "Skills": ", ".join(details.get("skills", [])),
            "Missing Skills": ", ".join(details.get("missing_skills", [])),
            "Notes": c["recruiter_notes"] or ""
        })

    # ------------------ SPOTLIGHT / TOP CANDIDATE CARD ------------------
    if candidates_processed:
        # Find candidate with highest score
        top_candidate = max(candidates_processed, key=lambda x: x["Match Score"])
        
        # Display spotlight card using Lucide
        st.markdown("### 🏆 Top Candidate Spotlight")
        st.markdown(
            f"""
            <div class='recruitai-card top-candidate-card'>
                <div style='display: flex; justify-content: space-between; align-items: flex-start; flex-wrap: wrap;'>
                    <div>
                        <span style='font-size: 0.8rem; font-weight: bold; color: #f59e0b; text-transform: uppercase; letter-spacing: 0.05em; display: flex; align-items: center;'>
                            <i data-lucide='crown' class='lucide-icon' style='width:16px; height:16px; color:#f59e0b; margin-right:4px;'></i>
                            PLATFORM LEAD MATCH
                        </span>
                        <h3 style='margin: 8px 0 0 0;'>{top_candidate['Name']}</h3>
                        <p style='margin: 8px 0; font-size: 0.9rem; color:#cbd5e1;'><b>Primary Skills:</b> {top_candidate['Skills'][:120]}...</p>
                        <p style='margin: 0; font-size: 0.9rem; color:#94a3b8;'><b>Recruiter Notes:</b> {top_candidate['Notes'] or 'No comments added yet.'}</p>
                    </div>
                    <div style='text-align: right;'>
                        <div style='font-size: 2.8rem; font-weight: 700; color: #06b6d4; line-height: 1;'>{top_candidate['Match Score']}%</div>
                        <div style='font-size: 0.8rem; color:#94a3b8; text-transform: uppercase;'>Match Rating</div>
                        <span class='badge badge-strong-hire' style='margin-top: 10px;'>{top_candidate['Recommendation']}</span>
                    </div>
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )

        st.markdown("---")
        
        # ------------------ INTERACTIVE GRID ------------------
        st.markdown("### Talent Database Grid")
        
        # Make Pandas dataframe for pretty display
        df = pd.DataFrame(candidates_processed)
        display_columns = ["ID", "Name", "Match Score", "Technical Score", "ATS Score", "Recommendation", "Timestamp"]
        
        st.dataframe(
            df[display_columns],
            use_container_width=True,
            column_config={
                "Match Score": st.column_config.ProgressColumn(
                    "Match Score",
                    help="Overall match percentage compared to job description",
                    format="%d%%",
                    min_value=0,
                    max_value=100
                ),
                "Technical Score": st.column_config.ProgressColumn(
                    "Technical Score",
                    help="Technical skills match level",
                    format="%d%%",
                    min_value=0,
                    max_value=100
                ),
                "ATS Score": st.column_config.ProgressColumn(
                    "ATS Score",
                    help="Formatting and structure keywords score",
                    format="%d%%",
                    min_value=0,
                    max_value=100
                ),
                "ID": st.column_config.NumberColumn(
                    "ID",
                    format="%d"
                )
            },
            hide_index=True
        )

        # ------------------ DATA ACTIONS BAR ------------------
        st.markdown("<br>", unsafe_allow_html=True)
        col_act1, col_act2 = st.columns(2)
        
        with col_act1:
            st.markdown(
                """
                <h4 style='display: flex; align-items: center;'>
                    <i data-lucide='download' class='lucide-icon' style='margin-right:8px;'></i>
                    Database Export & Report Download
                </h4>
                """,
                unsafe_allow_html=True
            )
            
            sub_col1, sub_col2 = st.columns(2)
            with sub_col1:
                # Export whole CSV
                csv_buffer = io.StringIO()
                df.to_csv(csv_buffer, index=False)
                csv_data = csv_buffer.getvalue()
                
                st.download_button(
                    label="📤 Export Filtered List to CSV",
                    data=csv_data,
                    file_name=f"recruitai_candidates_export_{pd.Timestamp.now().strftime('%Y%m%d_%H%M%S')}.csv",
                    mime="text/csv",
                    use_container_width=True
                )
            
            with sub_col2:
                # PDF report download for a selected candidate
                candidate_pdf_options = {c['Name']: c['ID'] for c in candidates_processed}
                selected_pdf_candidate_name = st.selectbox(
                    "Select Candidate for PDF Report",
                    options=list(candidate_pdf_options.keys()),
                    label_visibility="collapsed"
                )
                
                if selected_pdf_candidate_name:
                    selected_cid = candidate_pdf_options[selected_pdf_candidate_name]
                    selected_cand_details = get_candidate_details(selected_cid)
                    
                    if selected_cand_details:
                        try:
                            pdf_bytes = generate_pdf_report(selected_cand_details)
                            st.download_button(
                                label=f"📄 Download PDF Report ({selected_pdf_candidate_name})",
                                data=pdf_bytes,
                                file_name=f"recruitai_report_{selected_pdf_candidate_name.replace(' ', '_')}.pdf",
                                mime="application/pdf",
                                use_container_width=True
                            )
                        except Exception as e:
                            st.error(f"Error compiling PDF Report: {str(e)}")
                            
        with col_act2:
            st.markdown(
                """
                <h4 style='display: flex; align-items: center;'>
                    <i data-lucide='shield-alert' class='lucide-icon' style='color:#f43f5e; margin-right:8px;'></i>
                    Admin Maintenance
                </h4>
                """,
                unsafe_allow_html=True
            )
            
            # Select candidate to delete
            candidate_del_options = {f"{c['Name']} (ID: {c['ID']})": c['ID'] for c in candidates_processed}
            selected_del_label = st.selectbox(
                "Select Candidate to Delete",
                options=list(candidate_del_options.keys()),
                label_visibility="collapsed"
            )
            
            if st.button("🗑️ Delete Candidate Record", type="secondary", use_container_width=True):
                if selected_del_label:
                    del_cid = candidate_del_options[selected_del_label]
                    try:
                        success = delete_candidate(del_cid)
                        if success:
                            st.success(f"Candidate {selected_del_label} has been deleted.")
                            st.rerun()
                        else:
                            st.error("Candidate not found or already deleted.")
                    except Exception as err:
                        st.error(f"Database deletion error: {str(err)}")

    else:
        st.warning("⚠️ No candidates match the current filter query parameters. Try widening your slider ranges or searching details.")

# Footer
st.markdown(
    """
    <div class='footer-text'>
        RecruitAI - AI-Powered Talent Intelligence Platform. Designed with Notion + Lenovo Design Language.
    </div>
    """,
    unsafe_allow_html=True
)
