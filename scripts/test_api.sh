#!/bin/bash
# Quick API Test Script

echo "🧪 Testing Vector Search API..."

API_BASE="http://localhost:8000"

# Test health
echo "📊 Testing health endpoint..."
curl -s "$API_BASE/health" | python -m json.tool

echo ""
echo "🔍 Testing search endpoint..."
curl -s "$API_BASE/search?q=fantasy%20adventure&k=3" | python -m json.tool

echo ""
echo "✅ Basic tests complete!"
