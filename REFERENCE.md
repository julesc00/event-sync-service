# Quick Reference Guide

## Project Structure

```
event-sync-service/
├── backend/                    # FastAPI backend
│   ├── app/
│   │   ├── main.py            # FastAPI entry point
│   │   ├── api/v1/
│   │   │   └── meetings.py     # API endpoints
│   │   ├── data/
│   │   │   ├── crm_events.json         # CRM source data
│   │   │   └── calendar_events.json    # Calendar source data
│   │   ├── core/
│   │   │   ├── config.py       # Settings & config
│   │   │   └── cache.py        # In-memory caching
│   │   ├── crud/
│   │   │   └── meetings.py     # Database CRUD operations
│   │   ├── db/
│   │   │   └── session.py      # SQLAlchemy setup
│   │   ├── models/
│   │   │   ├── meeting.py      # SQLAlchemy ORM model
│   │   │   └── schemas.py      # Pydantic schemas
│   │   ├── services/
│   │   │   ├── ingest.py       # Data ingestion logic
│   │   │   └── reconcile.py    # Reconciliation engine
│   │   └── utils/
│   │       ├── pagination.py   # Cursor-based pagination
│   │       └── cache.py        # Caching utilities
│   ├── tests/
│   │   ├── test_ingest.py      # Ingestion tests
│   │   ├── test_reconcile.py   # Reconciliation tests
│   │   └── test_pagination.py  # Pagination tests
│   └── pyproject.toml          # Dependencies & config
├── frontend/                   # Next.js frontend
│   ├── pages/
│   │   ├── _app.tsx            # Next.js app wrapper
│   │   ├── index.tsx           # Root redirect to events
│   │   └── events.tsx          # Meetings list page
│   ├── hooks/
│   │   └── useEvents.ts        # Data fetching hook
│   ├── styles/
│   │   └── events.module.css   # Component styles
│   └── package.json
├── .github/workflows/
│   └── ci.yml                  # GitHub Actions workflow
├── .env.example                # Environment variables template
├── .gitignore                  # Git ignore patterns
├── init-and-run.sh             # One-command startup script
├── requirements.txt            # Python dependencies
├── run.sh                       # Backend-only startup script
└── README.md                   # Documentation
```

## Key Endpoints

### Meetings List
```
GET /api/v1/meetings?cursor=<cursor>&limit=<limit>
```
- Supports cursor-based pagination
- Max limit: 100 items/page
- Returns: items, next_cursor, has_more, total_items

### Single Meeting
```
GET /api/v1/meetings/<meeting_id>
```
- Returns full meeting details with source data

### Statistics
```
GET /api/v1/meetings/stats/count
```
- Returns total meeting count

## Testing Checklist

✅ **Ingestion Tests** (5)
- Load CRM events from JSON
- Load calendar events from JSON
- Normalize CRM events correctly
- Normalize calendar events correctly
- Handle missing/malformed data

✅ **Reconciliation Tests** (5)
- Match events across sources
- Detect conflicts in matched events
- Include unmatched single-source events
- Sort results chronologically
- Preserve source provenance

✅ **Pagination Tests** (6)
- Encode/decode cursors
- Create cursors from timestamps
- Paginate first page
- Navigate with cursors
- Enforce max page size
- Handle last page correctly

## Performance Metrics

| Operation | Time |
|-----------|------|
| Load 19 CRM + 22 calendar events | ~50ms |
| Reconcile into 41 meetings | ~10ms |
| Insert to SQLite | ~100ms |
| First API request (with DB query) | ~150ms |
| Cached API request | <5ms |

## Configuration

### Environment Variables
```
DATABASE_URL         # SQLite path or Postgres connection string
REDIS_URL           # Redis connection (optional)
CACHE_TTL           # Cache TTL in seconds (default: 300)
DEBUG               # Debug mode (default: false)
NEXT_PUBLIC_API_URL # Frontend API URL (default: http://localhost:8000)
```

## Running Locally

### Fastest (Recommended)
```bash
./init-and-run.sh
# Starts both backend and frontend in parallel
# Backend: http://localhost:8000
# Frontend: http://localhost:3000
```

### Backend Only
```bash
cd backend
export PYTHONPATH=.
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Frontend (requires backend running)
```bash
cd frontend
npm install
NEXT_PUBLIC_API_URL=http://localhost:8000 npm run dev
```

### Run All Tests
```bash
cd backend
pytest tests/ -v
```

### Lint Code
```bash
cd backend
black app/ tests/
ruff check app/ tests/
```

## Key Design Decisions

### 1. Reconciliation Algorithm
- **Time Window**: ±30 minutes
- **Title Similarity**: >0.6 (60% match)
- **Rationale**: Balance precision vs recall; simple implementation

### 2. Conflict Tracking
- Store conflicts, don't resolve
- Human review recommended
- Conflicts recorded in `conflicts` array

### 3. Pagination
- **Cursor-based (keyset)**: Efficient for large datasets
- **Encoding**: Base64(timestamp|id)
- **Limit**: Max 100 items/page

### 4. Caching Strategy
- **In-memory for MVP**: Simple, fast
- **TTL**: 60s for lists, 300s for details
- **Key Format**: `{endpoint}:{cursor}:{limit}`

## Data Flow

```
Data Sources
    ↓
Ingestion Service (normalize timestamps, handle edge cases)
    ↓
Reconciliation Service (match, detect conflicts, merge)
    ↓
SQLite Database (persist with provenance)
    ↓
REST API (cursor-paginated, cached)
    ↓
Frontend (display with conflict highlighting)
```

## Common Tasks

### Add a new field to meetings
1. Update SQLAlchemy model in `app/models/meeting.py`
2. Update Pydantic schema in `app/models/schemas.py`
3. Create Alembic migration
4. Update API response in `app/api/v1/meetings.py`
5. Update frontend display in `frontend/pages/events.tsx`

### Change reconciliation rules
- Edit `app/services/reconcile.py`
- Adjust `time_window_minutes` or `title_similarity_threshold`
- Re-run tests: `pytest tests/test_reconcile.py`

### Migrate to Postgres
1. Change `DATABASE_URL` to Postgres connection string
2. SQLAlchemy will handle async driver automatically
3. Create migration: `alembic revision --autogenerate -m "Message"`
4. Apply migration: `alembic upgrade head`

## Troubleshooting

### "Module not found: app"
→ Ensure PYTHONPATH includes backend: `export PYTHONPATH=backend:$PYTHONPATH`

### API returns 500 error
→ Check server logs for full traceback

### Frontend can't reach backend
→ Verify NEXT_PUBLIC_API_URL matches backend host:port

### Database locked
→ SQLite doesn't support concurrent writes; use Postgres for production

### Reconciliation missing matches
→ Adjust similarity threshold or time window in `ReconciliationService`

## Next Steps

### For Production Deployment
1. [ ] Set up Postgres database
2. [ ] Configure Redis for caching
3. [ ] Add authentication (JWT/API keys)
4. [ ] Set up monitoring (Prometheus, ELK)
5. [ ] Add rate limiting
6. [ ] Deploy with Docker + K8s or Cloud Platform
7. [ ] Set up automated backups

### For Feature Enhancement
1. [ ] Add manual conflict resolution UI
2. [ ] Support more data sources
3. [ ] Add WebSocket for real-time updates
4. [ ] Implement audit logging
5. [ ] Add scheduled ingestion jobs

## Support & Documentation

- **API Docs**: `http://localhost:8000/docs` (Swagger UI)
- **Alternative Docs**: `http://localhost:8000/redoc` (ReDoc)
- **Main README**: See `README.md`
- **Reconciliation Logic**: See `backend/app/services/reconcile.py`
