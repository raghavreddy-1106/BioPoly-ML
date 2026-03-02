#!/bin/bash

echo "🚀 Starting BioPoly-ML Project..."

# Start Backend
echo "📡 Starting Backend (FastAPI)..."
cd backend
MONGO_URL=mongodb://localhost:27017 DB_NAME=biopolyml python3 -m uvicorn server:app --host 0.0.0.0 --port 8000 --reload &
BACKEND_PID=$!

# Wait a moment for backend to start
sleep 3

# Start Frontend
echo "🌐 Starting Frontend (React)..."
cd ../frontend
npm start &
FRONTEND_PID=$!

echo "✅ Both servers started!"
echo "🔗 Backend: http://localhost:8000"
echo "🔗 Frontend: http://localhost:3000"
echo "📚 API Docs: http://localhost:8000/docs"
echo ""
echo "Press Ctrl+C to stop both servers"

# Wait for user to stop
wait


