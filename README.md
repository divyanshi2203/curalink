# CuraLink – AI Medical Research Assistant

> A full-stack, split-screen AI research workspace that retrieves peer-reviewed publications and clinical trials from OpenAlex, PubMed, and ClinicalTrials.gov, then synthesises evidence-grounded answers using a local open-source LLM (Ollama).

---

## Table of Contents

1. [Overview](#overview)
2. [Architecture](#architecture)
3. [Tech Stack](#tech-stack)
4. [Prerequisites](#prerequisites)
5. [Local Development](#local-development)
   - [1 · Clone the repo](#1-clone-the-repo)
   - [2 · Set up MongoDB](#2-set-up-mongodb)
   - [3 · Set up Ollama](#3-set-up-ollama)
   - [4 · Configure the backend](#4-configure-the-backend)
   - [5 · Run the backend](#5-run-the-backend)
   - [6 · Run the frontend](#6-run-the-frontend)
6. [Environment Variables Reference](#environment-variables-reference)
7. [API Reference](#api-reference)
8. [Deployment](#deployment)
   - [Frontend → Vercel](#frontend--vercel)
   - [Backend → Render](#backend--render)
   - [Database → MongoDB Atlas](#database--mongodb-atlas)
9. [Project Structure](#project-structure)
10. [Design Decisions](#design-decisions)
11. [Roadmap](#roadmap)

---

## Overview

CuraLink is not a simple chatbot. It is a **split-screen research workspace** with an AI assistant attached:

- **Left panel** — conversational interface, structured query fields, session history, live retrieval status.
- **Right panel** — landing page before search; structured results view (Summary, Publications, Clinical Trials, Sources) after search.

Every answer is backed by real sources. The LLM only synthesises; retrieval, filtering, and ranking are all handled by deterministic backend logic.

---

## Architecture

```
Browser (React)
    │
    │  POST /chat / GET /session
    ▼
FastAPI Backend
    ├── Query Normalizer (rule-based expansion)
    ├── Retrieval (async parallel)
    │     ├── OpenAlex API
    │     ├── PubMed E-utilities
    │     └── ClinicalTrials.gov v2 API
    ├── Pipeline
    │     ├── Normalizer   (common schema)
    │     ├── Deduplicator (URL + fuzzy title)
    │     ├── Filter       (quality + relevance)
    │     └── Ranker       (weighted scoring)
    ├── LLM Synthesizer (Ollama – local open-source model)
    └── Session Service (MongoDB via Motor)
```

**Data flow per request:**
1. Receive request → 2. Load session context → 3. Expand queries → 4-6. Parallel fetch → 7. Normalise → 8. Deduplicate → 9. Filter → 10. Rank → 11. LLM synthesis → 12. Persist session → 13. Return structured response

---

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Frontend | React 18 + Vite, Tailwind CSS |
| Backend | FastAPI + Uvicorn |
| Database | MongoDB (Motor async driver) |
| LLM | Ollama (llama3.2 / mistral / gemma2) |
| Publications | OpenAlex API, PubMed E-utilities |
| Trials | ClinicalTrials.gov API v2 |
| Frontend deploy | Vercel |
| Backend deploy | Render |
| DB (prod) | MongoDB Atlas |

---

## Prerequisites

Make sure you have the following installed locally:

- **Node.js** ≥ 18.x and **npm** ≥ 9.x
- **Python** ≥ 3.11
- **MongoDB** running locally **or** a MongoDB Atlas cluster URI
- **Ollama** installed and running — https://ollama.com/download
- **Git**

---

## Local Development

### 1 · Clone the repo

```bash
git clone https://github.com/your-username/curalink.git
cd curalink
```

---

### 2 · Set up MongoDB

**Option A – Local MongoDB**

Install MongoDB Community Edition: https://www.mongodb.com/docs/manual/installation/

Then start it:
```bash
mongod --dbpath ~/data/db
```

Your URI will be: `mongodb://localhost:27017`

**Option B – MongoDB Atlas (recommended for production)**

1. Create a free cluster at https://cloud.mongodb.com
2. Create a database user and whitelist your IP
3. Copy the connection string (it looks like `mongodb+srv://...`)

---

### 3 · Set up Ollama

Install Ollama from https://ollama.com/download, then pull a model:

```bash
# Recommended – fast and capable
ollama pull llama3.2

# Alternatives (better quality, slower)
ollama pull mistral
ollama pull gemma2
```

Verify it's running:
```bash
ollama serve    # starts the server on http://localhost:11434
```

> **Note:** On macOS and Windows, Ollama runs automatically after installation. On Linux, run `ollama serve` in a terminal.

---

### 4 · Configure the backend

```bash
cd backend
cp .env.example .env
```

Edit `.env` with your values:

```env
MONGODB_URI=mongodb://localhost:27017
MONGODB_DB=curalink

OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama3.2

PUBMED_API_KEY=           # optional but recommended (free at ncbi.nlm.nih.gov/account)
OPENALEX_EMAIL=you@email.com

FRONTEND_ORIGIN=http://localhost:3000
```

---

### 5 · Run the backend

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Start the development server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

The API will be available at: **http://localhost:8000**

Swagger docs: **http://localhost:8000/docs**

Health check: **http://localhost:8000/health**

---

### 6 · Run the frontend

Open a new terminal:

```bash
cd frontend

# Install dependencies
npm install

# Start development server (proxies /api → localhost:8000 automatically)
npm run dev
```

The app will be available at: **http://localhost:3000**

> The Vite dev server is pre-configured to proxy all `/api/*` requests to `http://localhost:8000`, so you don't need to configure CORS during local development.

---

## Environment Variables Reference

### Backend (`backend/.env`)

| Variable | Required | Default | Description |
|----------|----------|---------|-------------|
| `MONGODB_URI` | ✅ | `mongodb://localhost:27017` | MongoDB connection string |
| `MONGODB_DB` | ✅ | `curalink` | Database name |
| `OLLAMA_BASE_URL` | ✅ | `http://localhost:11434` | Ollama server URL |
| `OLLAMA_MODEL` | ✅ | `llama3.2` | Model name to use for synthesis |
| `PUBMED_API_KEY` | ⬜ | _(empty)_ | Free key for higher PubMed rate limits |
| `OPENALEX_EMAIL` | ⬜ | `research@curalink.app` | Email for OpenAlex polite pool |
| `FRONTEND_ORIGIN` | ✅ | `http://localhost:3000` | Allowed CORS origin |
| `TOP_N_RESULTS` | ⬜ | `8` | Max publications shown per response |
| `MAX_RETRIEVAL_PER_SOURCE` | ⬜ | `100` | Candidate pool per API source |
| `LOG_LEVEL` | ⬜ | `info` | Logging level |

### Frontend (`frontend/.env.local`)

| Variable | Required | Description |
|----------|----------|-------------|
| `VITE_API_URL` | ⬜ | Backend base URL. Leave empty for local dev (uses Vite proxy). Set for production. |

---

## API Reference

### `POST /chat`

Main research pipeline endpoint.

**Request body:**
```json
{
  "session_id":  "uuid-string",
  "message":     "Latest treatment for lung cancer",
  "disease":     "Lung cancer",
  "location":    "Toronto, Canada",
  "query":       "treatment options 2024",
  "is_followup": false
}
```

**Response:**
```json
{
  "session_id": "uuid-string",
  "answer": "Based on the retrieved evidence...",
  "structured_response": {
    "condition_overview": "Lung cancer is...",
    "research_insights": "**Key findings:**...",
    "key_takeaway": "Recent studies suggest..."
  },
  "publications": [ { "title": "...", "authors": [...], "year": 2024, ... } ],
  "trials": [ { "title": "...", "status": "Recruiting", ... } ],
  "sources": [ { "title": "...", "url": "...", "snippet": "..." } ],
  "context": { "disease": "Lung cancer", "location": "Toronto, Canada" }
}
```

### `GET /session/{session_id}`

Restore a prior session's conversation and context.

### `GET /health`

Returns `{ "status": "ok" }`.

---

## Deployment

### Frontend → Vercel

1. Push the repo to GitHub.

2. Go to https://vercel.com → **New Project** → import your repo.

3. Set the **Root Directory** to `frontend`.

4. Vercel auto-detects Vite. Build settings:
   - **Build Command:** `npm run build`
   - **Output Directory:** `dist`

5. Add an **Environment Variable** in the Vercel dashboard:
   ```
   VITE_API_URL = https://your-curalink-backend.onrender.com
   ```

6. Update `frontend/vercel.json` — replace the destination URL with your actual Render URL:
   ```json
   "destination": "https://your-curalink-backend.onrender.com/:path*"
   ```

7. Click **Deploy**. Your frontend URL will be something like `https://curalink.vercel.app`.

8. Back in the Vercel dashboard, add your custom domain if desired.

---

### Backend → Render

Render is a simple, reliable cloud platform with a free tier that works well for FastAPI apps.

1. Go to https://render.com → **New** → **Web Service**.

2. Connect your GitHub repo, set **Root Directory** to `backend`.

3. Render auto-detects the `render.yaml` config. Set:
   - **Environment:** Python
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `uvicorn app.main:app --host 0.0.0.0 --port $PORT`

4. Add the following **Environment Variables** in the Render dashboard:

   | Key | Value |
   |-----|-------|
   | `MONGODB_URI` | Your Atlas connection string |
   | `MONGODB_DB` | `curalink` |
   | `OLLAMA_BASE_URL` | URL of your Ollama server (see note below) |
   | `OLLAMA_MODEL` | `llama3.2` |
   | `PUBMED_API_KEY` | Your NCBI key |
   | `OPENALEX_EMAIL` | Your email |
   | `FRONTEND_ORIGIN` | `https://your-curalink.vercel.app` |

5. Click **Create Web Service**. Render will build and deploy. Your backend URL will be something like `https://curalink-backend.onrender.com`.

> **Ollama on Render (free tier):**
> Render's free tier does not support GPU. For production LLM inference you have two options:
> - **Option A (Recommended for hackathon):** Run Ollama on your own machine / VPS and expose it via a tunnel like [Ngrok](https://ngrok.com) or [Cloudflare Tunnel](https://developers.cloudflare.com/cloudflare-one/connections/connect-networks/). Set `OLLAMA_BASE_URL` to that public URL.
> - **Option B:** Use a cloud GPU provider like [RunPod](https://runpod.io) or [Modal](https://modal.com) to host the Ollama server. Both have free credits.
> - **Option C:** The backend has a built-in fallback that returns template-based responses when Ollama is unreachable — so the app still works without the LLM.

---

### Database → MongoDB Atlas

1. Sign up at https://cloud.mongodb.com (free M0 cluster).
2. Create a cluster → **Connect** → choose **Drivers** → copy the URI.
3. Replace `<password>` and `<username>` in the URI.
4. Whitelist `0.0.0.0/0` (all IPs) for Render compatibility, or whitelist Render's static IPs.
5. Paste the URI into Render's `MONGODB_URI` environment variable.

---

## Project Structure

```
curalink/
├── .gitignore
├── README.md
│
├── frontend/                        # React + Vite application
│   ├── index.html
│   ├── package.json
│   ├── vite.config.js               # Dev proxy: /api → localhost:8000
│   ├── tailwind.config.js
│   ├── vercel.json                  # Production API rewrite rules
│   ├── .env.example
│   └── src/
│       ├── main.jsx                 # React entry point
│       ├── App.jsx                  # Split-screen layout root
│       ├── styles/index.css         # Tailwind + custom styles
│       ├── hooks/
│       │   └── useChat.js           # All chat state + API calls
│       ├── services/
│       │   └── api.js               # Axios API client
│       └── components/
│           ├── LeftPanel/
│           │   ├── LeftPanel.jsx    # Left panel container
│           │   ├── SearchForm.jsx   # Structured + natural query input
│           │   ├── ChatInterface.jsx # Message list
│           │   └── ChatMessage.jsx  # Individual message bubble
│           ├── RightPanel/
│           │   ├── RightPanel.jsx   # Right panel router (landing vs results)
│           │   ├── LandingPanel.jsx # Initial state: hero + features + prompts
│           │   ├── ResultsPanel.jsx # Tabbed results view
│           │   ├── PublicationCard.jsx
│           │   └── TrialCard.jsx
│           └── shared/
│               └── LoadingDots.jsx
│
└── backend/                         # FastAPI application
    ├── requirements.txt
    ├── Procfile                     # For platforms that use Procfile
    ├── render.yaml                  # Render deployment config
    ├── .env.example
    └── app/
        ├── __init__.py
        ├── main.py                  # FastAPI app + CORS + lifespan
        ├── config.py                # Pydantic settings (reads .env)
        ├── db.py                    # Motor MongoDB client
        ├── models/
        │   ├── request_models.py    # ChatRequest, NormalizedRequest
        │   └── response_models.py   # ChatResponse, PublicationOut, etc.
        ├── routers/
        │   ├── chat.py              # POST /chat – full pipeline
        │   └── session.py           # GET /session/{id}
        └── services/
            ├── query_service.py     # Rule-based query expansion
            ├── session_service.py   # MongoDB session CRUD
            ├── retrieval/
            │   ├── openalex.py      # OpenAlex API client
            │   ├── pubmed.py        # PubMed E-utilities client
            │   └── clinical_trials.py # ClinicalTrials.gov v2 client
            ├── pipeline/
            │   ├── normalizer.py    # Schema normalisation
            │   ├── deduplicator.py  # URL + fuzzy title dedup
            │   ├── filter.py        # Quality + relevance filtering
            │   └── ranker.py        # Weighted scoring
            └── llm/
                └── synthesizer.py   # Ollama synthesis + fallback
```

---

## Design Decisions

**Why split-screen instead of chat-only?**
Publications and clinical trials deserve dedicated space. A chat bubble layout would hide the evidence. The right panel keeps research visible while the user continues the conversation.

**Why backend-first retrieval instead of LLM function calling?**
Deterministic backend logic is faster, cheaper, and more debuggable. The LLM only touches clean, ranked evidence — making hallucination much less likely.

**Why Ollama instead of an API-based LLM?**
The project specification requires open-source or local models only. Ollama makes this trivial to set up and swap models.

**Why Render instead of Railway?**
Render has a clean UI, good free tier, native `render.yaml` config, and solid Python/uvicorn support.

**Why Motor (async MongoDB) instead of PyMongo?**
FastAPI is async-first. Motor avoids blocking the event loop during DB operations, which matters when you're also doing parallel HTTP requests to 3 external APIs.

---

## Roadmap

- [ ] Add streaming LLM responses (SSE)
- [ ] Add `POST /retrieve` and `POST /rank` debug endpoints
- [ ] Add citation-style export (BibTeX / APA)
- [ ] Add result caching with TTL to reduce API load
- [ ] Add user accounts + saved sessions
- [ ] Add optional HuggingFace Inference API backend as alternative to Ollama
- [ ] Add vector similarity re-ranking (optional, post-v1)
