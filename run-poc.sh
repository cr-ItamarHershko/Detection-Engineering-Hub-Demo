#!/usr/bin/env bash
set -e

# Resolve project root (works with both relative and absolute invocation)
SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"

echo "=== Detection Engineering Hub — Local POC ==="
echo ""

# Seed backend
cd "$SCRIPT_DIR/backend"
if [ ! -f poc.db ]; then
    echo "Seeding database..."
    python seed.py
    echo ""
fi

echo "Starting backend on http://localhost:7000 ..."
uvicorn app.main:app --port 7000 --reload &
BACKEND_PID=$!
sleep 2

# Start Streamlit frontend
cd "$SCRIPT_DIR/frontend_streamlit"
echo "Starting Streamlit frontend on http://localhost:8510 (proxied via nginx on 8500/8501) ..."
streamlit run app.py --server.port 8510 --server.address 0.0.0.0 --server.headless true --server.enableCORS false --server.enableXsrfProtection false --browser.gatherUsageStats false &
FRONTEND_PID=$!

echo ""
echo "============================================"
echo "  Backend API:  http://localhost:7000"
echo "  Frontend UI:  http://localhost:8501  (nginx → 8510)"
echo "  API docs:     http://localhost:7000/docs"
echo ""
echo "  Demo login credentials:"
echo "    researcher / researcher123  (can prepare & confirm)"
echo "    admin      / admin123       (full access)"
echo "    viewer     / viewer123      (read only)"
echo ""
echo "  Sample rule files for upload:"
echo "    demo/sample_rules.json  (3 JSON rules)"
echo "    demo/sample_rules.yar   (2 YARA rules)"
echo ""
echo "  Press Ctrl+C to stop both servers"
echo "============================================"

trap "kill $BACKEND_PID $FRONTEND_PID 2>/dev/null" EXIT INT TERM
wait
