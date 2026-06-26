import streamlit as st
import os

# Set page config
st.set_page_config(
    page_title="RecruitAI - Platform Talent Analytics",
    page_icon="📈",
    layout="wide"
)

# Imports
from backend.database import get_analytics_summary
from backend.charts import (
    create_score_distribution_chart,
    create_recommendation_pie_chart,
    create_skills_frequency_chart
)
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

st.title("📈 Talent Pool Analytics")
st.markdown("Global statistics, skills trends, and distributions across the evaluated candidate database.")

# Fetch aggregate statistics from database
stats = get_analytics_summary()

if stats["total_candidates"] == 0:
    st.info(
        "👋 No talent analytics available. "
        "Please analyze candidates on the **Home** page first to generate statistics."
    )
else:
    # ------------------ KPI METRICS BAR ------------------
    col_kpi1, col_kpi2, col_kpi3, col_kpi4 = st.columns(4)
    
    with col_kpi1:
        st.markdown(
            f"""
            <div class='recruitai-card metric-box'>
                <div style='display:flex; justify-content:center; margin-bottom:10px; color:#6366f1;'>
                    <i data-lucide='users' style='width:24px; height:24px; stroke-width:2;'></i>
                </div>
                <div class='metric-value'>{stats['total_candidates']}</div>
                <div class='metric-label'>Total Candidates</div>
            </div>
            """,
            unsafe_allow_html=True
        )
        
    with col_kpi2:
        st.markdown(
            f"""
            <div class='recruitai-card metric-box'>
                <div style='display:flex; justify-content:center; margin-bottom:10px; color:#06b6d4;'>
                    <i data-lucide='trending-up' style='width:24px; height:24px; stroke-width:2;'></i>
                </div>
                <div class='metric-value'>{stats['average_score']}%</div>
                <div class='metric-label'>Avg Match Rating</div>
            </div>
            """,
            unsafe_allow_html=True
        )
        
    with col_kpi3:
        st.markdown(
            f"""
            <div class='recruitai-card metric-box'>
                <div style='display:flex; justify-content:center; margin-bottom:10px; color:#10b981;'>
                    <i data-lucide='award' style='width:24px; height:24px; stroke-width:2;'></i>
                </div>
                <div class='metric-value'>{int(stats['highest_score'])}%</div>
                <div class='metric-label'>Highest Score</div>
            </div>
            """,
            unsafe_allow_html=True
        )
        
    with col_kpi4:
        st.markdown(
            f"""
            <div class='recruitai-card metric-box'>
                <div style='display:flex; justify-content:center; margin-bottom:10px; color:#f43f5e;'>
                    <i data-lucide='alert-circle' style='width:24px; height:24px; stroke-width:2;'></i>
                </div>
                <div class='metric-value'>{int(stats['lowest_score'])}%</div>
                <div class='metric-label'>Lowest Score</div>
            </div>
            """,
            unsafe_allow_html=True
        )

    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown("---")
    
    # ------------------ DISTRIBUTIONS GRID ------------------
    col_dist1, col_dist2 = st.columns(2)
    
    with col_dist1:
        # Score distribution histogram
        score_hist_fig = create_score_distribution_chart(stats["score_distribution"])
        st.plotly_chart(score_hist_fig, use_container_width=True)
        
    with col_dist2:
        # Recommendation pie chart
        rec_pie_fig = create_recommendation_pie_chart(stats["recommendation_distribution"])
        st.plotly_chart(rec_pie_fig, use_container_width=True)

    st.markdown("---")
    
    # ------------------ SKILLS TRENDS GRID ------------------
    st.markdown(
        """
        <h3 style='display: flex; align-items: center;'>
            <i data-lucide='bar-chart-2' class='lucide-icon' style='width:24px; height:24px; margin-right:8px; color:#6366f1;'></i>
            Demand & Gap Trends
        </h3>
        """,
        unsafe_allow_html=True
    )
    st.write("Aggregated comparison of skills matches versus most common missing requirements across your analyzed resume pool.")
    
    col_skills1, col_skills2 = st.columns(2)
    
    with col_skills1:
        # Top Matched Skills
        matched_freq_fig = create_skills_frequency_chart(
            stats["most_common_skills"],
            title="Top Matched Technical Skills",
            is_matched=True
        )
        st.plotly_chart(matched_freq_fig, use_container_width=True)
        
    with col_skills2:
        # Top Missing Skills
        missing_freq_fig = create_skills_frequency_chart(
            stats["most_missing_skills"],
            title="Top Talent Skill Gaps (Missing Requirements)",
            is_matched=False
        )
        st.plotly_chart(missing_freq_fig, use_container_width=True)

# Footer
st.markdown(
    """
    <div class='footer-text'>
        RecruitAI - AI-Powered Talent Intelligence Platform. Designed with Notion + Lenovo Design Language.
    </div>
    """,
    unsafe_allow_html=True
)
