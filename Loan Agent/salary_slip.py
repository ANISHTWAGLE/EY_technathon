"""
T.A.R.A.N.G. Salary Slip Extraction API
Uses Gemini 2.5 Flash multimodal to extract salary details from salary slips.
"""

import base64
import json
import os
import uvicorn
from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional
from google import genai  # pip install google-genai

app = FastAPI(
    title="T.A.R.A.N.G Salary Slip Extraction API",
    description="Extracts structured salary details from salary slip images using Gemini 2.5 Flash.",
    version="1.0.0"
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
)

# Response Model
class SalarySlipResult(BaseModel):
    employee_name: Optional[str]
    employer_name: Optional[str]
    net_salary: Optional[float]
    gross_salary: Optional[float]
    basic_salary: Optional[float]
    hra: Optional[float]
    deductions: Optional[float]
    month: Optional[str]
    year: Optional[str]

# Convert file to base64
def file_to_base64(file: UploadFile):
    file_bytes = file.file.read()
    return base64.b64encode(file_bytes).decode("utf-8")

# ===================== API ENDPOINT =====================

@app.post("/api/v1/salary-slip/analyze", response_model=SalarySlipResult)
async def analyze_salary_slip(file: UploadFile = File(...)):
    """
    Upload a salary slip image → Gemini extracts structured salary data.
    """

    try:
        # Read file
        base64_img = file_to_base64(file)

        # Get API key from environment
        api_key = os.environ.get("GENAI_API_KEY")
        if not api_key:
            raise HTTPException(status_code=500, detail="GENAI_API_KEY not set")

        # Initialize Gemini client
        client = genai.Client(api_key=api_key)

        # Send request to Gemini 2.5 Flash
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=[
                {
                    "inline_data": {
                        "mime_type": file.content_type or "image/jpeg",
                        "data": base64_img,
                    }
                },
                {
                    "text": """
You are a financial document extraction assistant.
Extract ONLY the following fields from the salary slip image:

{
  "employee_name": "",
  "employer_name": "",
  "net_salary": 0,
  "gross_salary": 0,
  "basic_salary": 0,
  "hra": 0,
  "deductions": 0,
  "month": "",
  "year": ""
}

RULES:
- net_salary MUST be take-home salary.
- Amounts must be NUMBERS (not strings).
- If a field is missing, return null.
- Do NOT guess values — extract only what is visible.
"""
                }
            ],
            config={
                "response_mime_type": "application/json",
                "response_schema": {
                    "type": "object",
                    "properties": {
                        "employee_name": {"type": "string"},
                        "employer_name": {"type": "string"},
                        "net_salary": {"type": "number"},
                        "gross_salary": {"type": "number"},
                        "basic_salary": {"type": "number"},
                        "hra": {"type": "number"},
                        "deductions": {"type": "number"},
                        "month": {"type": "string"},
                        "year": {"type": "string"},
                    },
                }
            }
        )

        # ---------------- SAFE JSON PARSING ----------------
        json_text = response.text  # LLM returns plain JSON string

        try:
            parsed = json.loads(json_text)
        except json.JSONDecodeError:
            print("Bad JSON from Gemini:", json_text)
            raise HTTPException(status_code=502, detail="LLM returned invalid JSON")

        return SalarySlipResult(**parsed)

    except Exception as e:
        print("Error:", e)
        raise HTTPException(status_code=500, detail=str(e))


# ===================== RUN SERVER =====================

if __name__ == "__main__":
    print("🚀 Starting Salary Slip Extraction API...")
    print("📌 POST http://localhost:8003/api/v1/salary-slip/analyze")
    uvicorn.run(app, host="0.0.0.0", port=8003)
