# Detection Engineering Hub

A release management platform for detection engineering teams. Upload, version, diff, and publish detection rule packages (JSON, YARA, Sigma) with full audit trails, role-based access control, and Jira integration.

## Architecture

```
┌──────────────────┐     ┌──────────────────┐     ┌──────────────┐
│  Next.js Frontend│────▶│  FastAPI Backend  │────▶│  PostgreSQL  │
│  (port 3000)     │     │  (port 8000)      │     │  (port 5432) │
└──────────────────┘     └──────────────────┘     └──────────────┘
                         ┌──────────────────┐
┌──────────────────┐     │  Services:       │
│  Streamlit UI    │────▶│  • Parser        │
│  (port 8510)     │     │  • Diff Engine   │
└──────────────────┘     │  • Versioning    │
                         │  • Verification  │
                         │  • Jira (stub)   │
                         │  • Audit Logger  │
                         └──────────────────┘
```

**Two frontend options:**
- **Next.js** (`frontend/`) — Full React SPA with shadcn/ui, Tailwind, and TypeScript
- **Streamlit** (`frontend_streamlit/`) — Lightweight Python-based POC UI with enterprise-grade styling

## Key Features

- **Multi-format rule parsing** — JSON, YARA, and Sigma detection rules
- **Automatic versioning** — Semantic version proposals (minor bump for sprint releases, patch bump for hot fixes)
- **Diff engine** — Computes added/modified/removed rules against the latest published release
- **Commit message generation** — Suggested git commit messages and step-by-step manual git instructions
- **Publish confirmation** — User provides a commit hash; platform validates format and optionally verifies against git provider
- **Jira integration** — Creates Jira Epics (SEV-3 only) after confirmed publish (stub mode when unconfigured)
- **Audit logging** — Every action (prepare, confirm, publish) is recorded with actor, timestamp, and details
- **Role-based access control** — Viewer, Researcher, Manager, Release Manager, Admin roles with JWT auth
- **AI summary** — Template-based deterministic summaries from structured release data (no LLM dependency)

## Trust Boundary

The platform **never executes `git commit` or `git push`**. It generates text instructions that the user copies and runs manually. Commit hashes are submitted back to the platform for verification and audit.

---

## Running Locally (Step-by-Step)

### Prerequisites

- **Python 3.11+** (3.12 recommended)
- **pip** (Python package manager)
- **Node.js 18+** and **npm** (only if using the Next.js frontend)
- **Git**

### Option A: Quick Start with the POC Script (Recommended)

This launches the FastAPI backend + Streamlit frontend using SQLite (no database setup needed).

```bash
# 1. Clone the repository
git clone https://github.com/cybereason-labs/itamar-h.git
cd itamar-h
git checkout Detection-Engineering-HUB

# 2. Create a virtual environment (recommended)
python -m venv venv
source venv/bin/activate        # Linux / macOS
# venv\Scripts\activate         # Windows

# 3. Install all dependencies (backend + Streamlit frontend)
pip install -r requirements.txt

# 4. Seed the demo database (creates backend/poc.db with sample data)
cd backend
python seed.py
cd ..

# 5. Launch both servers
chmod +x run-poc.sh
./run-poc.sh
```

Once running, open your browser:

| Service         | URL                          | Description                      |
|----------------|------------------------------|----------------------------------|
| **Frontend UI** | http://localhost:8501        | Streamlit detection release console |
| **Backend API** | http://localhost:7000        | FastAPI REST API                  |
| **API Docs**    | http://localhost:7000/docs   | Interactive Swagger documentation |

Press `Ctrl+C` to stop both servers.

### Option B: Run Backend and Streamlit Separately

If you prefer to run services in separate terminals:

**Terminal 1 — Backend:**
```bash
source venv/bin/activate
cd backend
pip install -r requirements.txt
python seed.py                    # First time only
uvicorn app.main:app --port 7000 --reload
```

**Terminal 2 — Streamlit Frontend:**
```bash
source venv/bin/activate
cd frontend_streamlit
streamlit run app.py --server.port 8501 --server.headless true
```

### Option C: Next.js Frontend + Backend (Full Stack)

For the full React-based UI instead of Streamlit:

**Terminal 1 — Backend:**
```bash
source venv/bin/activate
cd backend
uvicorn app.main:app --port 8000 --reload
```

**Terminal 2 — Next.js Frontend:**
```bash
cd frontend
npm install
cp .env.local.example .env.local  # Sets NEXT_PUBLIC_API_URL=http://localhost:8000
npm run dev
```

Then open http://localhost:3000.

### Option D: Docker Compose (PostgreSQL)

Runs the full stack with PostgreSQL — no local Python/Node install needed.

```bash
docker-compose up --build
```

| Service      | URL                    |
|-------------|------------------------|
| Frontend    | http://localhost:3000   |
| Backend API | http://localhost:8000   |
| PostgreSQL  | localhost:5432          |

### Demo Credentials

| Username     | Password        | Role       | Permissions                       |
|-------------|-----------------|------------|-----------------------------------|
| `admin`     | `admin123`      | Admin      | Full access                       |
| `researcher`| `researcher123` | Researcher | Prepare releases, confirm publish |
| `viewer`    | `viewer123`     | Viewer     | Read-only                         |

### Sample Rule Files for Upload

Test the full workflow by uploading these from the `demo/` directory:
- `demo/sample_rules.json` — 3 JSON detection rules (registry modification, encoded PowerShell, scheduled tasks)
- `demo/sample_rules.yar` — 2 YARA rules (Cobalt Strike beacon, suspicious macro)

---

## Project Structure

```
├── backend/
│   ├── app/
│   │   ├── api/routes/         # FastAPI route handlers
│   │   │   ├── auth.py         # Login/token endpoints
│   │   │   ├── releases.py     # Prepare, list, confirm publish
│   │   │   ├── upload.py       # File parsing endpoints
│   │   │   ├── compare.py      # Release-to-release diff
│   │   │   ├── history.py      # Release history
│   │   │   ├── admin.py        # Admin operations
│   │   │   └── health.py       # Health check
│   │   ├── core/
│   │   │   ├── auth.py         # JWT dependencies (get_current_user, require_role)
│   │   │   ├── config.py       # Settings from environment
│   │   │   └── database.py     # SQLAlchemy engine/session
│   │   ├── models/
│   │   │   └── models.py       # SQLAlchemy ORM models
│   │   ├── schemas/
│   │   │   └── schemas.py      # Pydantic request/response schemas
│   │   ├── services/
│   │   │   ├── ai_summary.py   # Deterministic release summaries
│   │   │   ├── audit.py        # Audit log entries
│   │   │   ├── auth.py         # JWT + bcrypt auth service
│   │   │   ├── commit.py       # Commit message & git instruction generation
│   │   │   ├── diff.py         # Rule diff computation
│   │   │   ├── jira.py         # Jira Epic creation (stub)
│   │   │   ├── parser.py       # JSON/YARA/Sigma file parsing
│   │   │   ├── verification.py # Commit hash verification
│   │   │   └── version.py      # Semantic version proposal
│   │   └── main.py             # FastAPI app entry point
│   ├── alembic/                # Database migrations
│   ├── tests/                  # Pytest test suite
│   ├── seed.py                 # Demo data seeder
│   ├── requirements.txt        # Python dependencies
│   ├── Dockerfile
│   └── .env.example
├── frontend/                   # Next.js 14 + TypeScript + Tailwind + shadcn/ui
│   ├── src/
│   │   ├── app/                # App Router pages
│   │   ├── components/         # React components
│   │   ├── lib/                # API client, auth context, utilities
│   │   └── types/              # TypeScript interfaces
│   ├── package.json
│   └── Dockerfile
├── frontend_streamlit/         # Streamlit POC frontend
│   └── app.py
├── demo/                       # Sample detection rule files
│   ├── sample_rules.json
│   └── sample_rules.yar
├── requirements.txt            # Root-level deps (backend + Streamlit + tests)
├── docker-compose.yml          # Full-stack Docker setup
├── run-poc.sh                  # Local POC launcher (SQLite)
└── .gitignore
```

## API Endpoints

| Method | Path | Description |
|--------|------|-------------|
| `POST` | `/api/auth/login` | Authenticate and receive JWT |
| `POST` | `/api/upload/parse` | Parse a single rule file |
| `POST` | `/api/upload/parse-multiple` | Parse multiple rule files |
| `POST` | `/api/releases/prepare` | Prepare a new release (parse + diff + version) |
| `GET`  | `/api/releases/` | List releases |
| `GET`  | `/api/releases/{id}` | Get release details |
| `POST` | `/api/releases/{id}/confirm` | Submit commit hash to confirm publish |
| `GET`  | `/api/releases/{id}/commit-message` | Get suggested commit message |
| `GET`  | `/api/releases/{id}/git-instructions` | Get manual git instructions |
| `GET`  | `/api/compare/{a}/{b}` | Compare two releases |
| `GET`  | `/api/history/` | Release history with audit trail |
| `GET`  | `/api/admin/engines` | List/manage detection engines |
| `GET`  | `/health` | Health check |

## Environment Variables

Copy `.env.example` files and configure:

```bash
# Backend
DATABASE_URL=postgresql://postgres:postgres@localhost:5432/detection_hub
JIRA_BASE_URL=https://your-org.atlassian.net
JIRA_API_TOKEN=          # Leave empty for stub mode
JIRA_USER_EMAIL=
JIRA_PROJECT_KEY=DET
GIT_VERIFY_ENABLED=false
JWT_SECRET_KEY=change-me-in-production-use-a-real-secret

# Frontend (Next.js)
NEXT_PUBLIC_API_URL=http://localhost:8000
```

## Testing

```bash
cd backend
pytest -v
```

The test suite covers parser logic, version proposals, commit message generation, verification flows, auth, and API endpoints.

## Release Workflow

1. **Upload** — Researcher uploads detection rule files (JSON/YARA/Sigma)
2. **Parse & Diff** — Platform extracts rules, computes diff against latest release
3. **Review** — Researcher reviews changes, AI summary, and proposed version
4. **Prepare** — Release is created in `pending_publish` state with suggested commit message
5. **Manual Commit** — User runs the generated git commands in their terminal
6. **Confirm** — User pastes the commit hash back into the platform
7. **Verify** — Platform validates hash format (and optionally checks git provider)
8. **Publish** — Release moves to `published`, Jira Epic is created, audit trail recorded

## License

Internal use — Cybereason Labs.
