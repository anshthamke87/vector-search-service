#!/bin/bash
# Vector Search Service Startup Script

echo "🚀 Starting Vector Search Service..."

# Check if artifacts exist
if [ ! -f "artifacts/search_engine.pkl" ]; then
    echo "❌ Error: Search engine not found. Please run phases 1-3 first."
    exit 1
fi

# Start FastAPI server
echo "📡 Starting API server..."
python -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload &
API_PID=$!

# Wait for API to start
sleep 5

# Check if API is running
if curl -f http://localhost:8000/health > /dev/null 2>&1; then
    echo "✅ API server started successfully"
    echo "📖 API documentation: http://localhost:8000/docs"
    echo "📊 Health check: http://localhost:8000/health"
    
    # Start Streamlit demo
    echo "🎨 Starting Streamlit demo..."
    streamlit run app/demo.py --server.port 8501 &
    DEMO_PID=$!
    
    echo "✅ Demo interface: http://localhost:8501"
    echo ""
    echo "🎯 Service is ready!"
    echo "Press Ctrl+C to stop all services"
    
    # Wait for interrupt
    trap "echo 'Stopping services...'; kill $API_PID $DEMO_PID; exit" INT
    wait
    
else
    echo "❌ Failed to start API server"
    kill $API_PID
    exit 1
fi
