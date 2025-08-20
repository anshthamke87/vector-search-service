# Streamlit Demo Interface
# Interactive demo for the Vector Search Service

import streamlit as st
import requests
import json
import pandas as pd
import time
from datetime import datetime

# Page config
st.set_page_config(
    page_title="Vector Search Demo",
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
<style>
.metric-card {
    background-color: #f0f2f6;
    padding: 1rem;
    border-radius: 0.5rem;
    margin: 0.5rem 0;
}
.search-result {
    border-left: 4px solid #1f77b4;
    padding: 1rem;
    margin: 0.5rem 0;
    background-color: #fafafa;
}
</style>
""", unsafe_allow_html=True)

# Title and description
st.title("📚 Vector Search Demo")
st.markdown("**Intelligent book search with semantic understanding, typo correction, and synonym expansion**")

# Sidebar configuration
st.sidebar.header("⚙️ Search Configuration")

# API endpoint configuration
api_base = st.sidebar.text_input("API Base URL", value="http://localhost:8000")

# Check API health
def check_api_health():
    try:
        response = requests.get(f"{api_base}/health", timeout=5)
        return response.status_code == 200, response.json() if response.status_code == 200 else None
    except:
        return False, None

api_healthy, health_data = check_api_health()

if api_healthy:
    st.sidebar.success("✅ API Connected")
    if health_data:
        st.sidebar.info(f"📖 {health_data.get('total_books', 0):,} books available")
else:
    st.sidebar.error("❌ API Not Available")
    st.sidebar.info("Start the API server with: `python app/main.py`")

# Search parameters
search_k = st.sidebar.slider("Number of results", 1, 20, 10)

# Filters
st.sidebar.subheader("🔍 Filters")
author_filter = st.sidebar.text_input("Author contains")
year_start = st.sidebar.number_input("Year from", min_value=1800, max_value=2025, value=1800)
year_end = st.sidebar.number_input("Year to", min_value=1800, max_value=2025, value=2025)
min_rating = st.sidebar.slider("Minimum rating", 0.0, 5.0, 0.0, 0.1)

# Build filter string
filters = []
if author_filter:
    filters.append(f"author:{author_filter}")
if year_start != 1800 or year_end != 2025:
    filters.append(f"year:{year_start}-{year_end}")
if min_rating > 0:
    filters.append(f"rating:{min_rating}+")

filter_string = ",".join(filters) if filters else None

# Main interface
col1, col2 = st.columns([2, 1])

with col1:
    st.header("🔍 Search Books")
    
    # Search input
    search_query = st.text_input(
        "Enter your search query:",
        placeholder="Try: 'fantasy magic adventure', 'sci-fi space', 'harri potter' (with typo)",
        help="The system handles typos, synonyms, and semantic meaning!"
    )
    
    # Example queries
    st.markdown("**Quick examples:**")
    example_queries = [
        "fantasy magic wizard",
        "science fiction space",
        "young adult dystopian", 
        "romance love story",
        "mystery thriller detective",
        "biography famous person"
    ]
    
    cols = st.columns(3)
    for i, example in enumerate(example_queries):
        if cols[i % 3].button(f"📖 {example}", key=f"example_{i}"):
            search_query = example
            st.experimental_rerun()

with col2:
    st.header("📊 Quick Stats")
    
    if api_healthy and health_data:
        st.markdown(f"""
        <div class="metric-card">
        <h4>Dataset Info</h4>
        <p>📚 <strong>{health_data.get('total_books', 0):,}</strong> books</p>
        <p>🔍 <strong>Semantic search</strong> enabled</p>
        <p>🧠 <strong>AI normalization</strong> active</p>
        <p>⚡ <strong>Sub-second</strong> response</p>
        </div>
        """, unsafe_allow_html=True)

# Search execution
if search_query and api_healthy:
    with st.spinner("🔍 Searching..."):
        try:
            # Prepare request
            params = {
                "q": search_query,
                "k": search_k
            }
            if filter_string:
                params["filters"] = filter_string
            
            # Make request
            start_time = time.time()
            response = requests.get(f"{api_base}/search", params=params, timeout=10)
            request_time = (time.time() - start_time) * 1000
            
            if response.status_code == 200:
                data = response.json()
                
                # Display search info
                st.success(f"✅ Found {data['num_results']} results in {request_time:.1f}ms")
                
                # Search details
                with st.expander("🔧 Search Details"):
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        st.write("**Original Query:**", data['query'])
                        st.write("**Normalized Query:**", data['normalized_query'])
                        st.write("**Search Type:**", data['search_type'])
                    
                    with col2:
                        st.write("**Transformations:**")
                        if data['transformations']:
                            for transform in data['transformations']:
                                st.write(f"• {transform}")
                        else:
                            st.write("• No transformations needed")
                        
                        # Timing breakdown
                        st.write("**Timing Breakdown:**")
                        timings = data['timings']
                        for key, value in timings.items():
                            st.write(f"• {key}: {value:.1f}ms")
                
                # Results
                st.header("📚 Search Results")
                
                for i, book in enumerate(data['results']):
                    with st.container():
                        st.markdown(f"""
                        <div class="search-result">
                        <h4>{i+1}. {book['title']}</h4>
                        <p><strong>Author:</strong> {book['authors']}</p>
                        <p><strong>Score:</strong> {book['score']:.3f} | 
                           <strong>Year:</strong> {book['year'] or 'Unknown'} | 
                           <strong>Rating:</strong> {book['rating']:.2f if book['rating'] else 'N/A'}</p>
                        </div>
                        """, unsafe_allow_html=True)
                        
                        # Similar books button
                        if st.button(f"Find similar to '{book['title']}'", key=f"similar_{book['book_id']}"):
                            st.session_state['similar_book_id'] = book['book_id']
                
            else:
                st.error(f"❌ Search failed: {response.json().get('detail', 'Unknown error')}")
                
        except Exception as e:
            st.error(f"❌ Error: {str(e)}")

# Similar books section
if 'similar_book_id' in st.session_state and api_healthy:
    st.header("🔗 Similar Books")
    
    book_id = st.session_state['similar_book_id']
    
    with st.spinner("🔍 Finding similar books..."):
        try:
            response = requests.get(
                f"{api_base}/similar",
                params={"item_id": book_id, "k": 5},
                timeout=10
            )
            
            if response.status_code == 200:
                data = response.json()
                
                # Source book info
                source = data['source_book']
                st.info(f"📖 Finding books similar to: **{source['title']}** by {source['authors']}")
                
                # Similar books
                for i, book in enumerate(data['results']):
                    with st.container():
                        st.markdown(f"""
                        <div class="search-result">
                        <h4>{i+1}. {book['title']}</h4>
                        <p><strong>Author:</strong> {book['authors']}</p>
                        <p><strong>Similarity:</strong> {book['score']:.3f} | 
                           <strong>Year:</strong> {book['year'] or 'Unknown'} | 
                           <strong>Rating:</strong> {book['rating']:.2f if book['rating'] else 'N/A'}</p>
                        </div>
                        """, unsafe_allow_html=True)
                
                if st.button("🔄 Clear Similar Books"):
                    del st.session_state['similar_book_id']
                    st.experimental_rerun()
                    
            else:
                st.error(f"❌ Similar search failed: {response.json().get('detail', 'Unknown error')}")
                
        except Exception as e:
            st.error(f"❌ Error: {str(e)}")

# Footer
st.markdown("---")
st.markdown("**Vector Search Service Demo** | Built with Streamlit, FastAPI, FAISS, and Sentence Transformers")
