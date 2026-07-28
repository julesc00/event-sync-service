#!/bin/bash
set -e

# Get script directory
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

# Color codes for output
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

echo -e "${BLUE}=== Event Sync Service - Initialize & Run ===${NC}"
echo ""

# Backend initialization
BACKEND_DIR="$SCRIPT_DIR/backend"
VENV_DIR="$BACKEND_DIR/venv"

if [ ! -d "$VENV_DIR" ]; then
    echo -e "${YELLOW}Initializing backend (Python venv)...${NC}"
    cd "$BACKEND_DIR"
    python3 -m venv venv
    # Activate venv and install dependencies
    source venv/bin/activate
    pip install --upgrade pip
    pip install -e .
    pip install -e ".[dev]"
    deactivate
    echo -e "${GREEN}✓ Backend initialized${NC}"
else
    echo -e "${GREEN}✓ Backend already initialized${NC}"
fi

# Frontend initialization
FRONTEND_DIR="$SCRIPT_DIR/frontend"
NODE_MODULES_DIR="$FRONTEND_DIR/node_modules"

if [ ! -d "$NODE_MODULES_DIR" ]; then
    echo -e "${YELLOW}Initializing frontend (Node.js dependencies)...${NC}"
    cd "$FRONTEND_DIR"
    npm install
    echo -e "${GREEN}✓ Frontend initialized${NC}"
else
    echo -e "${GREEN}✓ Frontend already initialized${NC}"
fi

echo ""
echo -e "${BLUE}Starting services...${NC}"
echo ""

# Function to handle cleanup on script exit
cleanup() {
    echo ""
    echo -e "${YELLOW}Shutting down services...${NC}"
    
    # Kill backend process
    if [ ! -z "$BACKEND_PID" ]; then
        kill $BACKEND_PID 2>/dev/null || true
    fi
    
    # Kill frontend process
    if [ ! -z "$FRONTEND_PID" ]; then
        kill $FRONTEND_PID 2>/dev/null || true
    fi
    
    # Kill any child processes
    pkill -P $$ 2>/dev/null || true
    
    echo -e "${GREEN}✓ Services stopped${NC}"
    exit 0
}

# Set trap to cleanup on exit
trap cleanup SIGINT SIGTERM

# Start backend
echo -e "${BLUE}Starting backend (FastAPI on port 8000)...${NC}"
cd "$BACKEND_DIR"
source venv/bin/activate
export PYTHONPATH="${BACKEND_DIR}:${PYTHONPATH}"
python -m uvicorn app.main:app --reload --host 0.0.0.0 --port 8000 &
BACKEND_PID=$!
echo -e "${GREEN}✓ Backend started (PID: $BACKEND_PID)${NC}"

# Give backend a moment to start
sleep 2

# Start frontend
echo -e "${BLUE}Starting frontend (Next.js on port 3000)...${NC}"
cd "$FRONTEND_DIR"
npm run dev &
FRONTEND_PID=$!
echo -e "${GREEN}✓ Frontend started (PID: $FRONTEND_PID)${NC}"

echo ""
echo -e "${GREEN}=== All services running ===${NC}"
echo -e "Backend: ${BLUE}http://localhost:8000${NC}"
echo -e "Frontend: ${BLUE}http://localhost:3000${NC}"
echo ""
echo -e "${YELLOW}Press Ctrl+C to stop all services${NC}"
echo ""

# Wait for both processes
wait $BACKEND_PID $FRONTEND_PID
