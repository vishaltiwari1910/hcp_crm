# AI-First CRM HCP Module

This repository is a full-stack implementation of the Round 1 assignment. It focuses on the **HCP Log Interaction Screen** for a life-sciences field rep and supports both structured logging and a conversational AI workflow.

## What this project does

- Lets a rep log an HCP interaction using a structured form
- Lets the same interaction be captured through a chat-style AI assistant
- Stores interaction data in SQL tables
- Uses LangGraph to route tool usage for CRM workflows
- Uses Groq models for natural language understanding and assistant replies
- Supports edit, search, follow-up, sentiment analysis, and next-action recommendations

## Main features

### Frontend

- React UI built with Vite
- Redux Toolkit for app state
- Dual mode screen: Form mode and Chat mode
- Modern responsive layout with Inter font
- Recent activity feed for logged actions

### Backend

- FastAPI REST API
- SQLAlchemy database layer
- LangGraph agent for tool-based AI orchestration
- Groq integration for LLM-driven responses
- MySQL support through `pymysql`

### AI tools available in the agent

- `Log Interaction` - saves interaction data and creates a summary
- `Edit Interaction` - updates an existing interaction record
- `Search HCP` - searches HCP master data by name
- `Schedule Follow-up` - creates a follow-up task recommendation
- `Analyze Sentiment` - classifies the interaction tone
- `Generate Next Actions` - suggests next sales actions

## Project structure

- `frontend/` - React + Redux UI
- `backend/` - FastAPI app, LangGraph agent, SQLAlchemy models, services
- `backend/app/models/` - database models and request/response schemas
- `backend/app/services/` - business logic and LangGraph tools

## Prerequisites

Install these before running the project:

- Node.js 18+ and npm
- Python 3.14+ or a compatible Python 3.11+ install
- MySQL Server running locally
- MySQL Workbench optional, useful for viewing data
- Groq API key

## Local setup

### 1) Clone or open the repository

Open the project root folder in VS Code or File Explorer.

### 2) Backend setup

Open PowerShell in the `backend/` folder and run:

```powershell
python -m venv .venv
```

Activate the virtual environment:

```powershell
.\.venv\Scripts\Activate.ps1
```

Install Python dependencies:

```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 3) Configure backend environment variables

Create or update `backend/.env` with values like these:

```env
DATABASE_URL=mysql+pymysql://root:YOUR_PASSWORD@127.0.0.1:3306/hcp_crm
GROQ_API_KEY=your_groq_key_here
GROQ_MODEL=llama-3.3-70b-versatile
GROQ_FALLBACK_MODEL=llama-3.3-70b-versatile
API_PREFIX=/api
```

Important:

- If your MySQL password contains special characters, URL-encode them.
- The project can fall back to SQLite for quick testing, but MySQL is recommended for the assignment demo.

### 4) Create the database

In MySQL Workbench or the MySQL console, create the schema:

```sql
CREATE DATABASE hcp_crm;
```

### 5) Start the backend

Run the API from the `backend/` folder:

```powershell
python -m uvicorn app.main:app --reload
```

Backend default URL:

- `http://127.0.0.1:8000`

### 6) Frontend setup

Open PowerShell in the `frontend/` folder and run:

```powershell
npm install
npm run dev
```

Frontend default URL:

- `http://localhost:5173`

## How to check the project on your system

Use this quick checklist after starting both apps:

1. Open `http://127.0.0.1:8000/api/health` in a browser.
2. Confirm the backend returns:
	- `{"status":"ok","service":"AI-First CRM HCP Module"}`
3. Open the frontend URL in the browser.
4. Use Form mode to log an interaction.
5. Switch to Chat mode and send an interaction message.
6. Open MySQL Workbench and inspect the `interactions` table.
7. Verify a new row was inserted.

## Where data is stored

The app stores data in two main tables:

- `interactions` - full interaction log data
- `hcps` - HCP master data and sentiment updates

The main persistence logic is in:

- `backend/app/services/tools.py`
- `backend/app/models/db_models.py`

## API endpoints

### Health and data

- `GET /api/health`
- `GET /api/hcps`
- `GET /api/interactions`
- `POST /api/interactions`
- `PUT /api/interactions/{interaction_id}`

### AI tool endpoints

- `POST /api/tools/log-interaction`
- `POST /api/tools/edit-interaction`
- `GET /api/tools/search-hcp`
- `POST /api/tools/schedule-follow-up`
- `POST /api/tools/analyze-sentiment`

### Agent endpoint

- `POST /api/agent/chat`

## Example usage flow

### Form flow

1. Fill the HCP name, interaction type, date, time, and notes.
2. Click `Log Interaction`.
3. The backend stores the record in MySQL.
4. A summary is generated and shown in the activity feed.

### Chat flow

1. Enter a natural language message.
2. Click `Send to LangGraph Agent`.
3. The backend agent interprets the request.
4. It can call tools like log, edit, search, sentiment analysis, and follow-up scheduling.
5. The assistant reply is shown in the chat response panel.

## How to verify MySQL is connected

You can confirm the DB connection in any of these ways:

### Using MySQL Workbench

- Open the `hcp_crm` schema
- Run:

```sql
SELECT 1;
SELECT * FROM interactions ORDER BY id DESC LIMIT 10;
SELECT * FROM hcps ORDER BY id DESC LIMIT 10;
```

### Using the terminal

```powershell
mysql -h 127.0.0.1 -u root -p -D hcp_crm
```

If the prompt opens, the connection is working.

## Troubleshooting

### Backend does not start

- Check that the virtual environment is activated
- Check `DATABASE_URL` in `backend/.env`
- Make sure MySQL service is running
- Verify `GROQ_API_KEY` is present

### Chat says backend agent cannot be reached

- Restart the backend server
- Make sure the Groq API key is valid
- Confirm the selected Groq model is supported

### Frontend build or dev server fails

- Run `npm install` again inside `frontend/`
- Make sure Node.js is installed
- Check `frontend/.env` if you are using a custom API base URL

### No data appears in MySQL

- Confirm the frontend is calling the backend API on `http://127.0.0.1:8000`
- Check the backend terminal for errors
- Query the database directly with MySQL Workbench

## GitHub push steps

If you want the repository to stay on `master`, you can use this flow:

```powershell
git init
git add .
git commit -m "Initial AI-first CRM HCP module"
git branch -M master
git remote add origin https://github.com/your-username/your-repo-name.git
git push -u origin master
```

## Notes

- `.env` files are ignored by Git and should not be committed.
- The assignment originally mentions `gemma2-9b-it`, but the current Groq default in this project uses a supported model so the agent can run reliably.
- The backend is designed to work with MySQL for the final demo.
