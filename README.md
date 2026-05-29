# Resume Intelligence Suite

AI-powered career platform: resume optimization, skill-gap analysis, document summarization, mock interviews, and RAG chatbot over your documents.

![Next.js](https://img.shields.io/badge/Next.js-16-black)
![FastAPI](https://img.shields.io/badge/FastAPI-Python-009688)
![MongoDB](https://img.shields.io/badge/MongoDB-Atlas-green)

## Features

| Feature | Description |
|---------|-------------|
| **Resume optimizer** | ATS scoring, strengths/improvements, optimized resume text (Groq LLM) |
| **Skill gap analyzer** | LangGraph workflow: extract skills, gap analysis, course recommendations |
| **Document summarizer** | Summarize PDFs or URLs (structured JSON output) |
| **Mock interview** | Text-based Q&A with session reports |
| **Career chatbot** | RAG over uploaded PDFs (FAISS + HuggingFace embeddings) |
| **Cold email** | N8N webhook integration from the app |
| **Job & hackathon alerts** | MongoDB-backed listings (sync scripts in `backend/scripts`) |

## Architecture

```text
Browser (localhost:3000)
        |
        v
   Next.js App Router  ----proxy---->  FastAPI microservices
        |                              - doc_summarizer     :8000
        |                              - resume_optimizer   :8080
        |                              - interview_service  :8081
        |                              - skill gap main     :8002
        |                              - chatbot            :8083
        v
   MongoDB (auth, resumes, alerts)
```

## Tech stack

- **Frontend:** Next.js 16, React 19, Tailwind CSS 4, Radix UI, Framer Motion
- **API layer:** Next.js Route Handlers (`app/api/*`)
- **AI services:** Python 3.10+, FastAPI, Uvicorn, LangChain, LangGraph, Groq
- **Database:** MongoDB
- **Optional:** Cloudinary (resume storage), N8N (cold mail)

## Prerequisites

- [Node.js](https://nodejs.org/) 18+
- [Python](https://www.python.org/) 3.10–3.12
- [MongoDB](https://www.mongodb.com/) (Atlas or local)
- [Groq API key](https://console.groq.com)

## Quick start

### 1. Clone and install

```bash
git clone https://github.com/Shashwat023/Resume-intelligence-suite.git
cd Resume-intelligence-suite

npm install

python -m venv venv
# Windows
venv\Scripts\activate
# macOS / Linux
source venv/bin/activate

pip install -r requirements.txt
python -m spacy download en_core_web_sm
```

### 2. Environment

```bash
cp .env.example .env
```

Edit `.env` with your keys (see [Environment variables](#environment-variables)).

### 3. Run (frontend + all Python services)

```bash
# Activate venv first, then:
npm run dev
```

Open **http://localhost:3000**

| Script | Purpose |
|--------|---------|
| `npm run dev` | Frontend + all backends |
| `npm run dev:frontend` | Next.js only |
| `npm run dev:python` | Python services only |
| `npm run health-check` | Windows health script |

### Windows one-liner

```powershell
.\venv\Scripts\activate
$env:Path = "$PWD\venv\Scripts;" + $env:Path
npm run dev
```

Or run `start.bat` after venv setup.

## Environment variables

| Variable | Required | Description |
|----------|----------|-------------|
| `GROQ_API_KEY` | Yes | Groq API for LLM features |
| `MONGODB_URI` | Yes | MongoDB connection string |
| `JWT_SECRET` | Yes | Auth token signing |
| `CLOUDINARY_URL` | No | Resume PDF hosting |
| `N8N_COLD_MAIL_URL` | No | Cold email webhook |
| `*_API_URL` | No | Override service URLs (defaults to localhost) |

Never commit `.env`. Use `.env.example` as a template.

## Service ports

| Service | Port | Module |
|---------|------|--------|
| Next.js | 3000 | `app/` |
| Document summarizer | 8000 | `py_files/doc_summarizer.py` |
| Resume optimizer | 8080 | `py_files/resume_optimizer.py` |
| Interview | 8081 | `py_files/interview_service.py` |
| Skill gap | 8002 | `py_files/SKILL_GAP_ANALYZER/main.py` |
| Chatbot (RAG) | 8083 | `py_files/chatbot.py` |

> **Note:** `py_files/INTERVIEW/main.py` is an optional voice/STT stack and is not started by `npm run dev`.

## Project structure

```text
app/                 Next.js pages and API routes
components/          UI components
lib/                 Auth, MongoDB, utilities
py_files/            FastAPI microservices
  SKILL_GAP_ANALYZER/
  INTERVIEW/         Optional advanced interview (voice)
  COLD_MAIL/         N8N test script
backend/             Mongoose models and sync scripts
public/              Static assets
requirements.txt     Python dependencies (single source)
```

## Production build

```bash
npm run build
npm start
```

Run Python services separately (e.g. with a process manager) and point `*_API_URL` env vars at their URLs.

## Troubleshooting

| Issue | Fix |
|-------|-----|
| `npm install` peer errors | `npm install --legacy-peer-deps` |
| Port in use | `netstat -ano \| findstr :3000` then `taskkill /PID <pid> /F` |
| `uvicorn` not found | Activate `venv`, `pip install -r requirements.txt` |
| Skill gap fails | `python -m spacy download en_core_web_sm` |
| Chatbot slow first run | Downloads `BAAI/bge-base-en-v1.5` embedding model |
| Groq errors | Check `GROQ_API_KEY` in root `.env` |

## Contributing

Pull requests are welcome. Please open an issue first for large changes.

## License

MIT — see [LICENSE](LICENSE).

## Acknowledgments

Built with Next.js, FastAPI, LangChain/LangGraph, and Groq.
