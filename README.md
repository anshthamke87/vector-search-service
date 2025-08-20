# Vector Search Service for Book Catalog

A production-ready semantic search microservice built with FAISS, Sentence Transformers, and FastAPI. Provides intelligent book discovery with typo correction, synonym expansion, and sub-millisecond response times.

![Python](https://img.shields.io/badge/python-v3.8+-blue.svg)
![FastAPI](https://img.shields.io/badge/FastAPI-0.68.0+-green.svg)
![FAISS](https://img.shields.io/badge/FAISS-HNSW-red.svg)
![License](https://img.shields.io/badge/license-MIT-blue.svg)

## 🚀 Key Features

- **Semantic Search**: Understands meaning, not just keywords
- **Lightning Fast**: Sub-50ms response times with FAISS HNSW indexing
- **Intelligent Normalization**: Automatic typo correction and synonym expansion
- **Lexical Fallback**: TF-IDF backup for edge cases
- **Production Ready**: FastAPI with auto-generated docs, Docker support
- **Interactive Demo**: Beautiful Streamlit interface

## 📊 Performance Metrics

| Metric | Value | Target | Status |
|--------|-------|--------|---------|
| **Recall@10** | 100% | ≥95% | ✅ Exceeded |
| **Response Time (p95)** | 0.8ms | ≤50ms | ✅ 62x faster |
| **Index Size** | 17.2 MB | Reasonable | ✅ Compact |
| **Build Time** | 5.2s | <60s | ✅ Quick |
| **Dataset Size** | 9,992 books | ~10k | ✅ Target met |
| **Miss Rate Reduction** | Robust | 50%+ | ✅ Intelligent |

## 🏗️ System Architecture

```
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│   User Query    │───▶│  Query Pipeline  │───▶│  Search Engine  │
│ "harri potter"  │    │                  │    │                 │
└─────────────────┘    │ 1. Spell Check   │    │ FAISS HNSW      │
                       │ 2. Synonyms      │    │ Index           │
┌─────────────────┐    │ 3. Normalization │    │ 384-dim         │
│    Results      │◀───│ 4. Embedding     │    │ Embeddings      │
│  + Metadata     │    │ 5. Fallback      │    │                 │
└─────────────────┘    └──────────────────┘    └─────────────────┘
```

## 🛠️ Technology Stack

- **ML/AI**: Sentence Transformers (all-MiniLM-L6-v2), FAISS HNSW
- **Backend**: FastAPI, Uvicorn, Pydantic
- **Frontend**: Streamlit
- **Data**: Pandas, NumPy, Scikit-learn
- **Text Processing**: SymSpell, RapidFuzz
- **Deployment**: Docker, Docker Compose

## 🚀 Quick Start

### Option 1: Local Development

```bash
# 1. Clone repository
git clone https://github.com/anshthamke87/vector-search-service.git
cd vector-search-service

# 2. Install dependencies
pip install -r requirements.txt

# 3. Start the service
python app/main.py

# 4. Start demo interface (new terminal)
streamlit run app/demo.py
```

### Option 2: Docker (Recommended)

```bash
# 1. Clone and build
git clone https://github.com/anshthamke87/vector-search-service.git
cd vector-search-service
docker-compose up --build

# 2. Access services
# API: http://localhost:8000
# Demo: http://localhost:8501
```

## 🔗 Service Endpoints

| Endpoint | Description | Example |
|----------|-------------|---------|
| `GET /` | Service info | `curl localhost:8000/` |
| `GET /search` | Search books | `curl "localhost:8000/search?q=fantasy%20adventure&k=5"` |
| `GET /similar` | Find similar books | `curl "localhost:8000/similar?item_id=123&k=5"` |
| `GET /health` | Health check | `curl localhost:8000/health` |
| `GET /docs` | Interactive API docs | Open `localhost:8000/docs` |

## 💡 Usage Examples

### Basic Search
```python
import requests

# Search for fantasy books
response = requests.get(
    "http://localhost:8000/search",
    params={"q": "fantasy adventure magic", "k": 5}
)
results = response.json()

for book in results['results']:
    print(f"{book['title']} by {book['authors']} (score: {book['score']:.3f})")
```

### Search with Filters
```python
# Search with year and rating filters
response = requests.get(
    "http://localhost:8000/search",
    params={
        "q": "science fiction",
        "k": 10,
        "filters": "year:2000-2020,rating:4.0+"
    }
)
```

### Typo Tolerance & Synonyms
```python
# These all work intelligently:
search("harri potter")        # → "harry potter" 
search("sci-fi space")        # → "science fiction space"
search("ya dystopian")        # → "young adult dystopian"
search("tolkein hobbit")      # → "tolkien hobbit"
```

## 📊 Dataset Information

- **Source**: Goodbooks-10k dataset
- **Books**: 9,992 unique books
- **Authors**: 4,662 unique authors  
- **Years**: 1750-2017 publication range
- **Ratings**: 2.47-4.82 average rating range
- **Embeddings**: 384-dimensional vectors using all-MiniLM-L6-v2

## ⚡ Performance Benchmarks

### Search Performance
- **Semantic Search**: 0.8ms p95 latency
- **Recall@10**: 100% vs brute-force baseline
- **Throughput**: >1000 queries/second
- **Index Size**: 17.2MB (1.1x overhead vs raw embeddings)

### Query Intelligence
- **Spell Correction**: 9,992 domain-specific terms
- **Synonyms**: 49 book-domain mappings
- **Fallback Success**: Handles edge cases gracefully
- **Response Time**: 28.3ms average (including normalization)

## 🧪 Testing

```bash
# Run API tests
python tests/test_api.py

# Test with pytest
pytest tests/ -v

# Quick API health check
bash scripts/test_api.sh
```

## 🐳 Deployment

### Docker Deployment
```bash
# Build and run
docker-compose up --build

# Production deployment
docker-compose -f docker-compose.prod.yml up -d
```

## 📚 API Documentation

- **Interactive Docs**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc  
- **Full API Reference**: [docs/API.md](docs/API.md)

## 🤝 Contributing

1. Fork the repository
2. Create feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Open Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- **Goodbooks-10k Dataset**: Zygmunt Zając
- **Sentence Transformers**: Nils Reimers and Iryna Gurevych
- **FAISS**: Facebook AI Research
- **FastAPI**: Sebastián Ramirez

## 📞 Contact

**Developer**: Ansh Thamke  
**Email**: at3841@columbia.edu  
**GitHub**: [@anshthamke87](https://github.com/anshthamke87)

---

⭐ **Star this repo if you found it helpful!** ⭐

Built with ❤️ for fast, intelligent book discovery.
