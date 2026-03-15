# Detection Engineering Hub

A release management and intelligence platform for detection engineering teams. Upload, version, diff, and publish detection rule packages (JSON, YARA, Sigma) with full audit trails, role-based access control, advanced analytics, rule syntax validation, VirusTotal Retrohunt integration, and Confluence knowledge base connectivity.

## Architecture

```
┌──────────────────┐     ┌─────────────────────────────────────┐     ┌──────────────┐
│  Next.js Frontend│────▶│           FastAPI Backend            │────▶│  PostgreSQL  │
│  (port 3000)     │     │           (port 8000)                │     │  (port 5432) │
└──────────────────┘     │                                     │     └──────────────┘
                         │  Services:                          │
┌──────────────────┐     │  • Parser (JSON/YARA/Sigma)         │
│  Streamlit UI    │────▶│  • Diff Engine                      │
│  (port 9510)     │     │  • Versioning                       │
└──────────────────┘     │  • YARA/Sigma Validator             │
                         │  • Statistics Aggregator            │
                         │  • VirusTotal Retrohunt             │
                         │  • Confluence Integration           │
                         │  • Jira (stub/live)                 │
                         │  • Audit Logger                     │
                         └─────────────────────────────────────┘
```

**Two frontend options:**
- **Next.js** (`frontend/`) — Full React SPA with shadcn/ui, Tailwind, and TypeScript
- **Streamlit** (`frontend_streamlit/`) — Lightweight Python-based UI with enterprise-grade styling (primary interface)

---

## Key Features

### Core Release Management
- **Multi-format rule parsing** — JSON, YARA, and Sigma detection rules
- **Automatic versioning** — Semantic version proposals (minor bump for sprint releases, patch bump for hot fixes)
- **Diff engine** — Computes added/modified/removed rules against the latest published release
- **Commit message generation** — Suggested git commit messages and step-by-step manual git instructions
- **Publish confirmation** — User provides a commit hash; platform validates format and optionally verifies against git provider
- **Jira integration** — Creates Jira Epics (SEV-3 only) after confirmed publish (stub mode when unconfigured)
- **Audit logging** — Every action (prepare, confirm, publish) is recorded with actor, timestamp, and details

### Intelligence & Analytics
- **Statistics Dashboard** — Plotly-powered charts showing rules published over time, by format, by release type, status distribution, and top contributors
- **Syntax Validator** — Paste any YARA or Sigma rule and receive instant, field-level feedback with strict validation of all required fields, UUID format, MITRE ATT&CK tags, logsource requirements, and more
- **VirusTotal Retrohunt** — Submit YARA rules for VirusTotal retrohunt jobs, track job status, and view parsed match results (file name, SHA256, tags, detection ratio, date). Supports manual API key entry per session
- **Knowledge Base** — Confluence integration to search and browse internal procedures, training materials, sensor docs, and runbooks directly from the hub. Credentials configurable via UI

### Access Control
- **Role-based access control** — Six roles: Viewer, Researcher, Manager, Release Manager, TAM, Admin
- **TAM role** — Restricted access: Statistics, History, and Knowledge Base only — no access to intellectual property (engines, git instructions, rule internals)
- **JWT authentication** — 8-hour tokens, bcrypt passwords

---

## Trust Boundary

The platform **never executes `git commit` or `git push`**. It generates text instructions that the user copies and runs manually. Commit hashes are submitted back to the platform for verification and audit.

---

## Running Locally (Step-by-Step)

### Prerequisites

- **Python 3.11+** (3.12 recommended)
- **pip**
- **Node.js 18+** and **npm** (only if using the Next.js frontend)
- **Docker & Docker Compose v2** (for the full PostgreSQL stack)
- **Git**

### Option A: Quick Start with the POC Script (SQLite — Recommended for dev)

Launches FastAPI backend + Streamlit frontend using SQLite (no database setup needed).

```bash
# 1. Clone the repository
git clone https://github.com/cybereason-labs/itamar-h.git
cd itamar-h
git checkout Detection-Engineering-HUB

# 2. Create a virtual environment
python -m venv venv
source venv/bin/activate        # Linux / macOS
# venv\Scripts\activate         # Windows

# 3. Install all dependencies
pip install -r requirements.txt

# 4. Seed the demo database (creates backend/poc.db with sample data and demo users)
cd backend
python seed.py
cd ..

# 5. Launch both servers
chmod +x run-poc.sh
./run-poc.sh
```

Once running:

| Service          | URL                          | Description                          |
|-----------------|------------------------------|--------------------------------------|
| **Streamlit UI** | http://localhost:9510        | Primary detection engineering console |
| **Backend API**  | http://localhost:8000        | FastAPI REST API                      |
| **API Docs**     | http://localhost:8000/docs   | Interactive Swagger documentation     |

Press `Ctrl+C` to stop both servers.

### Option B: Run Backend and Streamlit Separately

**Terminal 1 — Backend:**
```bash
source venv/bin/activate
cd backend
python seed.py                    # First time only
uvicorn app.main:app --port 8000 --reload
```

**Terminal 2 — Streamlit Frontend:**
```bash
source venv/bin/activate
cd frontend_streamlit
streamlit run app.py --server.port 9510 --server.headless true
```

### Option C: Docker Compose (PostgreSQL — Production-like)

Runs the full stack with PostgreSQL — no local Python/Node install needed.

```bash
docker compose up --build
```

| Service      | URL                    |
|-------------|------------------------|
| Streamlit UI | http://localhost:9510  |
| Backend API  | http://localhost:8000  |
| Next.js UI   | http://localhost:3000  |
| PostgreSQL   | localhost:5432         |

### Option D: Next.js Frontend

For the full React-based UI:

**Terminal 1 — Backend:**
```bash
source venv/bin/activate
cd backend
uvicorn app.main:app --port 8000 --reload
```

**Terminal 2 — Next.js:**
```bash
cd frontend
npm install
npm run dev
```

Then open http://localhost:3000.

---

## Demo Credentials

| Username       | Password          | Role             | Permissions                                               |
|---------------|-------------------|------------------|-----------------------------------------------------------|
| `admin`       | `admin123`        | Admin            | Full access                                               |
| `researcher`  | `researcher123`   | Researcher       | Full access incl. engines, git instructions, releases     |
| `manager`     | `manager123`      | Manager          | Manage releases, view all                                 |
| `release_mgr` | `releasemgr123`   | Release Manager  | Prepare and publish releases                              |
| `tam`         | `tam123`          | TAM              | Statistics, History, Knowledge Base only                  |
| `viewer`      | `viewer123`       | Viewer           | Read-only                                                 |

---

## Syntax Validation Reference

The **Syntax Validation** tab enforces strict field requirements for both rule types.

### YARA — Required Meta Fields

| Field | Validation |
|-------|-----------|
| `id` | UUID v4 format |
| `score` | Integer 0–100 |
| `author` | Non-empty string |
| `tags` | Non-empty string |
| `stability` | One of: `verified`, `experimental`, `stable`, `deprecated`, `test` |
| `description` | Non-empty string |
| `date` or `creation_date` | YYYY-MM-DD or DD/MM/YYYY |
| `mitre_tags` or `mitre` | MITRE ATT&CK format (e.g. `t1059.001`) |

Recommended (warnings): `classification`

### Sigma — Required Fields

| Field | Validation |
|-------|-----------|
| `title` | Non-empty string |
| `id` | UUID v4 format |
| `author` | Non-empty string |
| `description` | Non-empty string |
| `date` | Date format |
| `logsource.category` | Non-empty string (required) |
| `logsource.product` | Non-empty string (required) |
| `detection` | Must contain `selection*` key(s) + `condition` |
| `level` | One of: `informational`, `low`, `medium`, `high`, `critical` |

Optional: `tags` (must match `attack.tNNNN` / `attack.taNNNN`), `actions` (each item must have a `mode` key)

---

## VirusTotal Retrohunt

1. Enter your VT API v3 key in the **VT API Key** section (stored in session only — never persisted)
2. Paste a YARA rule in the **Submit Retrohunt** tab
3. Select corpus and submit — job is tracked in the **My Jobs** tab
4. Click a completed job to view matches parsed into a clean table: file name, SHA256, tags, detection ratio, date

---

## Confluence Knowledge Base

Configure via the **Knowledge Base** tab → **Atlassian / Confluence Connection** expander:

| Setting | Env Variable | Description |
|---------|-------------|-------------|
| Base URL | `CONFLUENCE_BASE_URL` | e.g. `https://yourorg.atlassian.net` |
| API Token | `CONFLUENCE_API_TOKEN` | Generate at id.atlassian.com → Security → API tokens |
| User Email | `CONFLUENCE_USER_EMAIL` | Your Atlassian account email |

Credentials can also be set directly in `backend/.env`. The UI saves them to `.env` and reloads without a restart.

---

## Project Structure

```
├── backend/
│   ├── app/
│   │   ├── api/routes/
│   │   │   ├── auth.py           # Login/token endpoints
│   │   │   ├── releases.py       # Prepare, list, confirm publish (TAM-filtered)
│   │   │   ├── upload.py         # File parsing endpoints
│   │   │   ├── compare.py        # Release-to-release diff
│   │   │   ├── history.py        # Release history
│   │   │   ├── admin.py          # Admin operations
│   │   │   ├── statistics.py     # Analytics API (NEW)
│   │   │   ├── confluence.py     # Confluence search/pages/credentials (NEW)
│   │   │   ├── validation.py     # YARA/Sigma syntax validation (NEW)
│   │   │   ├── virustotal.py     # Retrohunt submission and results (NEW)
│   │   │   └── health.py
│   │   ├── core/
│   │   │   ├── auth.py           # JWT deps (get_current_user, require_role)
│   │   │   ├── config.py         # Settings (incl. Confluence, VT, Jira)
│   │   │   └── database.py
│   │   ├── models/models.py      # ORM models incl. TAM UserRole
│   │   ├── schemas/schemas.py    # Pydantic schemas incl. ReleaseOutTAM
│   │   └── services/
│   │       ├── ai_summary.py
│   │       ├── audit.py
│   │       ├── auth.py
│   │       ├── commit.py
│   │       ├── confluence.py     # Confluence REST API client (NEW)
│   │       ├── diff.py
│   │       ├── jira.py
│   │       ├── parser.py
│   │       ├── rule_validator.py # Strict YARA + Sigma validator (NEW)
│   │       ├── statistics.py     # Analytics data aggregation (NEW)
│   │       ├── verification.py
│   │       ├── version.py
│   │       └── virustotal.py     # VT API v3 retrohunt client (NEW)
│   ├── alembic/                  # DB migrations (incl. TAM role)
│   ├── tests/
│   ├── seed.py                   # Demo data + TAM user
│   ├── requirements.txt
│   ├── Dockerfile
│   └── .env.example
├── frontend/                     # Next.js 14 + TypeScript + Tailwind
│   └── src/app/
│       ├── statistics/           # Statistics page (NEW)
│       ├── confluence/           # Knowledge Base page (NEW)
│       ├── validation/           # Syntax validation page (NEW)
│       └── virustotal/           # VT Retrohunt page with API key input (NEW)
├── frontend_streamlit/
│   └── app.py                    # All features, Plotly charts, SVG icons, TAM RBAC
├── demo/
│   ├── sample_rules.json
│   └── sample_rules.yar
├── requirements.txt              # Root-level: backend + Streamlit + Plotly + tests
├── docker-compose.yml
├── run-poc.sh
└── .gitignore
```

---

## API Endpoints

| Method | Path | Auth | Description |
|--------|------|------|-------------|
| `POST` | `/api/auth/login` | — | Authenticate, receive JWT |
| `POST` | `/api/upload/parse` | ✓ | Parse a single rule file |
| `POST` | `/api/upload/parse-multiple` | ✓ | Parse multiple rule files |
| `POST` | `/api/releases/prepare` | ✓ | Prepare a new release |
| `GET`  | `/api/releases/` | ✓ | List releases |
| `GET`  | `/api/releases/{id}` | ✓ | Get release (TAM gets redacted view) |
| `POST` | `/api/releases/{id}/confirm` | ✓ | Submit commit hash |
| `GET`  | `/api/releases/{id}/commit-message` | Researcher+ | Suggested commit message |
| `GET`  | `/api/releases/{id}/git-instructions` | Researcher+ | Manual git instructions |
| `GET`  | `/api/compare/{a}/{b}` | ✓ | Compare two releases |
| `GET`  | `/api/history/` | ✓ | Release history with audit trail |
| `GET`  | `/api/statistics/overview` | ✓ | KPI metrics |
| `GET`  | `/api/statistics/rules-over-time` | ✓ | Time-series rule counts |
| `GET`  | `/api/statistics/by-format` | ✓ | Rules grouped by format |
| `GET`  | `/api/statistics/by-type` | ✓ | Releases grouped by type |
| `GET`  | `/api/statistics/by-status` | ✓ | Releases grouped by status |
| `GET`  | `/api/statistics/contributors` | ✓ | Top contributors |
| `POST` | `/api/validation/validate` | ✓ | Validate YARA or Sigma rule |
| `GET`  | `/api/confluence/pages` | ✓ | List preset Confluence pages |
| `GET`  | `/api/confluence/search` | ✓ | Search Confluence |
| `GET`  | `/api/confluence/page/{id}` | ✓ | Get Confluence page content |
| `POST` | `/api/confluence/credentials` | Manager+ | Save Confluence credentials to .env |
| `POST` | `/api/virustotal/retrohunt` | ✓ | Submit YARA retrohunt job |
| `GET`  | `/api/virustotal/retrohunt` | ✓ | List retrohunt jobs |
| `GET`  | `/api/virustotal/retrohunt/{id}` | ✓ | Get job status |
| `GET`  | `/api/virustotal/retrohunt/{id}/matches` | ✓ | Get job matches |
| `GET`  | `/api/admin/engines` | Admin | List/manage detection engines |
| `GET`  | `/health` | — | Health check |

---

## Environment Variables

```bash
# Backend — copy backend/.env.example to backend/.env
DATABASE_URL=postgresql://postgres:postgres@localhost:5432/detection_hub

# Jira (leave blank for stub mode)
JIRA_BASE_URL=https://your-org.atlassian.net
JIRA_API_TOKEN=
JIRA_USER_EMAIL=
JIRA_PROJECT_KEY=DET

# VirusTotal (optional — can be set per-session in the UI)
VIRUSTOTAL_API_KEY=

# Confluence (optional — can be set via UI without restart)
CONFLUENCE_BASE_URL=
CONFLUENCE_API_TOKEN=
CONFLUENCE_USER_EMAIL=

# Auth
JWT_SECRET_KEY=change-me-in-production-use-a-real-secret
GIT_VERIFY_ENABLED=false
```

---

## Release Workflow

1. **Upload** — Researcher uploads detection rule files (JSON/YARA/Sigma)
2. **Parse & Diff** — Platform extracts rules, computes diff against latest release
3. **Review** — Researcher reviews changes, AI summary, and proposed version
4. **Prepare** — Release is created in `pending_publish` state with suggested commit message
5. **Manual Commit** — User runs the generated git commands in their terminal
6. **Confirm** — User pastes the commit hash back into the platform
7. **Verify** — Platform validates hash format (and optionally checks git provider)
8. **Publish** — Release moves to `published`, Jira Epic is created, audit trail recorded

---

## License

Internal use — Cybereason Labs.
