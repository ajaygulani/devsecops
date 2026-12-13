#!/bin/bash

# Start all microservices for the ShopMicro application
# Each service runs in the background with output redirected to a log file

echo "Starting ShopMicro microservices..."

# Clean up any previous log files
rm -f search-service.log cart-service.log frontend.log

# Start Search Service
echo "Starting Search Service on port 5001..."
cd search-service
if [ ! -d "venv" ]; then
    echo "Creating virtual environment for search-service..."
    python3 -m venv venv
    source venv/bin/activate
    pip install -r requirements.txt
else
    source venv/bin/activate
fi
python app.py > ../search-service.log 2>&1 &
SEARCH_PID=$!
echo "Search Service started (PID: $SEARCH_PID)"
cd ..

# Start Cart Service
echo "Starting Cart Service on port 5002..."
cd cart-service
if [ ! -d "venv" ]; then
    echo "Creating virtual environment for cart-service..."
    python3 -m venv venv
    source venv/bin/activate
    pip install -r requirements.txt
else
    source venv/bin/activate
fi
python app.py > ../cart-service.log 2>&1 &
CART_PID=$!
echo "Cart Service started (PID: $CART_PID)"
cd ..

# Give services time to start
sleep 2

# Start Frontend
echo "Starting Frontend on port 8000..."
cd frontend
python3 -m http.server 8000 > ../frontend.log 2>&1 &
FRONTEND_PID=$!
echo "Frontend started (PID: $FRONTEND_PID)"
cd ..

echo ""
echo "=========================================="
echo "All services started!"
echo "=========================================="
echo "Search Service:  http://localhost:5001  (PID: $SEARCH_PID)"
echo "Cart Service:    http://localhost:5002  (PID: $CART_PID)"
echo "Frontend:        http://localhost:8000  (PID: $FRONTEND_PID)"
echo ""
echo "Process IDs saved to .pids file"
echo "$SEARCH_PID $CART_PID $FRONTEND_PID" > .pids
echo ""
echo "To stop all services, run: ./stop-all.sh"
echo "To view logs: tail -f search-service.log cart-service.log frontend.log"
echo ""
echo "Open http://localhost:8000 in your browser"
