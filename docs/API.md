# Vector Search API Documentation

## Overview

The Vector Search API provides intelligent semantic search capabilities for a book catalog with advanced features including:

- **Semantic search** using sentence transformers
- **Typo correction** with domain-specific spell checking
- **Synonym expansion** for natural language queries
- **Lexical fallback** for edge cases
- **Similarity search** for book recommendations

## Base URL

```
http://localhost:8000
```

## Authentication

No authentication required for this demo version.

## Endpoints

### 1. Health Check

**GET** `/health`

Check API health and system status.

**Response:**
```json
{
  "status": "healthy",
  "version": "1.0.0",
  "search_engine_loaded": true,
  "total_books": 9992,
  "timestamp": "2024-01-01T12:00:00"
}
```

### 2. Search Books

**GET** `/search`

Search for books using semantic similarity with intelligent normalization.

**Parameters:**
- `q` (required): Search query string
- `k` (optional): Number of results (1-50, default: 10)
- `filters` (optional): Filter string (see filtering section)

**Example:**
```
GET /search?q=fantasy%20adventure%20magic&k=5
```

**Response:**
```json
{
  "query": "fantasy adventure magic",
  "normalized_query": "fantasy adventure magic",
  "transformations": [],
  "search_type": "semantic",
  "num_results": 5,
  "timings": {
    "normalize_ms": 1.2,
    "semantic_ms": 8.4,
    "fallback_ms": 0.0,
    "total_ms": 9.6
  },
  "results": [
    {
      "book_id": 123,
      "title": "The Name of the Wind",
      "authors": "Patrick Rothfuss",
      "score": 0.847,
      "year": 2007,
      "rating": 4.55
    }
  ],
  "timestamp": "2024-01-01T12:00:00"
}
```

### 3. Find Similar Books

**GET** `/similar`

Find books similar to a given book using vector similarity.

**Parameters:**
- `item_id` (required): Book ID to find similar books for
- `k` (optional): Number of similar books (1-20, default: 5)

**Example:**
```
GET /similar?item_id=123&k=5
```

**Response:**
```json
{
  "book_id": 123,
  "source_book": {
    "book_id": 123,
    "title": "The Name of the Wind",
    "authors": "Patrick Rothfuss",
    "year": 2007,
    "rating": 4.55
  },
  "num_results": 5,
  "timings": {
    "total_ms": 12.3
  },
  "results": [
    {
      "book_id": 456,
      "title": "The Way of Kings",
      "authors": "Brandon Sanderson",
      "score": 0.789,
      "year": 2010,
      "rating": 4.65
    }
  ],
  "timestamp": "2024-01-01T12:00:00"
}
```

### 4. Get Statistics

**GET** `/stats`

Get search service and dataset statistics.

**Response:**
```json
{
  "dataset": {
    "total_books": 9992,
    "unique_authors": 4662,
    "year_range": [1750, 2017],
    "rating_range": [2.47, 4.82]
  },
  "index": {
    "type": "HNSW",
    "dimension": 384,
    "size_mb": 17.2,
    "build_time_seconds": 5.22
  },
  "model": {
    "name": "sentence-transformers/all-MiniLM-L6-v2",
    "dimension": 384
  }
}
```

## Filtering

Filters can be applied to search results using the `filters` parameter:

**Format:** `key:value,key:value`

**Available filters:**
- `author:AuthorName` - Filter by author name (partial match)
- `year:YYYY-YYYY` - Filter by publication year range
- `rating:X.X+` - Filter by minimum rating

**Examples:**
```
filters=author:Tolkien
filters=year:2000-2020,rating:4.0+
filters=author:Stephen King,year:1980-2000
```

## Query Intelligence

The system automatically processes queries through several intelligence layers:

### 1. Typo Correction
- `harri potter` → `harry potter`
- `tolkein` → `tolkien`
- `sciene fiction` → `science fiction`

### 2. Synonym Expansion
- `sci-fi` → `science fiction`
- `ya` → `young adult`
- `rom-com` → `romantic comedy`
- `ai` → `artificial intelligence`

### 3. Lexical Fallback
When semantic search fails (low scores), the system automatically falls back to TF-IDF keyword matching.

## Error Handling

### Error Response Format
```json
{
  "detail": "Error description"
}
```

### Common Error Codes
- `400 Bad Request` - Invalid parameters
- `404 Not Found` - Book ID not found
- `500 Internal Server Error` - Search engine error
- `503 Service Unavailable` - Search engine not loaded

## Performance

- **Typical response time:** 10-50ms
- **Search accuracy:** >95% recall vs brute force
- **Concurrent requests:** Supports multiple simultaneous searches
- **Index size:** ~17MB for 10k books

## Rate Limiting

No rate limiting in demo version. Production deployment should implement appropriate rate limiting.

## Examples

### Python Client Example

```python
import requests

# Basic search
response = requests.get(
    "http://localhost:8000/search",
    params={"q": "fantasy adventure", "k": 5}
)
results = response.json()

# Search with filters
response = requests.get(
    "http://localhost:8000/search",
    params={
        "q": "science fiction",
        "k": 10,
        "filters": "year:1990-2020,rating:4.0+"
    }
)

# Find similar books
response = requests.get(
    "http://localhost:8000/similar",
    params={"item_id": 123, "k": 5}
)
```

### JavaScript Client Example

```javascript
// Basic search
const searchBooks = async (query, k = 10) => {
  const response = await fetch(
    `http://localhost:8000/search?q=${encodeURIComponent(query)}&k=${k}`
  );
  return await response.json();
};

// Usage
searchBooks("fantasy magic").then(results => {
  console.log(results);
});
```

## Interactive Documentation

Visit `http://localhost:8000/docs` for interactive API documentation with Swagger UI.
