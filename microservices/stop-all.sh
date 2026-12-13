#!/bin/bash

# Stop all microservices for the ShopMicro application

echo "Stopping ShopMicro microservices..."

if [ -f ".pids" ]; then
    PIDS=$(cat .pids)
    for PID in $PIDS; do
        if ps -p $PID > /dev/null; then
            echo "Killing process $PID..."
            kill $PID
        fi
    done
    rm .pids
    echo "All services stopped."
else
    echo "No .pids file found. Searching for processes manually..."
    
    # Try to find and kill the processes by port
    lsof -ti:5001 | xargs kill -9 2>/dev/null && echo "Stopped search service (port 5001)"
    lsof -ti:5002 | xargs kill -9 2>/dev/null && echo "Stopped cart service (port 5002)"
    lsof -ti:8000 | xargs kill -9 2>/dev/null && echo "Stopped frontend (port 8000)"
fi

echo "Done."
