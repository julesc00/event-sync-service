#!/bin/bash
set -e

cd "$(dirname "$0")"

echo "=== Event Sync Service ==="
echo ""
echo "Starting backend..."
export PYTHONPATH="${PWD}/backend:${PYTHONPATH}"
cd backend && python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
