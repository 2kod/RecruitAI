import os
import requests
import streamlit as st
from typing import Dict, Any, Optional
from fpdf import FPDF

import streamlit.components.v1 as components

def load_css() -> None:
    """Load custom CSS and inject Lucide Icons library with auto-rendering scripts in parent body."""
    css_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "assets", "style.css")
    if os.path.exists(css_path):
        with open(css_path, "r") as f:
            css_content = f.read()
        
        # 1. Inject Stylesheets in parent body
        st.markdown(f"<style>{css_content}</style>", unsafe_allow_html=True)
        
        # 2. Inject and run scripts in parent body using a 0x0 background iframe component
        script_html = """
        <script>
            const parentDoc = window.parent.document;
            
            // Inject Lucide script inside parent body if not present
            if (!parentDoc.getElementById('lucide-cdn-script')) {
                const s = parentDoc.createElement('script');
                s.id = 'lucide-cdn-script';
                s.src = 'https://unpkg.com/lucide@latest';
                s.onload = () => {
                    if (window.parent.lucide) {
                        window.parent.lucide.createIcons();
                    }
                };
                parentDoc.head.appendChild(s);
            }
            
            // Function to invoke icon styling creator on parent document
            const runParentLucide = () => {
                if (window.parent.lucide) {
                    window.parent.lucide.createIcons();
                }
            };
            
            // Watch parent body changes (MutationObserver) to auto-render icons on updates
            if (!window.parent.lucideObserverActive) {
                window.parent.lucideObserverActive = true;
                const obs = new MutationObserver(() => {
                    runParentLucide();
                });
                obs.observe(parentDoc.body, { childList: true, subtree: true });
            }
            
            // Trigger rendering immediately and on slight delay
            runParentLucide();
            setTimeout(runParentLucide, 200);
            setTimeout(runParentLucide, 1000);
        </script>
        """
        components.html(script_html, height=0, width=0)
    else:
        st.warning("CSS file style.css not found.")

def render_skeleton_loader() -> str:
    """Returns HTML and CSS structures for a premium shimmering skeleton loader."""
    return """
    <div class="skeleton-block skeleton-shimmer">
        <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 25px;">
            <div class="skeleton-line title" style="margin-bottom: 0; width: 45%;"></div>
            <div style="width: 100px; height: 30px; background-color: rgba(255,255,255,0.03); border-radius: 9999px;"></div>
        </div>
        <div class="skeleton-line text" style="width: 95%;"></div>
        <div class="skeleton-line text" style="width: 85%;"></div>
        <div class="skeleton-line text short"></div>
        <div style="display: flex; gap: 15px; margin-top: 30px; margin-bottom: 25px;">
            <div style="flex: 1; height: 90px; background-color: rgba(255,255,255,0.03); border: 1px solid rgba(255,255,255,0.05); border-radius: 12px; display: flex; flex-direction: column; justify-content: center; align-items: center;">
                <div style="width: 30px; height: 10px; background-color: rgba(255,255,255,0.05); margin-bottom: 8px; border-radius: 4px;"></div>
                <div style="width: 50px; height: 15px; background-color: rgba(255,255,255,0.08); border-radius: 4px;"></div>
            </div>
            <div style="flex: 1; height: 90px; background-color: rgba(255,255,255,0.03); border: 1px solid rgba(255,255,255,0.05); border-radius: 12px; display: flex; flex-direction: column; justify-content: center; align-items: center;">
                <div style="width: 30px; height: 10px; background-color: rgba(255,255,255,0.05); margin-bottom: 8px; border-radius: 4px;"></div>
                <div style="width: 50px; height: 15px; background-color: rgba(255,255,255,0.08); border-radius: 4px;"></div>
            </div>
            <div style="flex: 1; height: 90px; background-color: rgba(255,255,255,0.03); border: 1px solid rgba(255,255,255,0.05); border-radius: 12px; display: flex; flex-direction: column; justify-content: center; align-items: center;">
                <div style="width: 30px; height: 10px; background-color: rgba(255,255,255,0.05); margin-bottom: 8px; border-radius: 4px;"></div>
                <div style="width: 50px; height: 15px; background-color: rgba(255,255,255,0.08); border-radius: 4px;"></div>
            </div>
        </div>
        <div class="skeleton-line text" style="width: 70%; height: 15px; margin-top: 25px; margin-bottom: 15px;"></div>
        <div style="border-left: 2px solid rgba(255,255,255,0.05); padding-left: 20px; margin-left: 5px;">
            <div class="skeleton-line text" style="width: 90%; height: 10px; margin-bottom: 15px;"></div>
            <div class="skeleton-line text" style="width: 85%; height: 10px; margin-bottom: 15px;"></div>
        </div>
    </div>
    """

def load_lottie_url(url: str) -> Optional[Dict[str, Any]]:
    """Safe download helper for Lottie files with offline failover."""
    try:
        r = requests.get(url, timeout=5)
        if r.status_code == 200:
            return r.json()
        return None
    except Exception:
        return None

class CandidatePDFReport(FPDF):
    """PDF compiler for Candidate Match evaluations."""
    
    def __init__(self, candidate_name: str) -> None:
        super().__init__()
        self.candidate_name = candidate_name
        self.set_margins(15, 15, 15)
        self.set_auto_page_break(auto=True, margin=15)

    def header(self) -> None:
        self.set_fill_color(30, 27, 75)
        self.rect(0, 0, 210, 30, 'F')
        
        self.set_font("helvetica", "B", 16)
        self.set_text_color(255, 255, 255)
        self.set_y(10)
        self.cell(0, 10, "RECRUITAI - TALENT INTELLIGENCE REPORT", 0, 0, "C")
        
        self.set_fill_color(139, 92, 246)
        self.rect(0, 30, 210, 3, 'F')
        
        self.ln(22)

    def footer(self) -> None:
        self.set_y(-15)
        self.set_font("helvetica", "I", 8)
        self.set_text_color(128, 128, 128)
        
        self.set_draw_color(200, 200, 200)
        self.line(15, self.get_y() - 2, 195, self.get_y() - 2)
        
        self.cell(100, 10, f"Candidate: {self.candidate_name}", 0, 0, "L")
        self.cell(0, 10, f"Page {self.page_no()}", 0, 0, "R")

def generate_pdf_report(candidate: Dict[str, Any]) -> bytes:
    """Renders evaluation report into a PDF document."""
    name = candidate.get("name", "Candidate Report")
    pdf = CandidatePDFReport(name)
    pdf.add_page()
    
    pdf.set_font("helvetica", "B", 18)
    pdf.set_text_color(30, 27, 75)
    pdf.cell(0, 10, name.upper(), 0, 1, "L")
    
    rec = candidate.get("recommendation", "Consider")
    rec_colors = {
        "Strong Hire": (5, 150, 105),
        "Hire": (16, 185, 129),
        "Consider": (245, 158, 11),
        "No Hire": (239, 68, 68)
    }
    r, g, b = rec_colors.get(rec, (139, 92, 246))
    
    pdf.set_font("helvetica", "B", 11)
    pdf.set_text_color(r, g, b)
    pdf.cell(0, 8, f"RECOMMENDATION: {rec.upper()}", 0, 1, "L")
    
    pdf.ln(4)
    
    pdf.set_fill_color(243, 244, 246)
    pdf.set_draw_color(229, 231, 235)
    pdf.set_text_color(55, 65, 81)
    pdf.set_font("helvetica", "B", 10)
    
    pdf.cell(60, 8, "Overall Match Score", 1, 0, "C", True)
    pdf.cell(60, 8, "Technical Score", 1, 0, "C", True)
    pdf.cell(60, 8, "ATS Score", 1, 1, "C", True)
    
    pdf.set_font("helvetica", "", 12)
    pdf.set_text_color(17, 24, 39)
    pdf.cell(60, 10, f"{int(candidate.get('overall_score', 0))}%", 1, 0, "C")
    pdf.cell(60, 10, f"{int(candidate.get('technical_score', 0))}%", 1, 0, "C")
    pdf.cell(60, 10, f"{int(candidate.get('ats_score', 0))}%", 1, 1, "C")
    
    pdf.ln(6)
    
    pdf.set_font("helvetica", "B", 12)
    pdf.set_text_color(30, 27, 75)
    pdf.cell(0, 8, "Executive Summary", 0, 1, "L")
    pdf.set_draw_color(139, 92, 246)
    pdf.line(15, pdf.get_y(), 195, pdf.get_y())
    pdf.ln(3)
    
    pdf.set_font("helvetica", "", 10)
    pdf.set_text_color(55, 65, 81)
    pdf.multi_cell(0, 6, candidate.get("summary", "No summary available."))
    pdf.ln(6)

    pdf.set_font("helvetica", "B", 12)
    pdf.set_text_color(30, 27, 75)
    pdf.cell(0, 8, "Recommendation Rationale & Context", 0, 1, "L")
    pdf.line(15, pdf.get_y(), 195, pdf.get_y())
    pdf.ln(3)
    
    pdf.set_font("helvetica", "B", 10)
    pdf.set_text_color(107, 114, 128)
    pdf.cell(0, 6, f"Interview Difficulty: {candidate.get('interview_difficulty', 'Medium')}", 0, 1, "L")
    
    pdf.set_font("helvetica", "", 10)
    pdf.set_text_color(55, 65, 81)
    pdf.multi_cell(0, 6, candidate.get("reason_for_recommendation", ""))
    pdf.ln(6)

    pdf.set_font("helvetica", "B", 12)
    pdf.set_text_color(30, 27, 75)
    pdf.cell(0, 8, "Skills Fit Profile", 0, 1, "L")
    pdf.line(15, pdf.get_y(), 195, pdf.get_y())
    pdf.ln(3)
    
    matched = ", ".join(candidate.get("matched_skills", []))
    missing = ", ".join(candidate.get("missing_skills", []))
    
    pdf.set_font("helvetica", "B", 10)
    pdf.set_text_color(5, 150, 105)
    pdf.cell(0, 6, "Matched Skills:", 0, 1, "L")
    pdf.set_font("helvetica", "", 9)
    pdf.set_text_color(55, 65, 81)
    pdf.multi_cell(0, 5, matched if matched else "None identified.")
    pdf.ln(3)
    
    pdf.set_font("helvetica", "B", 10)
    pdf.set_text_color(220, 38, 38)
    pdf.cell(0, 6, "Missing / Recommended Skills to Add:", 0, 1, "L")
    pdf.set_font("helvetica", "", 9)
    pdf.set_text_color(55, 65, 81)
    pdf.multi_cell(0, 5, missing if missing else "None identified.")
    pdf.ln(6)

    pdf.set_font("helvetica", "B", 12)
    pdf.set_text_color(30, 27, 75)
    pdf.cell(0, 8, "Strengths & Weaknesses", 0, 1, "L")
    pdf.line(15, pdf.get_y(), 195, pdf.get_y())
    pdf.ln(3)
    
    col_width = 88
    start_x = pdf.get_x()
    start_y = pdf.get_y()
    
    pdf.set_font("helvetica", "B", 10)
    pdf.set_text_color(5, 150, 105)
    pdf.cell(col_width, 6, "Key Strengths:", 0, 1, "L")
    pdf.set_font("helvetica", "", 9)
    pdf.set_text_color(55, 65, 81)
    for s in candidate.get("strengths", []):
        pdf.cell(col_width, 5, f"- {s}", 0, 1, "L")
        
    end_y_1 = pdf.get_y()
    
    pdf.set_xy(start_x + col_width + 4, start_y)
    pdf.set_font("helvetica", "B", 10)
    pdf.set_text_color(220, 38, 38)
    pdf.cell(col_width, 6, "Development Areas:", 0, 1, "L")
    pdf.set_font("helvetica", "", 9)
    pdf.set_text_color(55, 65, 81)
    for w in candidate.get("weaknesses", []):
        pdf.cell(col_width, 5, f"- {w}", 0, 1, "L")
        
    end_y_2 = pdf.get_y()
    
    pdf.set_y(max(end_y_1, end_y_2) + 6)
    
    pdf.set_font("helvetica", "B", 12)
    pdf.set_text_color(30, 27, 75)
    pdf.cell(0, 8, "Target Roles & Suggested Interview Questions", 0, 1, "L")
    pdf.line(15, pdf.get_y(), 195, pdf.get_y())
    pdf.ln(3)
    
    roles = ", ".join(candidate.get("suitable_job_roles", []))
    pdf.set_font("helvetica", "B", 10)
    pdf.set_text_color(107, 114, 128)
    pdf.cell(0, 6, f"Alternate Suitable Roles: {roles}", 0, 1, "L")
    pdf.ln(2)
    
    pdf.set_font("helvetica", "", 9)
    pdf.set_text_color(55, 65, 81)
    for idx, q in enumerate(candidate.get("suggested_interview_questions", [])):
        pdf.multi_cell(0, 5, f"{idx+1}. {q}")
        pdf.ln(2)
        
    notes = candidate.get("recruiter_notes", "")
    if notes:
        pdf.ln(4)
        pdf.set_font("helvetica", "B", 12)
        pdf.set_text_color(30, 27, 75)
        pdf.cell(0, 8, "Recruiter Notes", 0, 1, "L")
        pdf.line(15, pdf.get_y(), 195, pdf.get_y())
        pdf.ln(3)
        pdf.set_font("helvetica", "I", 10)
        pdf.set_text_color(31, 41, 55)
        pdf.multi_cell(0, 6, notes)

    return bytes(pdf.output())
