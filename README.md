An AI-powered journal prompt generator that creates personalized reflections, affirmations, and mindfulness exercises based on your mood and context.
<img width="577" height="593" alt="image" src="https://github.com/user-attachments/assets/398f5d1a-a87d-4e40-b337-070abf51d395" />

Built with:

🧠 FastAPI + OpenAI API (Backend)

⚛️ React + Vite + TypeScript (Frontend)

🎯 SQLite for history logging

💡 Tailored creative writing style controls (temperature, vibes, tone)

This app helps users reflect deeper and build emotional awareness through guided AI journaling.

✨ Features

✅ Enter mood, vibe, and context
✅ AI-generated affirmations & prompts
✅ LLM-only mode (no fallback unless configured)
✅ Prompt history with timestamps
✅ Frontend ↔ Backend health indicators
✅ Fast & modern dev stack

📂 Project Structure
📦 ai-journal-prompter
 ┣ 📁 journal-backend (FastAPI)
 ┣ 📁 journal-frontend (React/Vite)
 ┣ .gitignore
 ┗ README.md

🚀 Getting Started
1️⃣ Clone repo
git clone https://github.com/<yourusername>/ai-journal-prompter.git
cd ai-journal-prompter

2️⃣ Backend Setup (FastAPI)
cd journal-backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1   # Windows
pip install -r requirements.txt

Create .env in journal-backend/
OPENAI_API_KEY=sk-xxxx
OPENAI_MODEL=gpt-4o-mini


Run backend:

uvicorn main:app --reload --host 127.0.0.1 --port 8000


Backend should say:

Journal Prompter API v0.1.2
mode: llm ✅

3️⃣ Frontend Setup (Vite + React)
cd ../journal-frontend
npm install

Create .env.local in journal-frontend/
VITE_API_BASE=http://127.0.0.1:8000


Run frontend:

npm run dev


Visit app:

http://localhost:5173
