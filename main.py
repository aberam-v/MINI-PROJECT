from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
import time
import ollama
from pydantic import BaseModel
from app.database import get_db, RequestLog

app = FastAPI(title="TraceAI Free")

app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

class GenerateRequest(BaseModel):
    user_input: str
    prompt_version: str = "v1.0"

def evaluate_quality(output: str) -> str:
    if not output or len(output) < 30:
        return "Bad"
    elif len(output) < 100:
        return "Average"
    return "Good"

@app.post("/generate")
def generate(request: GenerateRequest, db: Session = Depends(get_db)):
    start_time = time.time()
    try:
        full_prompt = f"Prompt Version {request.prompt_version}:\n{request.user_input}"
        
        response = ollama.chat(model="llama3.2:1b", messages=[{"role": "user", "content": full_prompt}])
        output = response['message']['content']
        
        latency = (time.time() - start_time) * 1000
        quality = evaluate_quality(output)
        
        log = RequestLog(
            user_input=request.user_input,
            prompt_version=request.prompt_version,
            full_prompt=full_prompt,
            output=output[:500],
            latency_ms=latency,
            success=True,
            quality_rating=quality
        )
        db.add(log)
        db.commit()
        
        return {"output": output[:300], "latency": round(latency, 2), "quality": quality, "prompt_version": request.prompt_version}
    except Exception as e:
        print("Error:", str(e))
        return {"error": str(e)}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)