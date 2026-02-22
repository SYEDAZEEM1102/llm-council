#!/bin/bash
echo "Starting LLM Council..."
echo "Backend: http://localhost:8001"
echo "Frontend: http://localhost:5173"

# Start backend
cd "$(dirname "$0")"
python3 -m uvicorn backend.main:app --host 0.0.0.0 --port 8001 &
BACKEND_PID=$!

# Start frontend
cd frontend
npm run dev &
FRONTEND_PID=$!

echo "Running! Press Ctrl+C to stop."
trap "kill $BACKEND_PID $FRONTEND_PID" EXIT
wait
