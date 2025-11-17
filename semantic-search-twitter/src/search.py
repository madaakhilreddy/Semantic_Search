"""Search implementation - retrieves and ranks results."""

from typing import List, Dict, Tuple
import numpy as np
from .embedder import Embedder
from .indexer import FAISSIndexer


class SemanticSearch:
    """Performs semantic search using embeddings and vector index."""
    
    def __init__(self, embedder: Embedder, indexer: FAISSIndexer):
        """
        Initialize semantic search.
        
        Args:
            embedder: Embedder instance
            indexer: FAISSIndexer instance
        """
        self.embedder = embedder
        self.indexer = indexer
    
    def search(self, query: str, k: int = 5, threshold: float = None) -> List[Dict]:
        """
        Search for similar documents.
        
        Args:
            query: Search query string
            k: Number of results to return
            threshold: Minimum similarity threshold (optional)
        
        Returns:
            List of result dictionaries
        """
        # Generate query embedding
        query_embedding = self.embedder.embed_text(query)
        
        # Search index
        distances, metadata = self.indexer.search(query_embedding, k=k)
        
        # Format results
        results = []
        for distance, meta in zip(distances, metadata):
            # Convert L2 distance to similarity score (0-1 range)
            similarity = 1 / (1 + distance)
            
            if threshold is None or similarity >= threshold:
                result = {
                    **meta,
                    "similarity": similarity,
                    "distance": distance
                }
                results.append(result)
        
        return results
    
    def search_with_context(self, query: str, k: int = 5, context_radius: int = 1) -> List[Dict]:
        """
        Search with context from surrounding chunks.
        
        Args:
            query: Search query string
            k: Number of results to return
            context_radius: Number of surrounding chunks to include
        
        Returns:
            List of enriched result dictionaries
        """
        results = self.search(query, k=k)
        
        # Add context from surrounding chunks
        for result in results:
            result['context'] = self._get_context_chunks(
                result['source'],
                result['chunk_index'],
                context_radius
            )
        
        return results
    
    def _get_context_chunks(self, source: str, chunk_index: int, radius: int) -> Dict[str, str]:
        """Get surrounding chunks for context."""
        context = {"before": [], "after": []}
        
        for meta in self.indexer.metadata:
            if meta['source'] == source:
                idx = meta.get('chunk_index', -1)
                if idx != -1:
                    if chunk_index - radius <= idx < chunk_index:
                        context['before'].append(meta['text'])
                    elif chunk_index < idx <= chunk_index + radius:
                        context['after'].append(meta['text'])
        
        return context


def batch_search(searcher: SemanticSearch, queries: List[str], k: int = 5) -> Dict[str, List[Dict]]:
    """
    Perform batch search for multiple queries.
    
    Args:
        searcher: SemanticSearch instance
        queries: List of query strings
        k: Number of results per query
    
    Returns:
        Dictionary mapping queries to results
    """
    results = {}
    total = len(queries)
    
    for i, query in enumerate(queries):
        print(f"\rSearching {i+1}/{total}...", end='', flush=True)
        results[query] = searcher.search(query, k=k)
    
    print()  # New line
    return results
