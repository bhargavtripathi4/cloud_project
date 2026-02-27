#!/bin/bash

# Cloud Storage Manager - Startup Script (Linux/macOS)
# Run this script to start both backend and frontend

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BACKEND_DIR="$PROJECT_ROOT/backend"
FRONTEND_DIR="$PROJECT_ROOT/frontend"

echo "================================"
echo "🚀 Cloud Storage Manager Startup"
echo "================================"
echo ""

# Check Python installation
echo "✓ Checking Python installation..."
if ! command -v python3 &> /dev/null; then
    echo "✗ Python 3 not found! Please install Python 3.8+"
    exit 1
fi
PYTHON_VERSION=$(python3 --version)
echo "  Found: $PYTHON_VERSION"

# Setup virtual environment if needed
VENV_PATH="$BACKEND_DIR/.venv"
if [ ! -d "$VENV_PATH" ]; then
    echo ""
    echo "✓ Creating virtual environment..."
    cd "$BACKEND_DIR"
    python3 -m venv .venv
    echo "  Virtual environment created"
else
    echo ""
    echo "✓ Virtual environment found"
fi

# Activate virtual environment
echo ""
echo "✓ Activating virtual environment..."
source "$VENV_PATH/bin/activate"

# Install/update dependencies
echo ""
echo "✓ Installing dependencies..."
cd "$BACKEND_DIR"
pip install -q -r requirements.txt
if [ $? -ne 0 ]; then
    echo "✗ Failed to install dependencies"
    exit 1
fi
echo "  Dependencies installed"

# Check for .env file
echo ""
echo "✓ Checking environment configuration..."
ENV_FILE="$BACKEND_DIR/.env"
if [ ! -f "$ENV_FILE" ]; then
    echo "  ⚠ .env file not found in backend/"
    echo "  Please add AWS credentials to backend/.env"
else
    echo "  .env file found"
fi

# Start backend in background
echo ""
echo "✓ Starting Backend (Flask)..."
echo "  Running on http://localhost:5000"
cd "$BACKEND_DIR"
python app.py > /tmp/cloud_storage_backend.log 2>&1 &
BACKEND_PID=$!
echo "  Backend PID: $BACKEND_PID"

# Give backend time to start
sleep 2

# Verify backend is running
if kill -0 $BACKEND_PID 2>/dev/null; then
    echo "  ✓ Backend is running"
else
    echo "  ✗ Backend failed to start - check /tmp/cloud_storage_backend.log"
fi

# Start frontend in background
echo ""
echo "✓ Starting Frontend (Static Server)..."
echo "  Running on http://localhost:8000"
cd "$FRONTEND_DIR"
python3 -m http.server 8000 > /tmp/cloud_storage_frontend.log 2>&1 &
FRONTEND_PID=$!
echo "  Frontend PID: $FRONTEND_PID"

# Give frontend time to start
sleep 1

# Display summary
echo ""
echo "================================"
echo "✓ Application Started Successfully!"
echo "================================"
echo ""
echo "📱 Frontend:  http://localhost:8000"
echo "⚙️  Backend:   http://localhost:5000"
echo ""
echo "Process IDs:"
echo "  Backend:  $BACKEND_PID"
echo "  Frontend: $FRONTEND_PID"
echo ""
echo "📝 Tips:"
echo "  • Open http://localhost:8000 in your browser"
echo "  • Logs:"
echo "    - Frontend: tail -f /tmp/cloud_storage_frontend.log"
echo "    - Backend:  tail -f /tmp/cloud_storage_backend.log"
echo "  • To stop: kill $BACKEND_PID $FRONTEND_PID"
echo ""

# Try to open browser
if command -v xdg-open &> /dev/null; then
    xdg-open "http://localhost:8000"
elif command -v open &> /dev/null; then
    open "http://localhost:8000"
else
    echo "  → Please open http://localhost:8000 in your browser"
fi

echo ""
echo "Press Ctrl+C to stop the servers"
echo ""

# Wait for Ctrl+C
trap "kill $BACKEND_PID $FRONTEND_PID 2>/dev/null; echo ''; echo 'Servers stopped'; exit 0" SIGINT
wait
