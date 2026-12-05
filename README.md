# 🎤 Interview Analyzer

An AI mock interview app. Choose a job role, answer questions one at a time, and receive instant feedback with a final report.

## Features
- Interview questions based on job role and experience level
- Choice of 3, 5, or 7 questions
- Score, strength, improvement, and sample answer for each response
- Downloadable final report

## Tech Stack
- **Frontend:** Streamlit
- **Backend:** FastAPI and Uvicorn
- **AI model:** `openai/gpt-oss-120b` via the Groq API
- **Language:** Python

## How It Works
```
User -> Streamlit (app.py) -> FastAPI /reply (chat.py) -> Groq API
```

## Project Structure
```
interview-analyzer/
├── app.py              # User interface
├── chat.py             # API backend
├── requirements.txt    # Dependencies
├── .gitignore
└── README.md
```

## Run Locally

1. Install the dependencies:
   ```
   pip install -r requirements.txt
   ```
2. Create a `.env` file in the project folder:
   ```
   GROQ_API_KEY=your_key_here
   ```
3. Start the backend:
   ```
   python chat.py
   ```
4. In a second terminal, start the frontend:
   ```
   streamlit run app.py
   ```

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Health check |
| POST | `/reply` | Returns the next question or feedback |

Interactive API documentation is available at `http://127.0.0.1:8000/docs`.

Example request body for `/reply`:
```json
{
  "role": "Python Developer",
  "level": "Junior",
  "total": 3,
  "history": [{"role": "user", "content": "Start the interview."}]
}
```

## Deployment

**Backend (Render)**
- Build command: `pip install -r requirements.txt`
- Start command: `uvicorn chat:app --host 0.0.0.0 --port $PORT`
- Environment variable: `GROQ_API_KEY`

**Frontend (Streamlit Community Cloud)**
- Main file: `app.py`
- Secret: `API_URL = "https://your-service-name.onrender.com"`

## Limitations
- A free Render service sleeps when idle, so the first request can be slow.
- AI scores are for practice only and may not be accurate.
- Do not enter personal or confidential information.

## Author
Laalain Fatima
