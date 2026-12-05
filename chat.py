import os
from typing import Literal

import uvicorn
from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from groq import Groq, GroqError, RateLimitError
from pydantic import BaseModel, Field

load_dotenv(override=True)

MODEL = "openai/gpt-oss-120b"
client = Groq(api_key=os.environ["GROQ_API_KEY"])
app = FastAPI(title="Interview Analyzer API")


class Message(BaseModel):
    role: Literal["user", "assistant"]
    content: str = Field(min_length=1, max_length=8000)


class InterviewRequest(BaseModel):
    role: str = Field(min_length=1, max_length=60)
    level: Literal["Intern", "Junior", "Mid-level", "Senior"]
    total: Literal[3, 5, 7]
    history: list[Message] = Field(min_length=1, max_length=15)


def build_prompt(data: InterviewRequest) -> str:
    """Create instructions based on the interview progress."""
    answered = (len(data.history) - 1) // 2
    prompt = (
        f"You are a professional interviewer hiring a {data.level} {data.role}. "
        "Use clear, simple English and stay on the topic of this interview. "
    )
    if answered == 0:
        return prompt + "Greet the candidate briefly and ask only the first question."

    feedback = (
        "Evaluate the latest answer with: Score (out of 10), Strength, "
        "Improvement, and a short Sample Answer. "
    )
    if answered < data.total:
        return prompt + feedback + "Then ask the next question."
    return prompt + feedback + (
        "Then write a Final Report with: Overall Score, Key Strengths, "
        "Areas to Improve, and Next Steps. Do not ask more questions."
    )


@app.get("/")
def health():
    return {"status": "ok"}


@app.post("/reply")
def reply(data: InterviewRequest):
    messages = [{"role": "system", "content": build_prompt(data)}]
    messages += [m.model_dump() for m in data.history]
    try:
        response = client.chat.completions.create(
            model=MODEL,
            messages=messages,
            max_tokens=2000,
            reasoning_effort="low",
        )
    except RateLimitError:
        raise HTTPException(429, "The service is busy. Please wait a minute.")
    except GroqError:
        raise HTTPException(502, "The AI service is unavailable.")

    text = response.choices[0].message.content
    if not text:
        raise HTTPException(502, "No response was generated.")
    return {"reply": text}


if __name__ == "__main__":
    uvicorn.run("chat:app", host="127.0.0.1", port=8000, reload=True)