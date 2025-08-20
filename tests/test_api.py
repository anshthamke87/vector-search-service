# API Test Suite
# Comprehensive tests for the Vector Search API

import pytest
import requests
import time
from typing import Dict, Any

# Test configuration
API_BASE = "http://localhost:8000"
TIMEOUT = 10

class TestVectorSearchAPI:
    """Test suite for Vector Search API"""
    
    def test_health_check(self):
        """Test health check endpoint"""
        response = requests.get(f"{API_BASE}/health", timeout=TIMEOUT)
        assert response.status_code == 200
        
        data = response.json()
        assert data["status"] == "healthy"
        assert data["search_engine_loaded"] == True
        assert data["total_books"] > 0
    
    def test_root_endpoint(self):
        """Test root endpoint"""
        response = requests.get(f"{API_BASE}/", timeout=TIMEOUT)
        assert response.status_code == 200
        
        data = response.json()
        assert "service" in data
        assert "endpoints" in data
    
    def test_basic_search(self):
        """Test basic search functionality"""
        response = requests.get(
            f"{API_BASE}/search",
            params={"q": "fantasy adventure", "k": 5},
            timeout=TIMEOUT
        )
        assert response.status_code == 200
        
        data = response.json()
        assert "results" in data
        assert data["num_results"] <= 5
        assert len(data["results"]) <= 5
        
        # Check result structure
        if data["results"]:
            result = data["results"][0]
            assert "book_id" in result
            assert "title" in result
            assert "authors" in result
            assert "score" in result
    
    def test_search_with_typos(self):
        """Test search with typos (should be corrected)"""
        response = requests.get(
            f"{API_BASE}/search",
            params={"q": "harri potter", "k": 3},
            timeout=TIMEOUT
        )
        assert response.status_code == 200
        
        data = response.json()
        # Should find results despite typo
        assert data["num_results"] > 0
        
        # Check if normalization occurred
        assert data["normalized_query"] != data["query"]
    
    def test_search_with_synonyms(self):
        """Test search with synonyms"""
        response = requests.get(
            f"{API_BASE}/search",
            params={"q": "sci-fi space", "k": 5},
            timeout=TIMEOUT
        )
        assert response.status_code == 200
        
        data = response.json()
        # Should expand synonyms
        assert "science fiction" in data["normalized_query"].lower()
    
    def test_search_with_filters(self):
        """Test search with filters"""
        response = requests.get(
            f"{API_BASE}/search",
            params={
                "q": "fantasy",
                "k": 10,
                "filters": "year:2000-2020,rating:4.0+"
            },
            timeout=TIMEOUT
        )
        assert response.status_code == 200
        
        data = response.json()
        # Check filter application
        for result in data["results"]:
            if result["year"]:
                assert 2000 <= result["year"] <= 2020
            if result["rating"]:
                assert result["rating"] >= 4.0
    
    def test_similar_books(self):
        """Test similar books functionality"""
        # First get a book ID from search
        search_response = requests.get(
            f"{API_BASE}/search",
            params={"q": "harry potter", "k": 1},
            timeout=TIMEOUT
        )
        assert search_response.status_code == 200
        
        search_data = search_response.json()
        if search_data["results"]:
            book_id = search_data["results"][0]["book_id"]
            
            # Test similar books
            similar_response = requests.get(
                f"{API_BASE}/similar",
                params={"item_id": book_id, "k": 5},
                timeout=TIMEOUT
            )
            assert similar_response.status_code == 200
            
            similar_data = similar_response.json()
            assert "source_book" in similar_data
            assert "results" in similar_data
            assert similar_data["num_results"] <= 5
    
    def test_invalid_book_id(self):
        """Test similar books with invalid ID"""
        response = requests.get(
            f"{API_BASE}/similar",
            params={"item_id": 999999, "k": 5},
            timeout=TIMEOUT
        )
        assert response.status_code == 404
    
    def test_empty_search(self):
        """Test search with empty query"""
        response = requests.get(
            f"{API_BASE}/search",
            params={"q": "", "k": 5},
            timeout=TIMEOUT
        )
        # Should handle gracefully
        assert response.status_code in [200, 400]
    
    def test_performance(self):
        """Test API response time"""
        start_time = time.time()
        response = requests.get(
            f"{API_BASE}/search",
            params={"q": "science fiction", "k": 10},
            timeout=TIMEOUT
        )
        response_time = time.time() - start_time
        
        assert response.status_code == 200
        # Should respond within reasonable time
        assert response_time < 2.0  # 2 seconds max
        
        data = response.json()
        # Check internal timing
        assert data["timings"]["total_ms"] < 1000  # 1 second internal processing
    
    def test_stats_endpoint(self):
        """Test stats endpoint"""
        response = requests.get(f"{API_BASE}/stats", timeout=TIMEOUT)
        assert response.status_code == 200
        
        data = response.json()
        assert "dataset" in data
        assert "index" in data
        assert "model" in data
        
        # Check dataset stats
        assert data["dataset"]["total_books"] > 0
        assert data["index"]["dimension"] == 384

if __name__ == "__main__":
    # Run basic smoke tests
    print("🧪 Running basic API tests...")
    
    test_api = TestVectorSearchAPI()
    
    tests = [
        ("Health Check", test_api.test_health_check),
        ("Root Endpoint", test_api.test_root_endpoint),
        ("Basic Search", test_api.test_basic_search),
        ("Search with Typos", test_api.test_search_with_typos),
        ("Stats Endpoint", test_api.test_stats_endpoint)
    ]
    
    passed = 0
    for test_name, test_func in tests:
        try:
            test_func()
            print(f"✅ {test_name}: PASSED")
            passed += 1
        except Exception as e:
            print(f"❌ {test_name}: FAILED - {e}")
    
    print(f"
📊 Test Results: {passed}/{len(tests)} tests passed")
