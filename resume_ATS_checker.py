import streamlit as st
import google.generativeai as genai
import os
import PyPDF2 as pdf
from dotenv import load_dotenv
import json
from typing import List
from pydantic import BaseModel, Field, ValidationError

load_dotenv() 

genai.configure(api_key=os.getenv("GOOGLE_API_KEY"))

def get_gemini_response(user_input: str, generation_config: dict | None = None) -> str:
    model = genai.GenerativeModel('models/gemini-2.5-pro')
    response = model.generate_content(user_input, generation_config=generation_config)
    return response.text

def input_pdf_text(uploaded_file):
    reader=pdf.PdfReader(uploaded_file)
    text=""
    for page in range(len(reader.pages)):
        page=reader.pages[page]
        text+=str(page.extract_text())
    return text

# Prompt Template

input_prompt = """
You are an experienced ATS (Applicant Tracking System) evaluator with strong knowledge of
software engineering, data science, data analytics, and big data engineering roles. Evaluate the
candidate resume against the provided job description.

Provide the following fields:
1) jd_match: an estimated percentage match to the job description (string, e.g., "78%")
2) missing_keywords: a concise list of important missing keywords/skills (array of strings)
3) profile_summary: a brief summary with actionable suggestions (string)

Return ONLY a single JSON object with EXACTLY these keys and types:
{{"jd_match":"%","missing_keywords":[],"profile_summary":""}}

Resume:
{text}

Job Description:
{jd}
"""

# Structured output schema using Pydantic
class ATSEval(BaseModel):
    jd_match: str = Field(description="Estimated JD match percentage as a string, e.g., '78%'")
    missing_keywords: List[str] = Field(description="List of important missing keywords/skills")
    profile_summary: str = Field(description="Brief profile summary with actionable suggestions")

## streamlit app
st.title("Smart ATS")
st.text("Improve Your Resume ATS")
jd = st.text_area("Paste the Job Description")
uploaded_file = st.file_uploader("Upload Your Resume", type="pdf", help="Please upload a PDF resume")

api_key = os.getenv("GOOGLE_API_KEY")
if not api_key:
    st.warning("GOOGLE_API_KEY is not set. Add it to your .env and restart.")

submit = st.button("Submit")

if submit:
    if not jd:
        st.error("Please paste a job description.")
    elif uploaded_file is None:
        st.error("Please upload your resume PDF.")
    else:
        try:
            with st.spinner("Evaluating your resume against the job description..."):
                text = input_pdf_text(uploaded_file)

                # Length guard: prevent extremely large payloads
                max_chars = 20000
                if len(text) > max_chars:
                    text = text[:max_chars]

                input_prompt_filled = input_prompt.format(text=text, jd=jd)
                generation_config = {
                    "response_mime_type": "application/json",
                    "response_schema": ATSEval,
                }
                response = get_gemini_response(input_prompt_filled, generation_config=generation_config)
                st.subheader("ATS Evaluation")
                print(response)   # debug
                st.write(response)
                
            # First try strict Pydantic validation (preferred)
            try:
                ats_eval = ATSEval.model_validate_json(response)
                st.subheader("ATS Evaluation")
                st.json(ats_eval.model_dump())
            except ValidationError:
                # Fallback: show raw response
                st.subheader("ATS Evaluation (raw)")
                st.write(response)
        except Exception as e:
            st.error(f"Something went wrong: {e}")
