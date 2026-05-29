"""
Simplified Interview Service for Resume Intelligence Suite
"""

from fastapi import FastAPI, File, UploadFile, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import List, Dict, Any
import os
import json
import uuid
import shutil
from datetime import datetime
from pathlib import Path
import fitz  # PyMuPDF
import _env  # noqa: F401

try:
    from langchain_groq import ChatGroq
    LANGCHAIN_AVAILABLE = True
except ImportError:
    LANGCHAIN_AVAILABLE = False
    class ChatGroq:
        def __init__(self, *args, **kwargs):
            pass
        def invoke(self, prompt):
            return type('MockResponse', (), {'content': 'Mock response'})()

# Initialize FastAPI app
app = FastAPI(
    title="Interview Service API",
    description="Simplified interview service for Resume Intelligence Suite",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize directories (relative to py_files for stable paths on Windows)
_BASE = Path(__file__).resolve().parent
UPLOAD_DIR = _BASE / "uploads"
REPORTS_DIR = _BASE / "reports"

for directory in [UPLOAD_DIR, REPORTS_DIR]:
    directory.mkdir(exist_ok=True)

# Initialize Groq LLM
groq_api_key = os.getenv("GROQ_API_KEY")
if not groq_api_key or not LANGCHAIN_AVAILABLE:
    if not LANGCHAIN_AVAILABLE:
        print("WARNING: langchain_groq not installed. Using mock responses.")
    else:
        print("WARNING: GROQ_API_KEY not found. Using mock responses.")
    llm = None
else:
    llm = ChatGroq(
        model_name="llama3-70b-8192",
        api_key=groq_api_key
    )

# Session storage
sessions: Dict[str, Dict[str, Any]] = {}

# Pydantic Models
class InterviewSetupResponse(BaseModel):
    session_id: str
    message: str
    questions_count: int
    questions_preview: List[Dict[str, str]]

class QuestionResponse(BaseModel):
    question_number: int
    total_questions: int
    question: str
    difficulty: str

# Helper Functions
def extract_text_from_pdf(file_path: str) -> str:
    """Extract text from PDF file"""
    text = ""
    try:
        pdf_document = fitz.open(file_path)
        for page_num in range(len(pdf_document)):
            page = pdf_document[page_num]
            page_text = page.get_text()
            if page_text:
                text += page_text + "\n"
        pdf_document.close()
    except Exception as e:
        print(f"Error extracting PDF text: {e}")
    return text

def generate_mock_questions(resume_text: str, jd_text: str) -> List[Dict]:
    """Generate mock interview questions"""
    return [
        {"question": "Tell me about yourself and your background.", "difficulty": "easy"},
        {"question": "What are your key strengths relevant to this position?", "difficulty": "easy"},
        {"question": "Describe a challenging project you've worked on.", "difficulty": "medium"},
        {"question": "How do you handle tight deadlines and pressure?", "difficulty": "medium"},
        {"question": "What are your career goals for the next 3-5 years?", "difficulty": "easy"},
        {"question": "How do you stay updated with industry trends?", "difficulty": "medium"},
        {"question": "Describe your experience with team collaboration.", "difficulty": "easy"},
        {"question": "What makes you the best candidate for this role?", "difficulty": "medium"},
        {"question": "How would you approach solving a complex problem?", "difficulty": "hard"},
        {"question": "What are your salary expectations?", "difficulty": "hard"}
    ]

def generate_questions_with_llm(resume_text: str, jd_text: str) -> List[Dict]:
    """Generate questions using LLM"""
    if not llm:
        return generate_mock_questions(resume_text, jd_text)
    
    try:
        prompt = f"""
        Based on the following resume and job description, generate exactly 10 interview questions:
        4 easy, 4 medium, 2 hard difficulty levels.
        
        Resume:
        {resume_text[:1000]}
        
        Job Description:
        {jd_text[:1000]}
        
        Return as JSON array with objects having "question" and "difficulty" fields.
        """
        
        response = llm.invoke(prompt)
        # Parse response and return questions
        # For now, return mock questions
        return generate_mock_questions(resume_text, jd_text)
    except Exception as e:
        print(f"Error generating questions with LLM: {e}")
        return generate_mock_questions(resume_text, jd_text)

def save_uploaded_file(upload_file: UploadFile, directory: Path) -> Path:
    """Save uploaded file"""
    file_path = directory / f"{uuid.uuid4()}_{upload_file.filename}"
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(upload_file.file, buffer)
    return file_path

# API Endpoints
@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Interview Service API",
        "version": "1.0.0",
        "status": "active"
    }

@app.post("/api/interview/setup", response_model=InterviewSetupResponse)
async def setup_interview(
    resume: UploadFile = File(...),
    candidate_name: str = Form(...),
    position: str = Form(...),
    job_description: str = Form(...)
):
    """Setup interview session"""
    try:
        # Save and parse resume
        resume_path = save_uploaded_file(resume, UPLOAD_DIR)
        resume_text = extract_text_from_pdf(str(resume_path))
        
        # Generate questions
        questions = generate_questions_with_llm(resume_text, job_description)
        
        # Create session
        session_id = str(uuid.uuid4())
        sessions[session_id] = {
            'session_id': session_id,
            'candidate_name': candidate_name,
            'position': position,
            'resume_text': resume_text,
            'jd_text': job_description,
            'questions': questions,
            'current_question': 0,
            'answers': [],
            'created_at': datetime.now().isoformat(),
            'status': 'active'
        }
        
        # Cleanup
        try:
            os.remove(resume_path)
        except:
            pass
        
        # Preview questions
        questions_preview = [
            {
                "difficulty": q["difficulty"],
                "question": q["question"][:100] + "..." if len(q["question"]) > 100 else q["question"]
            }
            for q in questions
        ]
        
        return InterviewSetupResponse(
            session_id=session_id,
            message="Interview setup successful. Ready to start.",
            questions_count=len(questions),
            questions_preview=questions_preview
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Setup failed: {str(e)}")

@app.get("/api/interview/question/{session_id}", response_model=QuestionResponse)
async def get_current_question(session_id: str):
    """Get current question for the session"""
    try:
        if session_id not in sessions:
            raise HTTPException(status_code=404, detail="Session not found")
        
        session = sessions[session_id]
        current_idx = session['current_question']
        questions = session['questions']
        
        if current_idx >= len(questions):
            raise HTTPException(
                status_code=400, 
                detail=f"All questions completed. Total: {len(questions)}"
            )
        
        question = questions[current_idx]
        
        return QuestionResponse(
            question_number=current_idx + 1,
            total_questions=len(questions),
            question=question['question'],
            difficulty=question['difficulty']
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/interview/answer")
async def submit_answer(
    session_id: str = Form(...),
    question_number: int = Form(...),
    answer_text: str = Form(...)
):
    """Submit text answer for a question"""
    try:
        if session_id not in sessions:
            raise HTTPException(status_code=404, detail="Session not found")
        
        session = sessions[session_id]
        
        # Validate question number
        question_idx = question_number - 1
        if question_idx >= len(session['questions']) or question_idx < 0:
            raise HTTPException(status_code=400, detail="Invalid question number")
        
        question_data = session['questions'][question_idx]
        
        # Mock analysis
        analysis = {
            "overall_score": 85,
            "relevance_score": 90,
            "clarity_score": 80,
            "completeness_score": 85,
            "feedback": "Good answer with relevant points. Could be more detailed in specific examples."
        }
        
        # Store answer
        session['answers'].append({
            'question_number': question_number,
            'question': question_data['question'],
            'difficulty': question_data['difficulty'],
            'answer': answer_text,
            'analysis': analysis
        })
        
        # Move to next question
        session['current_question'] = question_number
        
        return {
            "question_number": question_number,
            "analysis": analysis,
            "feedback": analysis.get('feedback', 'Answer received.')
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Answer submission failed: {str(e)}")

@app.get("/api/interview/report/{session_id}")
async def get_interview_report(session_id: str):
    """Generate and retrieve final interview report"""
    try:
        if session_id not in sessions:
            raise HTTPException(status_code=404, detail="Session not found")
        
        session = sessions[session_id]
        
        if len(session['answers']) == 0:
            raise HTTPException(status_code=400, detail="No answers submitted yet")
        
        # Mark session as completed
        session['status'] = 'completed'
        
        # Generate mock report
        total_score = sum(answer['analysis']['overall_score'] for answer in session['answers']) / len(session['answers'])
        
        report = {
            "candidate_name": session['candidate_name'],
            "position": session['position'],
            "session_id": session_id,
            "total_questions": len(session['questions']),
            "answered_questions": len(session['answers']),
            "overall_score": round(total_score, 1),
            "performance_summary": "Good performance overall with strong communication skills.",
            "recommendations": [
                "Provide more specific examples in answers",
                "Structure responses more clearly",
                "Practice technical problem-solving"
            ],
            "detailed_answers": session['answers']
        }
        
        return JSONResponse(content=report)
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Report generation failed: {str(e)}")


@app.delete("/api/interview/session/{session_id}")
async def delete_session(session_id: str):
    """End and remove an interview session."""
    if session_id not in sessions:
        raise HTTPException(status_code=404, detail="Session not found")
    del sessions[session_id]
    return {"message": "Session ended", "session_id": session_id}


@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "groq_configured": bool(os.getenv("GROQ_API_KEY")),
        "active_sessions": len(sessions),
    }

# Server will be run by uvicorn command
