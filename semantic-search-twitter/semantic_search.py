#!/usr/bin/env python3
"""
Main entry point for semantic search CLI.

Usage:
    python semantic_search.py --query "how to fetch tweets"
    python semantic_search.py --build  # Build index from docs
    python semantic_search.py --query "your query" --top 10
"""

import argparse
import os
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from src.chunker import chunk_documents, TextChunker
from src.embedder import Embedder, get_available_models
from src.indexer import FAISSIndexer, create_index_from_chunks
from src.search import SemanticSearch
from src.utils import get_markdown_files, load_text_file, load_json, save_json


def build_index(docs_dir: str, output_dir: str, model_name: str = "all-MiniLM-L6-v2"):
    """Build vector index from documents."""
    print(f"🔨 Building index from {docs_dir}")
    
    # 1. Load documents
    print("📂 Loading markdown files...")
    md_files = get_markdown_files(docs_dir)
    if not md_files:
        print(f"❌ No markdown files found in {docs_dir}")
        return False
    
    print(f"   Found {len(md_files)} files")
    
    # Load file contents
    file_contents = {}
    for file_path in md_files:
        rel_path = os.path.relpath(file_path, docs_dir)
        content = load_text_file(file_path)
        if content:
            file_contents[rel_path] = content
    
    # 2. Chunk documents
    print("✂️  Chunking documents...")
    chunks = chunk_documents(file_contents, chunk_size=500, overlap=100)
    print(f"   Created {len(chunks)} chunks")
    
    # 3. Generate embeddings
    print(f"🧠 Generating embeddings with {model_name}...")
    embedder = Embedder(model_name=model_name)
    embeddings = embedder.embed_chunks(chunks)
    print(f"   Generated {len(embeddings)} embeddings ({embeddings.shape[1]} dims)")
    
    # 4. Build and save index
    print("📊 Building FAISS index...")
    index_path = os.path.join(output_dir, "index.faiss")
    metadata_path = os.path.join(output_dir, "metadata.json")
    
    indexer = create_index_from_chunks(embeddings, chunks, index_path, metadata_path)
    
    print("✅ Index built and saved!")
    return True


def search_index(query: str, output_dir: str, top_k: int = 5, model_name: str = "all-MiniLM-L6-v2", output_json: bool = False):
    """Search the vector index."""
    print(f"\n🔍 Searching for: '{query}'")
    
    # Load index
    index_path = os.path.join(output_dir, "index.faiss")
    metadata_path = os.path.join(output_dir, "metadata.json")
    
    if not os.path.exists(index_path) or not os.path.exists(metadata_path):
        print("❌ Index not found. Build it first with --build")
        return False
    
    print("⏳ Loading index...")
    embedder = Embedder(model_name=model_name)
    indexer = FAISSIndexer(embedding_dim=embedder.embedding_dim)
    indexer.load(index_path, metadata_path)
    
    # Perform search
    searcher = SemanticSearch(embedder, indexer)
    results = searcher.search(query, k=top_k)
    
    if output_json:
        # Output in JSON format
        import json
        results_dict = {
            "query": query,
            "total_results": len(results),
            "results": []
        }
        
        for i, result in enumerate(results, 1):
            # Extract side heading from text (first few words with a colon or hashtag)
            text = result['text']
            lines = text.split('\n')
            side_heading = lines[0][:50] if lines else "N/A"
            
            result_item = {
                "rank": i,
                "similarity_score": round(result['similarity'], 3),
                "source_file": result['source'],
                "chunk_id": result['id'],
                "chunk_index": result['chunk_index'],
                "side_heading": side_heading,
                "full_text": text,
                "text_preview": text[:150] + "..." if len(text) > 150 else text
            }
            results_dict["results"].append(result_item)
        
        print(json.dumps(results_dict, indent=2))
    else:
        # Display results in formatted text
        print(f"\n📋 Top {len(results)} results:\n")
        for i, result in enumerate(results, 1):
            print(f"{i}. [{result['similarity']:.3f}] {result['source']} (chunk {result['chunk_index']})")
            print(f"   {result['text'][:100]}...")
            print()
    
    return True


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description="Semantic search on Twitter API documentation"
    )
    
    parser.add_argument(
        "--query",
        type=str,
        help="Search query"
    )
    parser.add_argument(
        "--build",
        action="store_true",
        help="Build index from documents"
    )
    parser.add_argument(
        "--docs-dir",
        type=str,
        default="data/raw_docs",
        help="Directory with markdown documents (default: data/raw_docs)"
    )
    parser.add_argument(
        "--index-dir",
        type=str,
        default="embeddings",
        help="Directory to store index (default: embeddings)"
    )
    parser.add_argument(
        "--model",
        type=str,
        default="all-MiniLM-L6-v2",
        help=f"Embedding model (default: all-MiniLM-L6-v2)"
    )
    parser.add_argument(
        "--top",
        type=int,
        default=5,
        help="Number of results (default: 5)"
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Output results in JSON format"
    )
    parser.add_argument(
        "--models",
        action="store_true",
        help="List available embedding models"
    )
    
    args = parser.parse_args()
    
    # Show available models
    if args.models:
        print("📚 Available embedding models:")
        for model in get_available_models():
            print(f"  • {model}")
        return
    
    # Build index
    if args.build:
        build_index(args.docs_dir, args.index_dir, args.model)
        return
    
    # Search
    if args.query:
        search_index(args.query, args.index_dir, args.top, args.model, args.json)
        return
    
    # Default: show help
    parser.print_help()


if __name__ == "__main__":
    main()
