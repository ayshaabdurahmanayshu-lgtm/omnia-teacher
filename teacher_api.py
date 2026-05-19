from fastapi import FastAPI, HTTPException, Header
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import requests
import json

app = FastAPI(title="OMNIA AI Teacher API")

# ዌብሳይቱ እና ሰርቨሩ እንዲገናኙ የሚፈቅድ
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

GROQ_API_KEY = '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'
CUSTOM_APP_API_KEY = "OMNIA_STUDENT_SECRET_12345"

class StudentQuestion(BaseModel):
    question: str

@app.get("/")
def home():
    return {"status": "online", "message": "OMNIA Teacher Server is running."}

@app.post("/ask_teacher")
def ask_teacher(data: StudentQuestion, x_api_key: str = Header(None)):
    if x_api_key != CUSTOM_APP_API_KEY:
        raise HTTPException(status_code=401, detail="Invalid API Key.")
    
    user_question = data.question.strip()
    groq_url = "https://api.groq.com/openai/v1/chat/completions"
    headers = {"Authorization": f"Bearer {GROQ_API_KEY}", "Content-Type": "application/json"}
    
    system_instruction = (
        "Your name is OMNIA TEACHER. You are an expert school teacher AI. "
        "Answer students' questions clearly and step-by-step. You can use English, Amharic, or Arabic."
    )
    
    payload = {
        "model": "llama-3.3-70b-versatile",
        "messages": [
            {"role": "system", "content": system_instruction},
            {"role": "user", "content": user_question}
        ]
    }
    
    try:
        response = requests.post(groq_url, headers=headers, data=json.dumps(payload))
        ai_reply = response.json()['choices'][0]['message']['content']
        return {"status": "success", "teacher_answer": ai_reply}
    except Exception as e:
        raise HTTPException(status_code=500, detail="Server error.")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)