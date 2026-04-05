# Backend
cd fashion-inspiration-app/app/backend
cp .env.example .env       # add your OPENAI_API_KEY
source .venv/bin/activate
uvicorn main:app --reload --port 8000

# Frontend (new terminal)
cd fashion-inspiration-app/app/frontend
npm run dev                # → http://localhost:5173