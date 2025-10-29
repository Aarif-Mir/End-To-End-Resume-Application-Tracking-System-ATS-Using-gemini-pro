## Smart ATS (Streamlit + Google Gemini 2.5 Pro)

A simple ATS helper that evaluates a PDF resume against a pasted Job Description (JD). It fetches text from the PDF, sends a structured prompt to Gemini 2.5 Pro, and validates the model’s response against a Pydantic schema, rendering clean JSON in the UI.

### Features
- PDF text extraction using PyPDF2
- Gemini 2.5 Pro evaluation with structured output (JSON)
- Pydantic schema validation for reliable keys and types
- Streamlit UI with input validation, spinner, and error handling

### Tech Stack
- Streamlit
- Google Generative AI (Gemini 2.5 Pro)
- PyPDF2
- python-dotenv
- Pydantic

### Prerequisites
- Python 3.8+
- Google API key for Gemini
  - Get it from `https://makersuite.google.com/app/apikey`

### Installation
```bash
pip install -r requirements.txt
```

### Setup
Create a `.env` file in this directory (or project root) with:
```env
GOOGLE_API_KEY=your_google_api_key_here
```

### Usage
Run the Streamlit app:
```bash
streamlit run resume_ATS_checker.py
```

Steps:
1) Paste the Job Description (JD)
2) Upload your resume PDF
3) Click Submit to see the structured evaluation

### Structured Output Schema
The model is instructed to return ONLY a single JSON object with these exact snake_case keys and types:
```json
{
  "jd_match": "78%",
  "missing_keywords": ["Kubernetes", "Airflow","..."],
  "profile_summary": "Concise summary with actionable suggestions."
}
```

The app validates this with a Pydantic model and displays the JSON via `st.json`. If validation fails, the raw model response is shown.

### Notes and Limitations
- Some PDFs may not extract perfectly; formatting or scanned PDFs can reduce quality
- Very large resumes are truncated to keep requests within model limits
- API usage is subject to your Google Generative AI quota and rate limits



