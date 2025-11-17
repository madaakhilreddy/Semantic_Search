# 🔍 Semantic Search - Twitter API Docs

A beginner-friendly Python project for semantic search over documentation using embeddings and vector indexing.

## 📋 Features

- **Document Chunking**: Splits markdown docs into overlapping chunks
- **Embeddings**: Generates vector representations using Sentence Transformers
- **Vector Indexing**: Builds FAISS indices for fast similarity search
- **CLI Interface**: Simple command-line tool for searching docs
- **Metadata Tracking**: Preserves chunk source and context information

## 🏗 Project Structure

```
semantic-search-twitter/
├── data/raw_docs/              # Place your markdown files here
├── embeddings/                 # Generated indices (created at runtime)
│   ├── index.faiss            # FAISS vector index
│   └── metadata.json          # Chunk metadata
├── src/
│   ├── chunker.py             # Document chunking
│   ├── embedder.py            # Embedding generation
│   ├── indexer.py             # FAISS index management
│   ├── search.py              # Search implementation
│   └── utils.py               # Helper functions
├── semantic_search.py         # Main CLI entry point
├── requirements.txt           # Dependencies
└── README.md                  # This file
```

## 🚀 Quick Start

### Step 1: Create Virtual Environment

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Mac/Linux
python -m venv venv
source venv/bin/activate
```

### Step 2: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 3: Add Your Documents

Place markdown files in `data/raw_docs/` directory:

```bash
# Example structure
data/raw_docs/
├── intro.md
├── api-endpoints.md
└── authentication.md
```

### Step 4: Build the Index

```bash
python semantic_search.py --build
```

Output:
```
🔨 Building index from data/raw_docs
📂 Loading markdown files...
   Found 5 files
✂️  Chunking documents...
   Created 156 chunks
🧠 Generating embeddings...
   Generated 156 embeddings (384 dims)
📊 Building FAISS index...
✅ Index built and saved!
```

### Step 5: Search!

```bash
python semantic_search.py --query "how to fetch tweets"
```

Output:
```
🔍 Searching for: 'how to fetch tweets'
⏳ Loading index...

📋 Top 5 results:

1. [0.823] api-endpoints.md (chunk 3)
   GET /2/tweets endpoint allows fetching tweets with various filters...

2. [0.756] authentication.md (chunk 1)
   Before fetching tweets, ensure you have valid Bearer token...
```

## 📚 Usage Examples

### Search with Custom Top-K

```bash
# Get top 10 results instead of 5
python semantic_search.py --query "authentication" --top 10
```

### Use Different Embedding Model

```bash
# Use larger, better-quality model
python semantic_search.py --query "rate limits" --model all-mpnet-base-v2
```

### View Available Models

```bash
python semantic_search.py --models
```

## 🔧 Configuration

Edit parameters in the respective modules:

**Chunking** (`src/chunker.py`):
```python
chunks = chunk_documents(file_contents, chunk_size=500, overlap=100)
```

**Embedding Model** (`src/embedder.py`):
```python
embedder = Embedder(model_name="all-MiniLM-L6-v2")  # Fast, 384 dims
```

**Search Results** (`semantic_search.py`):
```bash
python semantic_search.py --query "..." --top 10  # Default: 5
```

## 📦 Dependencies

| Package | Purpose |
|---------|---------|
| `faiss-cpu` | Vector similarity search |
| `sentence-transformers` | Text embeddings |
| `numpy` | Numerical operations |
| `python-dotenv` | Environment variables |
| `tqdm` | Progress bars |
| `openai` | (Optional) OpenAI embeddings |

## 🎯 How It Works

### 1. **Chunking**
Text documents are split into 500-character chunks with 100-character overlap to maintain context.

### 2. **Embeddings**
Each chunk is converted to a 384-dimensional vector using Sentence Transformers.

### 3. **Indexing**
Vectors are stored in a FAISS index optimized for fast similarity search.

### 4. **Search**
Query is embedded and compared against all chunk embeddings using L2 distance, returning the most similar chunks.

## 💡 Tips for Best Results

- **Chunk Size**: 300-800 characters works well for most documents
- **Model Selection**: Larger models (all-mpnet-base-v2) are slower but more accurate
- **Query Length**: Longer, more specific queries tend to work better
- **Document Quality**: Clean markdown and clear structure improves results

## 🛠 Troubleshooting

**"Index not found" error**
```bash
# Build the index first
python semantic_search.py --build
```

**"No markdown files found"**
- Ensure files are in `data/raw_docs/`
- Verify files have `.md` extension

**Out of memory with large documents**
- Reduce `chunk_size` parameter
- Process documents in batches
- Use CPU-optimized FAISS build

## 🚀 Next Steps

1. Add more documents to `data/raw_docs/`
2. Experiment with different embedding models
3. Adjust chunking parameters for your use case
4. Integrate into a web interface or API
5. Add filtering by metadata (source, date, etc.)

## 📝 License

MIT License - feel free to use and modify!

## 🤝 Contributing

Suggestions and improvements welcome!

---

Made with ❤️ for learning semantic search
