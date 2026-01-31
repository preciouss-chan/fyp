# MoodStudy - AI-Powered Mood-Adaptive To-Do App

An emotion-sensitive to-do application that transforms unstructured text into a daily schedule, adapts tasks based on mood, and forecasts the likelihood of procrastination using OpenAI's GPT models.

## Features

- **Mood Detection**: Analyze user text input to detect emotional state using OpenAI GPT-4
- **Task Extraction**: Automatically extract structured tasks from unstructured text
- **Adaptive Scheduling**: Get personalized task recommendations based on your current mood
- **Procrastination Prediction**: Predict likelihood of procrastination based on task history
- **Task Management**: Full CRUD operations for tasks with priorities, categories, and deadlines

## Tech Stack

- **Backend**: Flask (Python)
- **Frontend**: React
- **AI**: OpenAI GPT-4 API
- **CORS**: flask-cors for cross-origin requests

## Setup Instructions

### Prerequisites

- Python 3.8+
- Node.js 14+
- OpenAI API key

### Backend Setup

1. Navigate to the backend directory:

```bash
cd backend
```

2. Create a virtual environment (recommended):

````bash
python3 -m venv venv
 # MoodStudy — AI‑Powered Mood‑Adaptive To‑Do App

Lightweight final-year project that extracts tasks from free text, detects user mood, generates adaptive schedules, and predicts procrastination using OpenAI.

---

## Quick start (macOS)

1. Backend: open a terminal and activate the provided virtualenv (recommended):

```bash
cd backend
source env/bin/activate
````

If you prefer a fresh virtualenv instead of the included `backend/env`:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

2. Create a `.env` file in the `backend` folder with at minimum:

```env
OPENAI_API_KEY=your_openai_api_key_here
SECRET_KEY=your_secret_key_here
```

3. Start the backend API:

```bash
# from backend/
python server.py
```

The backend listens on http://localhost:5000 by default.

4. Frontend: open a second terminal and run:

```bash
cd frontend
npm install
npm start
```

The React app runs on http://localhost:3000 and proxies API calls to the backend (see `frontend/package.json`).

---

## Prerequisites

- Python 3.8+ (the repo includes `backend/env` with a Python 3.13 virtualenv)
- Node.js and npm
- An OpenAI API key (set in `backend/.env`)

## Files you may care about

- `backend/server.py` — Flask app entrypoint and routes registration
- `backend/requirements.txt` — Python dependencies
- `frontend/package.json` — frontend dependencies and start scripts
- `backend/.env` — environment variables (create this file locally)

## MongoDB (optional persistence)

The backend can persist data to MongoDB instead of (or in addition to) the current in-memory storage. `pymongo` is already listed in `backend/requirements.txt`.

Enable persistence by following one of the options below.

1. Local MongoDB (macOS, Homebrew)

```bash
# install (one-time)
brew tap mongodb/brew
brew install mongodb-community@6.0

# start the service
brew services start mongodb-community

# verify
mongo --eval 'db.runCommand({ ping: 1 })'
```

2. MongoDB Atlas (managed, cloud)

- Create a free cluster at https://www.mongodb.com/cloud/atlas
- Whitelist your IP, create a database user, and copy the connection string (URI).
- Replace the username, password and default DB name in the URI before using it.

3. Configure the backend

- In `backend/.env` (or create one), set:

```env
MONGO_URI=mongodb://localhost:27017/
DATABASE_NAME=moodstudy
```

- For Atlas use the provided `mongodb+srv://...` URI as `MONGO_URI` and set `DATABASE_NAME` to the desired database name.

4. Restart the backend

- `backend/database.py` attempts to connect on startup and will print connection status. If connected the app uses the `tasks`, `users`, and `mood_history` collections in the configured database.

Notes:

- If MongoDB is not reachable the application will print a warning and fall back to in-memory behaviour; data will not persist across restarts.
- To install Python dependencies in a fresh environment run `pip install -r backend/requirements.txt`.

## Common issues & troubleshooting

- If ports are in use, change the backend port in `server.py` or stop the conflicting service.
- If the frontend can't reach the backend, confirm the backend is running on port 5000 and the proxy in `frontend/package.json` is present.
- For OpenAI errors, double-check `OPENAI_API_KEY` in `backend/.env` and ensure network access.

## Development tips

- Use the included virtualenv (`backend/env`) to avoid installing system-wide packages.
- To run both servers concurrently, keep one terminal for `python server.py` and another for `npm start`.

---

If you want, I can:

- add a `.env.example` file,
- add a short script to run both backend and frontend concurrently (e.g., with `concurrently` or a small Makefile), or
- add instructions for enabling MongoDB persistence.

Let me know which of those you'd like next.
│ │ ├── TaskList.js

│ │ └── ScheduleView.js
