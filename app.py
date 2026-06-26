import os
import streamlit as st
from streamlit_lottie import st_lottie

# Initialize session state for analysis caching
if "latest_candidate_id" not in st.session_state:
    st.session_state.latest_candidate_id = None
if "parsed_resume_text" not in st.session_state:
    st.session_state.parsed_resume_text = ""
if "resume_file_name" not in st.session_state:
    st.session_state.resume_file_name = ""

# Set page config with custom favicon (emoji is great, but let's make it match SaaS)
st.set_page_config(
    page_title="RecruitAI - AI Talent Intelligence Platform",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Import backend modules
from backend.database import init_db, save_candidate_analysis
from backend.resume_parser import ResumeParser
from backend.gemini import GeminiClient
from backend.helpers import load_css, load_lottie_url, render_skeleton_loader

# Initialize database schema
init_db()

# Load Custom Stylesheet (also injects Lucide CDM and observer script)
load_css()

# Define Sample Job Description
SAMPLE_JD = """Role: Senior Full Stack Python Developer (AI Platform)
Experience Required: 3-5+ years
Location: Remote

Technical Requirements:
- Expert-level Python developer with experience in Streamlit, Flask, or FastAPI.
- Deep familiarity with SQL databases, particularly SQLite, PostgreSQL, or MySQL.
- Experience integrating large language models (LLMs) like OpenAI, Google Gemini, or Anthropic APIs.
- Frontend proficiency in modern CSS layouts, Javascript, and responsive design.
- Hands-on experience with Pandas, NumPy, and visualization libraries like Plotly or Matplotlib.
- Strong software engineering principles: modular code design, object-oriented programming (OOP), Git version control, and clean documentation.
- Experience with PDF extraction libraries (e.g. pdfplumber, PyPDF2) is a plus.

Key Responsibilities:
- Build, optimize, and maintain web-based dashboard interfaces for data analysis.
- Connect frontend designs with SQLite database backends using secure, transactional SQL scripts.
- Implement automated workflows combining LLMs and custom parsers to clean unstructured data.
- Participate in code reviews and write comprehensive unit tests.
"""

# Fetch Lottie animations
loading_lottie = load_lottie_url("https://assets5.lottiefiles.com/packages/lf20_usm7b973.json")
success_lottie = load_lottie_url("https://assets9.lottiefiles.com/packages/lf20_lk8eqf6h.json")

# Sidebar Branding
st.sidebar.markdown("<br>", unsafe_allow_html=True)
logo_path = os.path.join("assets", "logo.png")
if os.path.exists(logo_path):
    # Centered Logo Image
    st.sidebar.image(logo_path, use_container_width=True)
else:
    st.sidebar.markdown(
        """
        <div style='text-align: center; padding-bottom: 1.5rem;'>
            <h2 style='margin: 0; color: #8b5cf6;'>🤖 RecruitAI</h2>
            <small style='opacity: 0.6;'>Talent Intelligence Platform</small>
        </div>
        """,
        unsafe_allow_html=True
    )

st.sidebar.markdown(
    """
    <div style='text-align: center; margin-top: -10px; margin-bottom: 20px;'>
        <h3 style='margin: 0; color: #f8fafc; font-size: 1.4rem; font-weight: 700;'>RecruitAI</h3>
        <span style='color: #6366f1; font-size: 0.8rem; font-weight: 600; text-transform: uppercase; letter-spacing: 0.05em;'>SaaS Platform</span>
    </div>
    """,
    unsafe_allow_html=True
)

st.sidebar.markdown("---")
st.sidebar.markdown("### Settings")
api_key_input = st.sidebar.text_input(
    "Google Gemini API Key",
    value=os.getenv("GEMINI_API_KEY", ""),
    type="password",
    help="Enter your Gemini API key to override the .env default value."
)
if api_key_input:
    os.environ["GEMINI_API_KEY"] = api_key_input

st.sidebar.info(
    "💡 Use the sidebar navigation above to browse pages once candidates have been analyzed."
)

# Main Page Header - Styled horizontally with the logo
hero_col1, hero_col2 = st.columns([1, 6])
with hero_col1:
    if os.path.exists(logo_path):
        st.image(logo_path, width=120)
    else:
        st.markdown("<h1 style='font-size: 4rem; margin: 0;'>🤖</h1>", unsafe_allow_html=True)
with hero_col2:
    st.markdown(
        """
        <div style='padding-top: 10px;'>
            <h1 style='margin: 0; font-size: 3rem; font-weight: 800; background: linear-gradient(90deg, #ffffff 0%, #a5b4fc 50%, #f472b6 100%); -webkit-background-clip: text; -webkit-text-fill-color: transparent;'>RecruitAI</h1>
            <p style='margin: 5px 0 0 0; color: #94a3b8; font-size: 1.2rem; font-weight: 400;'>Next-Generation AI Talent Intelligence Platform</p>
        </div>
        """,
        unsafe_allow_html=True
    )

st.markdown("<br>", unsafe_allow_html=True)

# Home page features overview - Using Lucide icons
st.markdown("### Platform Features")
col1, col2, col3 = st.columns(3)

with col1:
    st.markdown(
        """
        <div class='recruitai-card'>
            <div class='feature-icon-wrapper'>
                <i data-lucide='file-text'></i>
            </div>
            <h4>Resume Parsing</h4>
            <p style='font-size: 0.9rem; color: #94a3b8;'>Upload candidate resumes in PDF format. Instantly extract text content using high-fidelity parser rules.</p>
        </div>
        """,
        unsafe_allow_html=True
    )

with col2:
    st.markdown(
        """
        <div class='recruitai-card'>
            <div class='feature-icon-wrapper'>
                <i data-lucide='briefcase'></i>
            </div>
            <h4>Role Requirements Match</h4>
            <p style='font-size: 0.9rem; color: #94a3b8;'>Provide job descriptions. Map specific skills, projects, experience, and educational indicators to your target profile.</p>
        </div>
        """,
        unsafe_allow_html=True
    )

with col3:
    st.markdown(
        """
        <div class='recruitai-card'>
            <div class='feature-icon-wrapper'>
                <i data-lucide='cpu'></i>
            </div>
            <h4>Talent Intelligence</h4>
            <p style='font-size: 0.9rem; color: #94a3b8;'>Receive automated ATS scoring, technical compatibility ratings, tailored interview prompts, and recommendations.</p>
        </div>
        """,
        unsafe_allow_html=True
    )

st.markdown("---")
st.markdown("### Candidate Analysis Workspace")

# Grid layout for inputs
input_col1, input_col2 = st.columns(2)

with input_col1:
    st.markdown("#### 1. Upload Candidate Resume")
    resume_file = st.file_uploader(
        "Upload PDF Resume only",
        type=["pdf"],
        help="Upload the PDF resume for extraction.",
        label_visibility="collapsed"
    )
    
    # Process PDF immediately upon upload
    if resume_file:
        if st.session_state.resume_file_name != resume_file.name:
            with st.spinner("Extracting text contents from PDF..."):
                try:
                    pdf_bytes = resume_file.read()
                    extracted_text = ResumeParser.extract_text_from_pdf(pdf_bytes)
                    st.session_state.parsed_resume_text = extracted_text
                    st.session_state.resume_file_name = resume_file.name
                    st.success(f"Successfully parsed {resume_file.name}!")
                except Exception as e:
                    st.error(f"Extraction Error: {str(e)}")
                    st.session_state.parsed_resume_text = ""
                    st.session_state.resume_file_name = ""
        
        # Display extracted text in expandable section
        if st.session_state.parsed_resume_text:
            with st.expander("🔍 View Extracted Resume Contents", expanded=False):
                st.text_area(
                    "Extracted Text",
                    st.session_state.parsed_resume_text,
                    height=250,
                    disabled=True,
                    label_visibility="collapsed"
                )

with input_col2:
    st.markdown("#### 2. Paste Job Description (JD)")
    
    # Fill JD mechanism
    if st.button("Load Sample Job Description", help="Populate text area with a sample Senior Developer profile"):
        st.session_state.jd_text = SAMPLE_JD
        
    jd_input = st.text_area(
        "Job Description Text Area",
        value=st.session_state.get("jd_text", ""),
        height=250,
        placeholder="Paste target job requirements details here...",
        label_visibility="collapsed"
    )
    st.session_state.jd_text = jd_input

st.markdown("<br>", unsafe_allow_html=True)

# Analysis Action Row
center_col = st.columns([2, 1, 2])[1]
with center_col:
    analyze_btn = st.button(
        "🚀 Analyze Candidate Match",
        use_container_width=True,
        type="primary"
    )

if analyze_btn:
    # Error Handling & Validations
    if not st.session_state.parsed_resume_text:
        st.error("❌ Action Required: Please upload a valid PDF resume before starting analysis.")
    elif not st.session_state.jd_text.strip():
        st.error("❌ Action Required: Please paste a job description or load the sample JD to begin matching.")
    else:
        # Visual loader
        loading_placeholder = st.empty()
        with loading_placeholder.container():
            col_skeleton, col_status = st.columns([2, 1])
            with col_skeleton:
                # Render shimmering HTML skeleton
                st.markdown(render_skeleton_loader(), unsafe_allow_html=True)
            with col_status:
                st.markdown("<br>", unsafe_allow_html=True)
                st.info("🤖 **RecruitAI Engine is executing matching...**\n- Extracting candidate skills\n- Comparing experience and projects\n- Scoring tech stacks\n- Drafting customized interview questions")
                if loading_lottie:
                    st_lottie(loading_lottie, height=140, key="loading_anim")
        
        try:
            # Instantiate Gemini client and invoke
            gemini_client = GeminiClient()
            analysis_result = gemini_client.analyze_resume(
                resume_text=st.session_state.parsed_resume_text,
                job_description=st.session_state.jd_text
            )
            
            # Save matching candidate profile to database
            candidate_id = save_candidate_analysis(analysis_result)
            st.session_state.latest_candidate_id = candidate_id
            
            # Clear loader
            loading_placeholder.empty()
            
            # Show Success Layout
            st.balloons()
            
            success_placeholder = st.empty()
            with success_placeholder.container():
                col_succ, col_details = st.columns([1, 3])
                with col_succ:
                    if success_lottie:
                        st_lottie(success_lottie, height=120, key="success_anim")
                    else:
                        st.success("✅ Complete!")
                with col_details:
                    st.markdown(
                        f"""
                        <div class='recruitai-card' style='margin-top: 10px; border-color: #10b981;'>
                            <h3 style='margin: 0; color: #10b981; display: flex; align-items: center;'>
                                <i data-lucide='check-circle' class='lucide-icon' style='color:#10b981; margin-right:8px;'></i>
                                Analysis Complete!
                            </h3>
                            <p style='margin: 8px 0; color: #f8fafc;'>Candidate <b>{analysis_result.get('candidate_name', 'Unknown')}</b> has been evaluated and committed to the database.</p>
                            <p style='margin-bottom: 12px; color: #94a3b8;'>Overall Match Score: <b style='color:#06b6d4;'>{analysis_result.get('overall_match_score', 0)}%</b> | Recommended: <b style='color:#10b981;'>{analysis_result.get('recommendation', 'N/A')}</b></p>
                        </div>
                        """,
                        unsafe_allow_html=True
                    )
                    
            # Navigation guidance
            st.markdown(
                """
                <div style='text-align: center; padding: 1.5rem;'>
                    <h4>👉 Next Step</h4>
                    <p>Go to the <b>Dashboard</b> page in the sidebar navigation to view candidate charts, match breakdown, and write notes.</p>
                </div>
                """,
                unsafe_allow_html=True
            )
            
        except Exception as err:
            loading_placeholder.empty()
            st.error(f"❌ Analysis failed: {str(err)}")

# Footer
st.markdown(
    """
    <div class='footer-text'>
        RecruitAI - AI-Powered Talent Intelligence Platform. Designed with Notion + Lenovo Design Language.
    </div>
    """,
    unsafe_allow_html=True
)
