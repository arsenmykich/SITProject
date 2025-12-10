#!/bin/bash
# Linux/Mac script to start the ML API service

echo "Starting ML API Service..."
echo ""

# Check if Python is installed
if ! command -v python3 &> /dev/null; then
    echo "ERROR: Python 3 is not installed or not in PATH"
    echo "Please install Python 3.8+ and add it to your PATH"
    exit 1
fi

# Check if model exists
if [ ! -d "roberta_smart_moderator" ]; then
    echo "WARNING: Model directory not found!"
    echo "Please run 'python3 clasification.py' first to train and save the model."
    echo ""
    read -p "Continue anyway? (y/n): " continue
    if [ "$continue" != "y" ] && [ "$continue" != "Y" ]; then
        exit 1
    fi
fi

# Set environment variables
export MODEL_PATH=roberta_smart_moderator
export PORT=5000
export HOST=0.0.0.0

# Check if port is available (optional check)
if lsof -Pi :$PORT -sTCP:LISTEN -t >/dev/null 2>&1 ; then
    echo "WARNING: Port $PORT is already in use!"
    echo "Please stop the service using that port or change the PORT variable."
    read -p "Press Enter to continue anyway..."
fi

echo "Starting service on http://$HOST:$PORT"
echo "Press Ctrl+C to stop the service"
echo ""

python3 ml_api.py

