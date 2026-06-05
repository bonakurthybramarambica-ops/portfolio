from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel, EmailStr
from datetime import datetime
import os
import json

app = FastAPI(
    title="Bramarambica Portfolio API",
    description="Production-ready portfolio backend",
    version="1.0.0"
)

# -----------------------------
# Paths
# -----------------------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_DIR = os.path.abspath(os.path.join(BASE_DIR, ".."))
FRONTEND_DIR = os.path.join(PROJECT_DIR, "frontend")
PUBLIC_DIR = os.path.join(FRONTEND_DIR, "public")

# -----------------------------
# CORS
# -----------------------------
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# -----------------------------
# Static Files
# -----------------------------
if os.path.exists(PUBLIC_DIR):
    app.mount(
        "/static",
        StaticFiles(directory=PUBLIC_DIR),
        name="static"
    )

# -----------------------------
# Models
# -----------------------------
class ContactForm(BaseModel):
    name: str
    email: EmailStr
    subject: str
    message: str

# -----------------------------
# Routes
# -----------------------------
@app.get("/")
async def serve_frontend():
    portfolio_file = os.path.join(FRONTEND_DIR, "portfolio.html")

    if os.path.exists(portfolio_file):
        return FileResponse(portfolio_file)

    return JSONResponse(
        content={"error": "portfolio.html not found"},
        status_code=404
    )

@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "timestamp": datetime.utcnow().isoformat()
    }

@app.get("/api/projects")
async def get_projects():
    return {
        "projects": [
            {
                "id": 1,
                "title": "AI Medical Chatbot",
                "stack": ["Flask", "Groq LLMs", "Render", "Python"],
                "live_url": "https://medical-chatbot-zzm7.onrender.com/",
                "github": "https://github.com/bonakurthybramarambica-ops",
                "description": "Full-stack AI medical chatbot with hybrid LLM + rule-based response system"
            },
            {
                "id": 2,
                "title": "Quality Audit Automation",
                "stack": ["Python", "Excel", "AI Tools", "Salesforce"],
                "live_url": None,
                "github": "https://github.com/bonakurthybramarambica-ops",
                "description": "Automated audit summarization and KPI dashboard generation pipeline"
            }
        ]
    }

@app.post("/api/contact")
async def submit_contact(form: ContactForm):
    try:
        log_file = os.path.join(BASE_DIR, "contact_log.json")

        existing = []
        if os.path.exists(log_file):
            try:
                with open(log_file, "r", encoding="utf-8") as f:
                    existing = json.load(f)
            except:
                existing = []

        existing.append({
            "timestamp": datetime.utcnow().isoformat(),
            "name": form.name,
            "email": form.email,
            "subject": form.subject,
            "message": form.message
        })

        with open(log_file, "w", encoding="utf-8") as f:
            json.dump(existing, f, indent=2)

        return {
            "success": True,
            "message": "Thank you! I will get back to you shortly."
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

# -----------------------------
# Run Locally
# -----------------------------
if __name__ == "__main__":
    import uvicorn

    port = int(os.environ.get("PORT", 10000))

    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=port,
        reload=True
    )