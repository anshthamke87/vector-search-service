# FastAPI Vector Search Service
# Main application file

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import List, Dict, Any, Optional
import pickle
import json
import time
from datetime import datetime
import uvicorn

# Load the search engine
print("🔄 Loading search engine...")
try:
    with open('artifacts/search_engine.pkl', 'rb') as f:
        search_engine = pickle.load(f)
    print("✓ Search engine loaded successfully")
except Exception as e:
    print(f"❌ Error loading search engine: {e}")
    search_engine = None

# FastAPI app
app = FastAPI(
    title="Vector Search Service",
    description="Semantic book search with typo correction and synonym expansion",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# =============================================================================
# REQUEST/RESPONSE MODELS
# =============================================================================

class BookResult(BaseModel):
    """Individual book search result"""
    book_id: int
    title: str
    authors: str
    score: float
    year: Optional[int] = None
    rating: Optional[float] = None

class SearchResponse(BaseModel):
    """Search endpoint response"""
    query: str
    normalized_query: str
    transformations: List[str]
    search_type: str
    num_results: int
    timings: Dict[str, float]
    results: List[BookResult]
    timestamp: str

class SimilarResponse(BaseModel):
    """Similar books endpoint response"""
    book_id: int
    source_book: Dict[str, Any]
    num_results: int
    timings: Dict[str, float]
    results: List[BookResult]
    timestamp: str

class HealthResponse(BaseModel):
    """Health check response"""
    status: str
    version: str
    search_engine_loaded: bool
    total_books: int
    timestamp: str

# =============================================================================
# UTILITY FUNCTIONS
# =============================================================================

def validate_search_engine():
    """Ensure search engine is loaded"""
    if search_engine is None:
        raise HTTPException(
            status_code=503,
            detail="Search engine not loaded. Please check server configuration."
        )

def parse_filters(filters: Optional[str]) -> Dict[str, Any]:
    """Parse filter string into dictionary"""
    if not filters:
        return {}
    
    parsed_filters = {}
    try:
        # Expected format: "author:Tolkien,year:1990-2020,rating:4.0+"
        for filter_item in filters.split(','):
            if ':' in filter_item:
                key, value = filter_item.split(':', 1)
                key = key.strip()
                value = value.strip()
                
                if key == 'year' and '-' in value:
                    # Year range
                    start, end = value.split('-')
                    parsed_filters['year_range'] = [int(start), int(end)]
                elif key == 'rating' and value.endswith('+'):
                    # Minimum rating
                    parsed_filters['min_rating'] = float(value[:-1])
                else:
                    # Simple string filter
                    parsed_filters[key] = value
                    
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Invalid filter format: {e}")
    
    return parsed_filters

def apply_filters(results: List[Dict], filters: Dict[str, Any]) -> List[Dict]:
    """Apply filters to search results"""
    if not filters:
        return results
    
    filtered_results = []
    
    for result in results:
        include = True
        
        # Author filter
        if 'author' in filters:
            author_filter = filters['author'].lower()
            if author_filter not in result['authors'].lower():
                include = False
        
        # Year range filter
        if 'year_range' in filters and result['year']:
            start_year, end_year = filters['year_range']
            if not (start_year <= result['year'] <= end_year):
                include = False
        
        # Minimum rating filter
        if 'min_rating' in filters and result['rating']:
            if result['rating'] < filters['min_rating']:
                include = False
        
        if include:
            filtered_results.append(result)
    
    return filtered_results

# =============================================================================
# API ENDPOINTS
# =============================================================================

@app.get("/", response_model=Dict[str, str])
async def root():
    """Root endpoint with basic info"""
    return {
        "service": "Vector Search Service",
        "version": "1.0.0",
        "description": "Semantic book search with intelligent normalization",
        "endpoints": {
            "search": "/search?q=fantasy+adventure&k=10",
            "similar": "/similar?item_id=123&k=5",
            "health": "/health",
            "docs": "/docs"
        }
    }

@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint"""
    validate_search_engine()
    
    return HealthResponse(
        status="healthy",
        version="1.0.0",
        search_engine_loaded=search_engine is not None,
        total_books=len(search_engine.metadata_df) if search_engine else 0,
        timestamp=datetime.now().isoformat()
    )

@app.get("/search", response_model=SearchResponse)
async def search_books(
    q: str = Query(..., description="Search query", example="fantasy adventure magic"),
    k: int = Query(10, ge=1, le=50, description="Number of results to return"),
    filters: Optional[str] = Query(None, description="Filters: author:Tolkien,year:1990-2020,rating:4.0+")
):
    """
    Search for books using semantic similarity with intelligent query normalization.
    
    Features:
    - Semantic search using embeddings
    - Automatic typo correction
    - Synonym expansion
    - Lexical fallback for edge cases
    """
    validate_search_engine()
    
    try:
        # Parse filters
        parsed_filters = parse_filters(filters)
        
        # Perform search
        search_result = search_engine.search(q, k=k*2)  # Get extra results for filtering
        
        # Apply filters
        filtered_results = apply_filters(search_result['results'], parsed_filters)
        
        # Limit to requested number
        final_results = filtered_results[:k]
        
        # Convert to response format
        book_results = [BookResult(**book) for book in final_results]
        
        return SearchResponse(
            query=search_result['query'],
            normalized_query=search_result['normalized_query'],
            transformations=search_result['transformations'],
            search_type=search_result['search_type'],
            num_results=len(book_results),
            timings=search_result['timings'],
            results=book_results,
            timestamp=datetime.now().isoformat()
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Search error: {str(e)}")

@app.get("/similar", response_model=SimilarResponse)
async def find_similar_books(
    item_id: int = Query(..., description="Book ID to find similar books for"),
    k: int = Query(5, ge=1, le=20, description="Number of similar books to return")
):
    """
    Find books similar to a given book using vector similarity.
    """
    validate_search_engine()
    
    try:
        start_time = time.time()
        
        # Find the source book
        source_book_row = search_engine.metadata_df[search_engine.metadata_df['book_id'] == item_id]
        if source_book_row.empty:
            raise HTTPException(status_code=404, detail=f"Book with ID {item_id} not found")
        
        source_book = source_book_row.iloc[0]
        source_idx = source_book_row.index[0]
        
        # Get embedding for this book
        book_embedding = np.load('artifacts/embeddings.npy')[source_idx]
        
        # Search for similar books (k+1 to exclude the source book itself)
        similarities, indices = search_engine.index.search(
            book_embedding.reshape(1, -1), k + 1
        )
        
        # Format results (exclude the source book)
        results = []
        for idx, sim in zip(indices[0], similarities[0]):
            if idx != source_idx:  # Skip the source book itself
                book = search_engine.metadata_df.iloc[idx]
                results.append({
                    'book_id': book['book_id'],
                    'title': book['title'],
                    'authors': book['authors'],
                    'score': float(sim),
                    'year': int(book['original_publication_year']) if pd.notna(book['original_publication_year']) else None,
                    'rating': float(book['average_rating']) if pd.notna(book['average_rating']) else None
                })
                
                if len(results) >= k:  # Got enough results
                    break
        
        total_time = time.time() - start_time
        
        # Convert to response format
        book_results = [BookResult(**book) for book in results]
        
        return SimilarResponse(
            book_id=item_id,
            source_book={
                'book_id': source_book['book_id'],
                'title': source_book['title'],
                'authors': source_book['authors'],
                'year': int(source_book['original_publication_year']) if pd.notna(source_book['original_publication_year']) else None,
                'rating': float(source_book['average_rating']) if pd.notna(source_book['average_rating']) else None
            },
            num_results=len(book_results),
            timings={'total_ms': total_time * 1000},
            results=book_results,
            timestamp=datetime.now().isoformat()
        )
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Similar search error: {str(e)}")

@app.get("/stats")
async def get_stats():
    """Get search service statistics"""
    validate_search_engine()
    
    try:
        # Load dataset stats
        with open('artifacts/dataset_stats.json', 'r') as f:
            dataset_stats = json.load(f)
        
        # Load index metadata
        with open('indices/faiss_hnsw/metadata.json', 'r') as f:
            index_stats = json.load(f)
        
        return {
            "dataset": {
                "total_books": dataset_stats.get('total_items', 0),
                "unique_authors": dataset_stats.get('unique_authors', 0),
                "year_range": dataset_stats.get('year_range', []),
                "rating_range": dataset_stats.get('rating_range', [])
            },
            "index": {
                "type": index_stats.get('index_type', 'HNSW'),
                "dimension": index_stats.get('dimension', 384),
                "size_mb": index_stats.get('index_size_mb', 0),
                "build_time_seconds": index_stats.get('build_time_seconds', 0)
            },
            "model": {
                "name": "sentence-transformers/all-MiniLM-L6-v2",
                "dimension": 384
            }
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Stats error: {str(e)}")

# =============================================================================
# DEVELOPMENT SERVER
# =============================================================================

if __name__ == "__main__":
    print("🚀 Starting FastAPI development server...")
    print("📍 API will be available at: http://localhost:8000")
    print("📖 Interactive docs at: http://localhost:8000/docs")
    
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
