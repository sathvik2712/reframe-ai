# Reframe.ai

An AI-driven UI personalisation layer that sits on top of any webapp via a single JavaScript SDK injection.

## What's Built

### Stream 1 — Novu Store
Full e-commerce webapp built with FastAPI + SQLite + Vanilla JS.
- 12 products across 4 categories (Home, Kitchen, Lifestyle, Stationery)
- Real backend API — cart, orders, sessions, analytics
- Rich behaviour tracking (scroll, dwell, clicks, search, filters)

### Stream 2 — Agent Simulation Engine
Synthetic user agents that autonomously browse the store.
- Each agent has a unique 7-dimension behaviour vector
- Powered by Ollama (Mistral 7B) running locally — zero API cost
- Generates realistic browser events per persona

### Stream 3 — Reframe SDK
Single JavaScript file injectable via script tag.
- Scores behaviour vector in real time
- Infers user persona (6 personas)
- Applies CSS UI variants per persona
- Floating debug pill showing live detection

### Stream 4 — Analytics Dashboard
Real-time dashboard at `/dashboard`.
- Live session viewer with conversion status
- Conversion rates per persona
- Drop-off heatmap by page
- Behaviour vector averages

## The 6 Personas
| Persona | Key Traits |
|---------|-----------|
| Browser | High visual preference, exploratory |
| Researcher | High information need, trust requirement |
| Impulse Buyer | High decision speed, low price sensitivity |
| Deal Hunter | High price sensitivity |
| Loyalist | High session depth, return visitor |
| Gift Buyer | High trust requirement |

## Setup

### Requirements
- Python 3.10+
- Ollama with Mistral 7B (for agent simulation only)

### Install
```bash
cd novu-store
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python seed.py
uvicorn main:app --reload --port 8000
```

### URLs
- Store: http://localhost:8000
- Dashboard: http://localhost:8000/dashboard
- API Docs: http://localhost:8000/docs

### Run Agent Simulation
```bash
cd float-simulation
python runner.py
```

## Tech Stack
- Backend: Python, FastAPI, SQLAlchemy, SQLite
- Frontend: HTML, CSS, Vanilla JS
- AI: Ollama (Mistral 7B) — local, no API costs
- SDK: Vanilla JS, injected via script tag