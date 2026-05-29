"""
Example script to test cold-mail N8N webhook.
Set N8N_COLD_MAIL_URL in project root .env before running.
"""
import os
import sys
from pathlib import Path

import requests
from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parents[2] / ".env")

WEBHOOK_URL = os.getenv("N8N_COLD_MAIL_URL")
if not WEBHOOK_URL:
    print("Set N8N_COLD_MAIL_URL in .env", file=sys.stderr)
    sys.exit(1)

payload = {
    "resume_url": "https://example.com/resume.pdf",
    "candidate_email": "candidate@example.com",
    "recruiter's_email": "recruiter@example.com",
    "job_description": "Sample job description for testing.",
}

print("Sending test payload to N8N webhook...")
response = requests.post(WEBHOOK_URL, json=payload, timeout=30)
print(f"Status: {response.status_code}")
print(f"Response: {response.text}")
