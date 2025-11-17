"""Embedding generation module - creates vector representations of text."""

from typing import List, Optional
import numpy as np
from sentence_transformers import SentenceTransformer
import os


class Embedder:
    """Generates embeddings using sentence transformers."""
    
    def __init__(self, model_name: str = "all-MiniLM-L6-v2"):
        """
        Initialize embedder with a sentence transformer model.
        
        Args:
            model_name: Name of the sentence transformer model to use
        """
        self.model_name = model_name
        self.model = SentenceTransformer(model_name)
        self.embedding_dim = self.model.get_sentence_embedding_dimension()
    
    def embed_text(self, text: str) -> np.ndarray:
        """
        Generate embedding for a single text.
        
        Args:
            text: Text to embed
        
        Returns:
            Embedding as numpy array
        """
        embedding = self.model.encode(text, convert_to_numpy=True)
        return embedding / np.linalg.norm(embedding)  # Normalize
    
    def embed_texts(self, texts: List[str], batch_size: int = 32, show_progress: bool = True) -> np.ndarray:
        """
        Generate embeddings for multiple texts.
        
        Args:
            texts: List of texts to embed
            batch_size: Batch size for processing
            show_progress: Whether to show progress bar
        
        Returns:
            Array of embeddings (N, embedding_dim)
        """
        embeddings = self.model.encode(
            texts,
            batch_size=batch_size,
            show_progress_bar=show_progress,
            convert_to_numpy=True
        )
        
        # Normalize embeddings
        norms = np.linalg.norm(embeddings, axis=1, keepdims=True)
        embeddings = embeddings / norms
        
        return embeddings
    
    def embed_chunks(self, chunks: List[dict], show_progress: bool = True) -> np.ndarray:
        """
        Generate embeddings for a list of chunk dictionaries.
        
        Args:
            chunks: List of chunk dicts with 'text' field
            show_progress: Whether to show progress bar
        
        Returns:
            Array of embeddings
        """
        texts = [chunk["text"] for chunk in chunks]
        return self.embed_texts(texts, show_progress=show_progress)


def get_available_models() -> List[str]:
    """Get list of recommended embedding models."""
    return [
        "all-MiniLM-L6-v2",      # Fast, good quality, 384 dims
        "all-mpnet-base-v2",     # Better quality, slower, 768 dims
        "paraphrase-MiniLM-L6-v2", # Good for paraphrase, 384 dims
        "multi-qa-MiniLM-L6-cos-v1", # For Q&A tasks, 384 dims
    ]
