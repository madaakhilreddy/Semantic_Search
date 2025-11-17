"""Vector index management - creates and loads FAISS indices."""

import os
import json
import numpy as np
import faiss
from typing import List, Dict, Optional, Tuple


class FAISSIndexer:
    """Creates and manages FAISS vector indices."""
    
    def __init__(self, embedding_dim: int = 384):
        """
        Initialize indexer.
        
        Args:
            embedding_dim: Dimension of embeddings
        """
        self.embedding_dim = embedding_dim
        self.index = None
        self.metadata = []
    
    def build_index(self, embeddings: np.ndarray, metadata: List[Dict]) -> None:
        """
        Build FAISS index from embeddings.
        
        Args:
            embeddings: Array of embeddings (N, embedding_dim)
            metadata: List of metadata dicts for each embedding
        """
        if embeddings.shape[1] != self.embedding_dim:
            raise ValueError(f"Embedding dimension mismatch: {embeddings.shape[1]} != {self.embedding_dim}")
        
        # Create index
        self.index = faiss.IndexFlatL2(self.embedding_dim)
        
        # Add embeddings
        embeddings_float32 = embeddings.astype(np.float32)
        self.index.add(embeddings_float32)
        
        # Store metadata
        self.metadata = metadata
        
        print(f"Index built with {self.index.ntotal} vectors")
    
    def search(self, query_embedding: np.ndarray, k: int = 5) -> Tuple[List[float], List[Dict]]:
        """
        Search for top-k similar vectors.
        
        Args:
            query_embedding: Query embedding vector
            k: Number of results to return
        
        Returns:
            Tuple of (distances, metadata_list)
        """
        if self.index is None:
            raise ValueError("Index not built. Call build_index first.")
        
        query_embedding = query_embedding.astype(np.float32).reshape(1, -1)
        distances, indices = self.index.search(query_embedding, k)
        
        distances = distances[0].tolist()
        results_metadata = [self.metadata[i] for i in indices[0] if i < len(self.metadata)]
        
        return distances, results_metadata
    
    def save(self, index_path: str, metadata_path: str) -> None:
        """
        Save index and metadata to disk.
        
        Args:
            index_path: Path to save FAISS index
            metadata_path: Path to save metadata JSON
        """
        if self.index is None:
            raise ValueError("No index to save")
        
        os.makedirs(os.path.dirname(index_path), exist_ok=True)
        
        faiss.write_index(self.index, index_path)
        with open(metadata_path, 'w', encoding='utf-8') as f:
            json.dump(self.metadata, f, indent=2)
        
        print(f"Index saved to {index_path}")
        print(f"Metadata saved to {metadata_path}")
    
    def load(self, index_path: str, metadata_path: str) -> None:
        """
        Load index and metadata from disk.
        
        Args:
            index_path: Path to load FAISS index
            metadata_path: Path to load metadata JSON
        """
        if not os.path.exists(index_path):
            raise FileNotFoundError(f"Index file not found: {index_path}")
        
        self.index = faiss.read_index(index_path)
        
        with open(metadata_path, 'r', encoding='utf-8') as f:
            self.metadata = json.load(f)
        
        print(f"Index loaded from {index_path}")
        print(f"Metadata loaded from {metadata_path}")
    
    def is_loaded(self) -> bool:
        """Check if index is loaded."""
        return self.index is not None


def create_index_from_chunks(embeddings: np.ndarray, chunks: List[Dict], 
                            index_path: str, metadata_path: str) -> FAISSIndexer:
    """
    Create and save index from chunks and embeddings.
    
    Args:
        embeddings: Array of embeddings
        chunks: List of chunk dictionaries
        index_path: Path to save index
        metadata_path: Path to save metadata
    
    Returns:
        FAISSIndexer instance
    """
    indexer = FAISSIndexer(embedding_dim=embeddings.shape[1])
    indexer.build_index(embeddings, chunks)
    indexer.save(index_path, metadata_path)
    return indexer
