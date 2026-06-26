# RecruitAI - AI Powered Talent Intelligence Platform

RecruitAI is a production-grade talent acquisition and Applicant Tracking System (ATS) matching platform designed with a premium, modern user interface inspired by **Notion**, **Microsoft Copilot**, and **Lenovo** design systems. It leverages **Google Gemini API** to analyze candidate resumes against target job descriptions and aggregates talent statistics through **Streamlit** and **Plotly**.

---

## Key Features

1. **AI-Powered ATS Matching**: Deep semantic matching comparing candidate experience, skills, projects, and education against custom job requirements.
2. **Text Extraction Pipeline**: Extracts text from PDF resumes with high reliability using `pdfplumber`.
3. **Talent Intelligence Dashboard**: Visualizes overall compatibility, technical match, and keywords alignment using custom Gauge, radar, and horizontal bar charts.
4. **Skills Gap Analysis**: Provides clear lists of matching and missing competencies.
5. **Interactive Candidate Database**: Searchable, filterable candidate database grid with score sliders and recommendation filters, saved locally in SQLite.
6. **Executive PDF Reports**: Generates formal, downloadable candidate assessment sheets using `fpdf2`.
7. **Platform Analytics**: Explores candidate distribution histograms, recommendation donut charts, and aggregated skill gap statistics.
8. **Interactive Notes**: Save recruiter comments directly to SQLite records.

---

## Project Directory Structure

```text
RecruitAI/
│
├── app.py                      # Main landing page, PDF reader, and analysis flow
├── requirements.txt            # Dependency configuration list
├── README.md                   # Platform documentation
├── .env.example                # Template for Gemini API key configuration
│
├── assets/
│   └── style.css               # Modern CSS stylesheet (Notion + Lenovo aesthetic)
│
├── backend/
│   ├── database.py             # SQLite table initialization and transaction CRUD logic
│   ├── resume_parser.py        # High-fidelity pdfplumber parser wrapper
│   ├── gemini.py               # Google Gemini client and JSON schema prompting
│   ├── charts.py               # Reusable Plotly chart helper functions
│   └── helpers.py              # CSS injector, Lottie helpers, and FPDF2 report generator
│
├── database/
│   └── recruitai.db            # SQLite database file (created automatically)
│
└── uploads/                    # Temporary storage directory for parsed files
```

---

## Installation & Setup

Follow these steps to run RecruitAI on your local machine:

### 1. Clone or Copy the Workspace
Ensure all files are placed in a folder (e.g. `RecruitAI`).

### 2. Create and Activate a Virtual Environment (Recommended)
```bash
# MacOS / Linux
python3 -m venv venv
source venv/bin/activate

# Windows
python -m venv venv
venv\Scripts\activate
```

### 3. Install Required Dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure Your Gemini API Key
1. Get a free API Key from [Google AI Studio](https://aistudio.google.com/).
2. Copy the template configuration file:
   ```bash
   cp .env.example .env
   ```
3. Open the newly created `.env` file and replace the placeholder with your actual Gemini API Key:
   ```env
   GEMINI_API_KEY=AIzaSy...yourKey...
   ```

---

## How to Run

Launch the Streamlit web server:
```bash
streamlit run app.py
```
A local browser window should automatically open at `http://localhost:8501`. If it doesn't, navigate to the URL printed in the terminal.

---

## Technical Details

- **Database Normalization**: Evaluated candidate attributes are fully normalized across multiple tables (`candidates`, `candidate_skills`, `candidate_experience`, `candidate_education`, `candidate_projects`, `candidate_questions`, `candidate_roles`) in `database/recruitai.db` using foreign key cascades.
- **Gemini Structured Output**: Utilizes the native JSON schema enforcement configuration (`response_mime_type="application/json"`) on the `gemini-1.5-flash` model to guarantee deterministic and valid JSON structures.
- **Premium CSS Adaptation**: Custom selectors override standard Streamlit block paddings, card structures, badges, and tag styles, adapting to both dark and light modes.

---

## Future Improvements
- **Multi-File Batch Uploads**: Parse entire directories of resumes in a single background process.
- **Custom Rating Weighting**: Allow recruiters to adjust the weighting of Skills vs. Experience in the overall matching algorithm.
- **OAuth Integration**: Connect to corporate Microsoft 365 or Google Workspace accounts.
