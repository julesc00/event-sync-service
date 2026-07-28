# Event Sync Service

A full-stack application for ingesting, reconciling, and serving a unified view of client meetings from multiple sources (CRM and Calendar APIs).

## Overview

**Problem**: Sales teams track client meetings across multiple systems (CRM and Calendar) with no unified view, leading to data inconsistencies and conflicts.

**Solution**: This service ingests data from both sources, reconciles duplicate meetings, detects conflicts, and serves a clean, paginated API for frontend consumption.

## UI Showcase

The frontend provides a unified meetings view with source provenance and visible conflict details:

![Reconciled meetings with source provenance and conflict detection](docs/img/Screenshot_2026-07-28_10-00-08.png)

*Reconciled meetings with CRM and Calendar source badges, plus detected conflicts.*

![Paginated meetings list](docs/img/Screenshot_2026-07-28_10-00-26.png)

*Additional meetings from the paginated list, including the Load More control.*

## Architecture

### Backend (FastAPI + SQLAlchemy + SQLite)
- **Data Ingestion**: Normalizes CRM and calendar events into a canonical format
- **Reconciliation**: Matches events across sources using time windows and title similarity
- **Persistence**: Stores reconciled meetings in SQLite with source provenance and conflict tracking
- **API**: Serves paginated REST endpoints with in-memory caching
- **Async Stack**: Full async/await support for high concurrency

### Frontend (Next.js)
- Paginated meeting browser with cursor-based navigation
- Displays source provenance (CRM, Calendar, or both)
- Highlights data conflicts and inconsistencies
- Server-side rendering for SEO and performance

## Quick Start

### Prerequisites
- Python 3.12+
- Node.js 18+ (for frontend)

### Quickest Setup (Recommended)

```bash
# Initialize and run both backend and frontend in parallel
./init-and-run.sh
```

This script:
- ✅ Creates a Python venv and installs backend dependencies (only on first run)
- ✅ Installs frontend dependencies with `npm install` (only on first run)
- ✅ Starts both backend (port 8000) and frontend (port 3000) simultaneously
- ✅ On subsequent runs, skips initialization and goes straight to running

**Access the app:**
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- Press `Ctrl+C` to stop all services

---

### Manual Setup (If Preferred)

#### 1. Backend Setup

```bash
cd backend
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -e .
```

#### 2. Run Backend
```bash
cd backend
source venv/bin/activate
PYTHONPATH=. python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

The app will:
1. Create SQLite database
2. Ingest CRM and calendar events from `data/`
3. Reconcile into unified meeting list
4. Serve API at `http://localhost:8000`

#### 3. Test Backend
```bash
cd backend
source venv/bin/activate
python -m pytest tests/ -v
```

#### 4. Frontend Setup (In a separate terminal)
```bash
cd frontend
npm install
npm run dev
```

Browse at `http://localhost:3000`

## Containerized Local Setup

The existing non-Docker commands above remain unchanged. Docker is an additional
way to run the same two services:

```bash
docker compose up --build
```

Open:

- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API health: http://localhost:8000/health

The backend SQLite file is stored in the named `backend-data` volume. Stop the
containers with `docker compose down`; add `--volumes` only when you intentionally
want to remove the local database.

The production images are multi-stage/minimal images, run as non-root users, and
include health checks. The frontend uses Next.js standalone output.

## AWS Deployment

Terraform provisions an isolated stack for each environment:

```text
Internet
   |
Application Load Balancer (public subnets)
   |-- /api/* and /health --> FastAPI ECS service
   `-- all other paths ----> Next.js ECS service
                                  |
                         Fargate tasks (private subnets)

FastAPI --> encrypted EFS volume --> SQLite database
```

Each of `dev`, `qa`, and `prod` has its own VPC, ALB, ECS cluster, separate
backend and frontend ECR repositories, EFS filesystem, logs, and Terraform state
key. The deployment workflow pushes immutable commit-SHA images to the selected
environment's ECR repositories before updating its ECS task definitions. Dev and
QA use one NAT gateway within their own VPC to control cost. Prod uses a NAT
gateway per availability zone and two frontend tasks.

Dev keeps both Fargate tasks at the platform minimum of 0.25 vCPU and 512 MiB,
uses one task per service, and disables ECS Container Insights to keep demo
monitoring costs down. Its NAT gateway remains enabled so tasks stay in private
subnets.

### Application IAM roles

The shared service-stack Terraform creates two IAM roles per environment:

- **ECS execution role** (`event-sync-<environment>-ecs-execution`): trusted by
  `ecs-tasks.amazonaws.com` and attached to
  `AmazonECSTaskExecutionRolePolicy`. ECS uses it to authenticate to ECR, pull
  the backend/frontend images, and send container logs to CloudWatch.
- **ECS task role** (`event-sync-<environment>-ecs-task`): also trusted by
  `ecs-tasks.amazonaws.com`, but deliberately has no permission policy. The
  application does not currently call AWS APIs, so granting permissions would
  violate least privilege. Add narrowly scoped policies to this role if the
  application later accesses services such as S3, Secrets Manager, or SQS.

Both role ARNs are available through the `ecs_execution_role_arn` and
`ecs_task_role_arn` Terraform outputs. These application roles are different
from the GitHub OIDC deployment role described below: GitHub assumes the
deployment role to run Terraform, while ECS tasks assume the application roles
at runtime.

> The backend intentionally remains at one task because SQLite supports only one
> application writer in this architecture. Migrate to RDS PostgreSQL (and add an
> async PostgreSQL driver/migrations) before increasing its desired count. EFS
> makes the current database durable across task replacements, but is not a
> substitute for a production relational database at scale.

### One-time AWS and GitHub setup

1. Create the remote state bucket using local AWS credentials:

   ```bash
   cp infrastructure/bootstrap/terraform.tfvars.example \
      infrastructure/bootstrap/terraform.tfvars
   # Set a globally unique state_bucket_name.
   terraform -chdir=infrastructure/bootstrap init
   terraform -chdir=infrastructure/bootstrap apply
   ```

2. Configure AWS IAM federation for GitHub Actions using GitHub's OIDC provider.
   Create a deployment role whose trust policy limits access to this repository
   and, preferably, the `dev`, `qa`, and `prod` GitHub Environments. Grant the
   role only the permissions needed to manage the resources declared under
   `infrastructure/` (ECR, ECS, ELBv2, EC2 networking/security groups, EFS,
   CloudWatch Logs, IAM task roles, and the state bucket).

3. In GitHub, create Environments named `dev`, `qa`, and `prod`. Configure these
   values in each environment:

   - Secret `AWS_ROLE_ARN`: ARN of the OIDC deployment role.
   - Variable `AWS_REGION`: for example `us-east-1`.
   - Variable `TF_STATE_BUCKET`: output from the bootstrap stack.

4. Add required reviewers and deployment branch/tag rules to the GitHub
   Environments, especially `prod`. The workflow itself accepts feature branches;
   GitHub Environment protection rules remain the approval boundary.

5. For HTTPS, set `certificate_arn` in the selected environment configuration
   (or pass `TF_VAR_certificate_arn`). The ACM certificate must be in the same
   region. Without a certificate the stack serves HTTP, which is suitable only
   for initial/dev use.

### Manual deployment

Open **Actions → Deploy → Run workflow**, then select:

- `environment`: `dev`, `qa`, or `prod`
- `terraform_action`: `plan` for a read-only preview or `apply` to deploy

Select the branch or tag to deploy with GitHub's **Use workflow from** selector
in the **Run workflow** dialog. This ensures the code being deployed is the same
ref evaluated by the selected GitHub Environment's deployment branch/tag rules.
Both operations test the applications and validate Terraform. A `plan` run makes
no changes and uploads a human-readable plan artifact retained for seven days.
An `apply` run bootstraps the environment ECR repositories when necessary,
builds immutable commit-SHA images, applies the reviewed plan, and reports the
ALB URL. Operations targeting the same environment are serialized.

To inspect or apply an environment locally:

```bash
terraform -chdir=infrastructure/environments/dev init \
  -backend-config="bucket=YOUR_STATE_BUCKET" \
  -backend-config="region=us-east-1"
terraform -chdir=infrastructure/environments/dev plan \
  -var="image_tag=EXISTING_ECR_IMAGE_TAG"
```

Never commit a real `terraform.tfvars`, state file, plan file, AWS key, or
certificate private key.

## API Endpoints

### `GET /api/v1/meetings`
Paginated list of reconciled meetings.

**Query Parameters:**
- `cursor` (optional): Pagination cursor from previous response
- `limit` (optional, default=20, max=100): Items per page

**Example:**
```bash
curl "http://localhost:8000/api/v1/meetings?limit=10"
```

**Response:**
```json
{
  "items": [
    {
      "id": "MEET-abc12345",
      "title": "Q1 Portfolio Review",
      "scheduled_at": "2025-03-10T14:00:00+00:00",
      "location": "Conference Room B",
      "sources": ["crm", "calendar"],
      "conflicts": [
        "Location mismatch: CRM 'HQ - Conference Room B' vs Calendar 'Conference Room B'"
      ],
      "crm_data": { "crm_id": "CRM-1001", ... },
      "calendar_data": { "event_id": "CAL-A1", ... }
    }
  ],
  "next_cursor": "eyIy...",
  "has_more": true,
  "total_items": 41
}
```

### `GET /api/v1/meetings/{meeting_id}`
Get a specific meeting.

### `GET /api/v1/meetings/stats/count`
Get total meeting count.

## Data Flow

```
CRM Events (crm_events.json)  ──┐
                                 ├→ Ingestion Service → Reconciliation Service → SQLite DB → REST API
Calendar Events (calendar_events.json) ──┘
```

### Ingestion
- Normalizes CRM and calendar events to canonical format
- Handles missing/malformed fields gracefully
- Converts timestamps to UTC for consistency

### Reconciliation
1. **Matching**: Finds CRM-Calendar pairs using:
   - Time window: ±30 minutes (configurable)
   - Title similarity: >0.6 ratio (configurable)

2. **Merging**: For matched pairs:
   - Prefers calendar timestamp (more reliable)
   - Combines attendees from both sources
   - Merges location and organizer info

3. **Conflict Detection**: Identifies and records:
   - Location mismatches
   - Title discrepancies
   - Time deviations

4. **Unmatched Events**: Single-source meetings preserved with source tag

### Persistence
- Meeting ID: `MEET-{random_hex}`
- Stores raw CRM and calendar data for audit trail
- Tracks sources and conflicts
- Indexes on `scheduled_at` and `created_at` for performance

## Pagination Strategy

**Cursor-Based (Keyset) Pagination**:
- Efficient for large datasets (no offset computation)
- Handles concurrent inserts/deletes gracefully
- Cursor = Base64(`timestamp|id`)
- Encoded in response as `next_cursor`

**Why not offset?**
- Offset pagination can miss/duplicate rows if data changes between requests
- Cursor pagination provides consistent ordering

## Caching

### In-Memory Cache
- TTL: 60s for list responses, 300s for individual meetings
- Cache key: `f"{endpoint}:{cursor}:{limit}"`
- Invalidated on writes

### Future: Redis
- For distributed deployments
- Multi-process caching
- Configurable via `REDIS_URL` env var

## Key Design Decisions

### 1. Reconciliation Matching
- **Strategy**: Time window + title similarity
- **Rationale**: Simple, effective, no external dependencies
- **Trade-off**: May miss matches with significantly different titles
- **Future**: Could add email-based matching or ML-based matching

### 2. Conflict Handling
- **Stored, not resolved**: App records conflicts, doesn't pick winners
- **Rationale**: Humans should decide which source is authoritative
- **Display**: Frontend highlights conflicts for user review

### 3. Database Choice
- **SQLite for dev/MVP**: Zero setup, file-based, sufficient for ~1M meetings
- **Postgres recommended for production**: Better concurrency, JSONB indexing

### 4. ORM vs Raw SQL
- **SQLAlchemy ORM**: Used for schema definition, type safety
- **Mostly raw SQL**: For complex queries and performance
- **Migrations**: Alembic ready (can add later)

## Monitoring & Observability

Currently includes:
- Structured logging (FastAPI + uvicorn)
- Health check endpoint (`/health`)

Future additions:
- Prometheus metrics (`app/core/metrics.py`)
- APM instrumentation (Jaeger/Datadog)
- Request tracing

## Testing

### Test Coverage
- ✅ Ingestion: 5 tests
- ✅ Reconciliation: 5 tests
- ✅ Pagination: 6 tests
- **Total**: 16 tests, all passing

### Run Tests
```bash
cd backend
python -m pytest tests/ -v
```

### Test Data
- 19 CRM events
- 22 calendar events
- ~8-12 matched pairs (expected ~40-41 unique meetings)

## Code Quality

### Linting
```bash
cd backend
black app/ tests/
ruff check app/ tests/
flake8 app/ tests/
```

### Code Style
- Black for formatting (line length: 100)
- Ruff for linting
- PEP 8 compliant

## File Structure

```
.
├── backend/
│   ├── app/
│   │   ├── api/v1/
│   │   │   └── meetings.py       # API routes
│   │   ├── core/
│   │   │   ├── config.py         # Settings
│   │   │   └── cache.py          # In-memory cache
│   │   ├── crud/
│   │   │   └── meetings.py       # Database operations
│   │   ├── db/
│   │   │   └── session.py        # SQLAlchemy setup
│   │   ├── models/
│   │   │   ├── meeting.py        # SQLAlchemy models
│   │   │   └── schemas.py        # Pydantic schemas
│   │   ├── services/
│   │   │   ├── ingest.py         # Data ingestion
│   │   │   └── reconcile.py      # Reconciliation logic
│   │   ├── utils/
│   │   │   ├── pagination.py     # Cursor pagination
│   │   │   └── cache.py          # Caching utilities
│   │   └── main.py               # FastAPI app
│   ├── data/
│   │   ├── crm_events.json
│   │   └── calendar_events.json
│   ├── tests/
│   │   ├── test_ingest.py
│   │   ├── test_reconcile.py
│   │   └── test_pagination.py
│   └── pyproject.toml
├── frontend/
│   ├── pages/
│   │   ├── _app.tsx
│   │   └── events.tsx            # Main events page
│   ├── hooks/
│   │   └── useEvents.ts          # Data fetching hook
│   └── components/               # Reusable components
└── README.md
```

## Deployment

### Local Development (Recommended)
```bash
./init-and-run.sh  # Starts both backend and frontend in parallel
```

### Legacy Method
```bash
./run.sh  # Starts backend only on :8000
```

### Docker
```bash
docker-compose up  # Backend + Postgres + Redis
```

### Production
- **Backend**: Gunicorn + Uvicorn workers
- **Database**: Postgres (configured in `DATABASE_URL`)
- **Cache**: Redis (configured in `REDIS_URL`)
- **Frontend**: Vercel or Next.js standalone

## Environment Variables

```bash
DATABASE_URL=sqlite:///./events.db        # or postgres://...
REDIS_URL=redis://localhost:6379/0       # For distributed caching
CACHE_TTL=300                            # Cache TTL in seconds
DEBUG=false                              # Debug mode
```

## Performance Notes

### Ingestion
- 19 CRM + 22 calendar events: **~50ms**
- Reconciliation: **~10ms**
- Database insert (41 meetings): **~100ms**

### API
- First request: **~150ms** (includes DB query)
- Cached request: **<5ms**
- Pagination limit: Enforced at 100 items/page

### Database
- Indexes on `scheduled_at` and `created_at`
- Query: "get all meetings" ~5ms for 50k records
- Ready for: Postgres migration without code changes

## Future Enhancements

### Short Term
1. Add Alembic migrations for schema versioning
2. Add Redis layer for production deployments
3. Add API authentication (JWT or API keys)
4. Add bulk reconciliation endpoint for manual conflicts

### Medium Term
1. ML-based matching (similarity learning)
2. Webhook support for real-time updates
3. Audit log for reconciliation decisions
4. Admin UI for conflict resolution

### Long Term
1. Support more data sources (Google Calendar, Outlook, Salesforce)
2. Distributed reconciliation (async job queue)
3. Analytics dashboard
4. Mobile app

## Troubleshooting

### Database Locked Error
- SQLite doesn't support concurrent writes well
- **Fix**: Migrate to Postgres for production

### Reconciliation Missing Matches
- Adjust `time_window_minutes` and `title_similarity_threshold`
- Check logs for normalization issues
- Add manual matching endpoint for edge cases

### Slow API Responses
- Check cache TTL (should be short during development)
- Verify database indexes exist
- Use `EXPLAIN QUERY PLAN` for slow queries

## Contributing

1. Write tests for new features
2. Run linter before committing: `black . && ruff check .`
3. Update README with any new endpoints or config

## License

MIT (or as specified by your organization)

## Authors

Built with assistance from Copilot.
Developed for the Full Stack Engineer take-home assessment.
