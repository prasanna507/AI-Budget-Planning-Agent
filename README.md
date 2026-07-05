# AI Budget Planning Agent

An intelligent web application that creates personalized monthly budgets using AI.

## Tech Stack
- **Backend**: Python 3.14 + FastAPI
- **Frontend**: React.js + Tailwind CSS
- **Database**: MySQL
- **AI**: Google Gemini API
- **Auth**: JWT (python-jose)
- **Deployment**: Backend → Render | Frontend → Vercel

## Project Structure
```
ai-budget-planner/
├── backend/
│   ├── app/
│   │   ├── api/          → Route handlers
│   │   ├── core/         → Config, security, JWT
│   │   ├── db/           → Database engine & session
│   │   ├── models/       → SQLAlchemy ORM models
│   │   ├── schemas/      → Pydantic request/response schemas
│   │   ├── services/     → Business logic
│   │   ├── ai/           → Gemini API integration
│   │   └── main.py       → FastAPI app entry point
│   ├── requirements.txt
│   ├── .env.example
│   └── alembic/          → DB migrations
├── frontend/             → React + Tailwind (Feature 7+)
└── docs/                 → API design, DB schema
```

## Getting Started
See /docs for setup guides.
