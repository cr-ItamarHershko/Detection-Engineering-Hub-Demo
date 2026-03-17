# Detection Engineering Hub

A release management, automation, and intelligence platform for detection engineering teams. Upload, version, diff, and publish detection rule packages (JSON, YARA, Sigma) with full audit trails, role-based access control, advanced analytics, rule syntax validation, VirusTotal Retrohunt integration, Confluence knowledge base connectivity, and automated notebook-driven release pipelines.

## Architecture

```
┌──────────────────┐     ┌─────────────────────────────────────┐     ┌──────────────┐
│  Streamlit UI    │────▶│           FastAPI Backend            │────▶│  PostgreSQL   │
│  (port 9510)     │     │           (port 9000)                │     │  (port 5432)  │
└──────────────────┘     │                                     │     └──────────────┘
                         │  Services:                          │
┌──────────────────┐     │  • Parser (JSON/YARA/Sigma)         │
│  Next.js Frontend│────▶│  • Diff Engine                      │
│  (port 3000)     │     │  • Versioning                       │
└──────────────────┘     │  • YARA/Sigma Validator             │
                         │  • Statistics Aggregator            │
                         │  • VirusTotal Retrohunt             │
                         │  • Confluence Integration           │
                         │  • Notebook Executor (papermill)    │
                         │  • Engine Management                │
                         │  • Jira (stub/live)                 │
                         │  • Audit Logger                     │
                         └─────────────────────────────────────┘
```

**Primary frontend:** Streamlit (`frontend_streamlit/`) — enterprise-grade Python UI with Plotly charts, SVG icons, and full RBAC.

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

### Engine-Specific Release Workflows
- **Dynamic engine picker** — Step-by-step wizard: Select Engine → Upload Rules → Run Automation → Configure & Prepare
- **Fileless engine** — Dedicated automation pipeline with:
  - **Bundled notebook auto-load** — `adv_fileless_automation.ipynb` is selected automatically; option to upload a custom notebook instead
  - **Pre-flight configuration** — API keys (VT, GitHub), repo URL & branch, local directory paths, .NET Namespaces zip upload, PowerShell function list
  - **VirusTotal Intelligence Query** — Hardcoded base query with configurable date filter, full override option, and live "Test Query" preview (shows total hits + top 10 files)
  - **Environment variable injection** — All pre-flight inputs are passed as env vars into the notebook kernel (`VT_API_KEY`, `GITHUB_TOKEN`, `GITHUB_REPO`, `BENIGN_SAMPLES_DIR`, etc.)
  - **Supplemental zip extraction** — .NET Namespaces folder extracted into the notebook working directory
- **BEP engine** — Sigma validation pipeline with NecroOwl integration guide
- **VPP/VFP engines** — Combined card in the engine picker

### Notebook Execution Engine
- **Papermill-based** — Jupyter notebooks executed server-side via papermill Python API
- **Per-cell streaming** — Live terminal output in the UI, updated every 3 seconds as cells complete
- **Multi-notebook support** — Upload and run multiple `.ipynb` files sequentially
- **2-hour timeout** — Per-cell execution hard limit
- **Styled terminal** — White background with purple header, color-coded `[CELL]`, `[HUB]`, `[ERROR]` prefixes

### Intelligence & Analytics
- **Statistics Dashboard** — Plotly-powered donut/bar/line charts showing rules published over time, by format, by release type, status distribution, and top contributors (styled in site palette)
- **Syntax Validator** — Paste any YARA or Sigma rule and receive instant, field-level feedback with strict validation of all required fields, UUID format, MITRE ATT&CK tags, logsource requirements, and more
- **VirusTotal Retrohunt** — Submit YARA rules for VT retrohunt jobs (main or goodware corpus), track live job status with progress bars, view parsed match results. Automatic retry on 429 rate limits
- **Knowledge Base** — Confluence integration to search and browse internal procedures, training materials, sensor docs, and runbooks. Content rendered as clean Markdown via `markdownify`. Credentials configurable via UI

### Access Control
- **Role-based access control** — Six roles: Viewer, Researcher, Manager, Release Manager, TAM, Admin
- **TAM role** — Restricted access: Statistics, History, and Knowledge Base only — no access to intellectual property (engines, git instructions, rule internals)
- **JWT authentication** — 8-hour tokens, bcrypt passwords

---

## Trust Boundary

The platform **never executes `git commit` or `git push`**. It generates text instructions that the user copies and runs manually. Commit hashes are submitted back to the platform for verification and audit.

Notebook execution runs inside the backend process via papermill's Python API — no `subprocess` calls, no shell commands.

---

## Running Locally (Step-by-Step)

### Prerequisites

- **Python 3.11+** (3.12 recommended)
- **pip**
- **Docker & Docker Compose v2** (for the full PostgreSQL stack)
- **Git**

### Option A: Quick Start with the POC Script (Recommended for dev)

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
| **Backend API**  | http://localhost:9000        | FastAPI REST API                      |
| **API Docs**     | http://localhost:9000/docs   | Interactive Swagger documentation     |

Press `Ctrl+C` to stop both servers.

### Option B: Run Backend and Streamlit Separately

**Terminal 1 — Backend:**
```bash
source venv/bin/activate
cd backend
python seed.py                    # First time only
uvicorn app.main:app --port 9000 --reload
```

**Terminal 2 — Streamlit Frontend:**
```bash
source venv/bin/activate
cd frontend_streamlit
streamlit run app.py --server.port 9510 --server.headless true
```

### Option C: Docker Compose (PostgreSQL — Production-like)

Runs the full stack with PostgreSQL — no local Python install needed.

```bash
docker compose up --build
```

| Service      | URL                    |
|-------------|------------------------|
| Streamlit UI | http://localhost:9510  |
| Backend API  | http://localhost:8000  |
| Next.js UI   | http://localhost:3000  |
| PostgreSQL   | localhost:5432         |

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
3. Select corpus (Main or Goodware) and submit — only that corpus job is launched
4. Jobs tracked in the **My Jobs** tab with live progress and status
5. Click a completed job to view matches parsed into a clean table: file name, SHA256, tags, detection ratio, date
6. Use **Clear list** to reset the job cache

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

## Fileless Automation Pipeline

The Fileless engine provides a full notebook-driven automation workflow:

1. **Select Fileless** in the engine picker
2. **Pre-flight configuration** collects all required inputs:
   - Automation notebook (bundled `adv_fileless_automation.ipynb` auto-selected, or upload custom)
   - VT API Key and GitHub Token
   - GitHub repo URL and branch (defaults to test branch in POC mode)
   - Local paths for benign samples and Cybereason content directories
   - Optional .NET Namespaces zip file
   - Optional PowerShell function list (one per line)
   - VirusTotal Intelligence Search query with configurable date filter and full override
3. **Run Automation** executes the notebook server-side with all inputs injected as environment variables
4. **Live terminal** streams output cell-by-cell as they complete

### Environment Variables Injected into Notebook

| Variable | Source |
|----------|--------|
| `VT_API_KEY` | VirusTotal API Key field |
| `GITHUB_TOKEN` | GitHub Token field |
| `GITHUB_REPO` | Repository URL field |
| `GITHUB_BRANCH` | Branch field |
| `BENIGN_SAMPLES_DIR` | Benign Samples Directory field |
| `CYBEREASON_CONTENT_DIR` | Cybereason Content Directory field |
| `PS_FUNCTIONS_LIST` | PowerShell Functions textarea |
| `VT_QUERY` | Built or overridden VT Intelligence query |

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
│   │   │   ├── engines.py        # Public engine listing
│   │   │   ├── notebook.py       # Notebook execution API (papermill)
│   │   │   ├── statistics.py     # Analytics API
│   │   │   ├── confluence.py     # Confluence search/pages/credentials
│   │   │   ├── validation.py     # YARA/Sigma syntax validation
│   │   │   ├── virustotal.py     # Retrohunt submission and results
│   │   │   └── health.py
│   │   ├── core/
│   │   │   ├── auth.py           # JWT deps (get_current_user, require_role)
│   │   │   ├── config.py         # Settings (incl. Confluence, VT, Jira)
│   │   │   └── database.py
│   │   ├── models/models.py      # ORM models incl. TAM UserRole
│   │   ├── schemas/schemas.py    # Pydantic schemas incl. EngineOut
│   │   └── services/
│   │       ├── ai_summary.py
│   │       ├── audit.py
│   │       ├── auth.py
│   │       ├── commit.py
│   │       ├── confluence.py     # Confluence REST API + markdownify
│   │       ├── diff.py
│   │       ├── jira.py
│   │       ├── parser.py
│   │       ├── rule_validator.py # Strict YARA + Sigma validator
│   │       ├── statistics.py     # Analytics data aggregation
│   │       ├── verification.py
│   │       ├── version.py
│   │       └── virustotal.py     # VT API v3 retrohunt client
│   ├── alembic/                  # DB migrations (incl. TAM role)
│   ├── tests/
│   ├── seed.py                   # Demo data + all user roles
│   ├── requirements.txt
│   ├── Dockerfile
│   └── .env.example
├── frontend_streamlit/
│   └── app.py                    # Full UI: all features, Plotly, SVG icons, TAM RBAC
├── frontend/                     # Next.js 14 + TypeScript + Tailwind (secondary)
├── adv_fileless_automation.ipynb  # Bundled Fileless automation notebook
├── demo/
│   ├── sample_rules.json
│   └── sample_rules.yar
├── requirements.txt              # Root-level: all deps for local dev
├── docker-compose.yml
├── run-poc.sh                    # One-command local launcher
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
| `GET`  | `/api/engines` | ✓ | List detection engines (all users) |
| `POST` | `/api/notebook/run` | ✓ | Start notebook execution |
| `GET`  | `/api/notebook/run/{id}/poll` | ✓ | Poll notebook output (streaming) |
| `GET`  | `/api/notebook/run/{id}/status` | ✓ | Quick status check for a run |
| `GET`  | `/api/admin/engines` | Admin | Manage detection engines |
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

1. **Select Engine** — Choose which detection engine (Fileless, BEP, VPP/VFP, etc.)
2. **Upload Rules** — Upload detection rule files (JSON/YARA/Sigma). Fileless engine also collects pre-flight config
3. **Run Automation** — Execute automation notebooks with live terminal output (or skip)
4. **Configure & Prepare** — Review changes, set release type, and prepare the release
5. **Manual Commit** — User runs the generated git commands in their terminal
6. **Confirm** — User pastes the commit hash back into the platform
7. **Verify** — Platform validates hash format (and optionally checks git provider)
8. **Publish** — Release moves to `published`, Jira Epic is created, audit trail recorded

---

## License

Internal use — Cybereason Labs.
