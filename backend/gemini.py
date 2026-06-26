import os
import json
import logging
import google.generativeai as genai
from typing import Dict, Any, Optional
from dotenv import load_dotenv

# Load env variables
load_dotenv()

logger = logging.getLogger(__name__)

class GeminiClient:
    """Wrapper class for Google Gemini API calls and parsing."""

    def __init__(self) -> None:
        # Retrieve the API key from environment
        self.api_key = os.getenv("GEMINI_API_KEY")
        if self.api_key:
            genai.configure(api_key=self.api_key)
        else:
            logger.warning("GEMINI_API_KEY is not set in environment variables.")

    def is_configured(self) -> bool:
        """Check if Gemini API is configured with an API key."""
        return bool(self.api_key or os.getenv("GEMINI_API_KEY"))

    def get_model_name(self) -> str:
        """Returns the default Gemini model used for processing."""
        return "gemini-1.5-flash"

    def analyze_resume(self, resume_text: str, job_description: str) -> Dict[str, Any]:
        """
        Sends the parsed resume and job description to Gemini for comparison.
        
        Args:
            resume_text: Text extracted from the resume.
            job_description: Job description text.
            
        Returns:
            parsed_analysis: Dictionary containing structured feedback.
        """
        if not self.is_configured():
            # Attempt to reload in case it was set dynamically
            self.api_key = os.getenv("GEMINI_API_KEY")
            if not self.api_key:
                raise ValueError("Gemini API Key is not configured. Please set GEMINI_API_KEY in your .env file.")
            genai.configure(api_key=self.api_key)

        # Build System instructions and user prompt
        system_instruction = (
            "You are an elite corporate Recruiter and Applicant Tracking System (ATS) Expert. "
            "Your task is to conduct a highly detailed, professional, and objective analysis comparing the candidate's Resume against the Job Description. "
            "You must return the analysis ONLY as a valid JSON object matching the requested schema. "
            "Be precise, strict with your score evaluations, and provide actionable interview questions."
        )

        user_content = f"""
Analyze the candidate's Resume against the Job Description below.

--- JOB DESCRIPTION ---
{job_description}

--- RESUME TEXT ---
{resume_text}

--- ANALYSIS DIRECTIONS ---
Compare the candidate's skills, experience level, project complexity, and education to the role's requirements.
Ensure you evaluate:
1. Overall Match Score (0 to 100): Weighted match of candidate's credentials to JD.
2. Technical Score (0 to 100): Alignment of technical tools/languages/frameworks.
3. ATS Score (0 to 100): Searchability, formatting compliance, keyword density, and structural layout matching.
4. Recommendation: Must be one of ["Strong Hire", "Hire", "Consider", "No Hire"].
5. Interview Difficulty: Must be one of ["Easy", "Medium", "Hard"].
6. Strengths and Weaknesses: Identify exactly 3 strengths and 3 weaknesses.
7. Suggested Interview Questions: Write 3 targeted technical or behavioral questions based on their missing skills or experience gaps.
8. Suitable Job Roles: Provide 2-3 other roles they would fit (e.g. "Senior React Developer", "Data Engineer").
9. AI Summary: Write a cohesive executive summary paragraph (3-4 sentences) outlining the candidate's profile and matching context.

You MUST return a JSON object with the exact keys below. Follow this schema precisely:
{{
  "candidate_name": "Full name of the candidate found in the resume. Default to 'Unknown Candidate' if missing.",
  "skills": ["List of all skills found in the resume (e.g., Python, SQL, Agile, etc.)"],
  "matched_skills": ["List of skills present in both the resume and the job description"],
  "missing_skills": ["List of important skills listed in the job description that are missing from the resume"],
  "education": [
    {{
      "degree": "Degree and major (e.g. B.S. in Computer Science)",
      "institution": "University/College name",
      "year": "Graduation year or date range (e.g. 2020-2024)"
    }}
  ],
  "experience": [
    {{
      "role": "Job Title (e.g. Software Engineer)",
      "company": "Company Name",
      "duration": "Duration (e.g. Jan 2021 - Present or 2 years)",
      "description": "Short bullet points summarizing achievements"
    }}
  ],
  "projects": [
    {{
      "title": "Project Title",
      "description": "Short description of the project and technologies used"
    }}
  ],
  "strengths": ["Strength 1", "Strength 2", "Strength 3"],
  "weaknesses": ["Weakness 1", "Weakness 2", "Weakness 3"],
  "overall_match_score": 85,
  "technical_score": 90,
  "ats_score": 88,
  "recommendation": "Strong Hire",
  "reason_for_recommendation": "Explain the rationale behind the recommendation in detail.",
  "interview_difficulty": "Medium",
  "suggested_interview_questions": [
    "Question 1",
    "Question 2",
    "Question 3"
  ],
  "suitable_job_roles": [
    "Role 1",
    "Role 2"
  ],
  "ai_summary": "Cohesive executive summary of candidate..."
}}
"""

        try:
            # Set up the generative model
            model = genai.GenerativeModel(
                model_name=self.get_model_name(),
                system_instruction=system_instruction
            )
            
            # Configure to enforce JSON output structure
            generation_config = {
                "response_mime_type": "application/json",
                "temperature": 0.1  # Low temperature for deterministic analysis
            }

            logger.info("Sending request to Gemini model...")
            response = model.generate_content(
                user_content,
                generation_config=generation_config
            )
            
            # Retrieve response text
            response_text = response.text.strip()
            
            if not response_text:
                raise ValueError("Received empty response from Gemini API.")
                
            # Parse response
            analysis_data = json.loads(response_text)
            
            # Ensure all required fields exist (defensive design)
            required_keys = [
                "candidate_name", "skills", "matched_skills", "missing_skills",
                "education", "experience", "projects", "strengths", "weaknesses",
                "overall_match_score", "technical_score", "ats_score", 
                "recommendation", "reason_for_recommendation", "interview_difficulty",
                "suggested_interview_questions", "suitable_job_roles", "ai_summary"
            ]
            
            for key in required_keys:
                if key not in analysis_data:
                    # Provide defaults
                    if "score" in key:
                        analysis_data[key] = 50
                    elif isinstance(key, list):
                        analysis_data[key] = []
                    else:
                        analysis_data[key] = "N/A"
                        
            return analysis_data

        except json.JSONDecodeError as jde:
            logger.error(f"Failed to parse Gemini JSON: {str(jde)}. Raw text: {response.text}")
            raise Exception("Gemini returned invalid JSON structure. Please retry candidate analysis.")
        except genai.types.generation_types.BlockedPromptException as bpe:
            logger.error(f"Gemini prompt blocked: {str(bpe)}")
            raise Exception("Analysis failed because the prompt was blocked by safety filters.")
        except Exception as e:
            logger.error(f"Gemini API call failed: {str(e)}")
            raise Exception(f"AI analysis failed: {str(e)}")
