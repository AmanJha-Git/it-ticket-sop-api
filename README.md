# IT Ticket & SOP Resolution REST API

A lightweight FastAPI REST service that matches incoming IT support tickets with reference Standard Operating Procedures (SOPs), generates step-by-step troubleshooting guidance and closure checklists via Google Gemini API, and stores ticket history in SQLite.

## Tech Stack
- **Backend:*** Python, FastAPI, Pydantic, Uvicorn
- **AI Integration:** Google Gemini API (`google-genai`)
- **Database:** SQLite (`sqlite3`)

## Setup & Run
1. Install dependencies: `pip install -r requirements.txt`
2. Set your API key: `$env:GEMINI_API_KEY="your_api_key"`
3. Start the server: `uvicorn app:app --reload`
4. Open Swagger UI: `http://127.0.0.1:8000/docs`