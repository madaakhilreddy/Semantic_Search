"""Text chunking module - splits documents into manageable pieces."""

from typing import List, Dict, Any
import re


class TextChunker:
    """Splits text into chunks while preserving context."""
    
    def __init__(self, chunk_size: int = 500, overlap: int = 100):
        """
        Initialize chunker.
        
        Args:
            chunk_size: Maximum characters per chunk
            overlap: Number of overlapping characters between chunks
        """
        self.chunk_size = chunk_size
        self.overlap = overlap
    
    def chunk_text(self, text: str, source: str = "unknown") -> List[Dict[str, Any]]:
        """
        Split text into overlapping chunks.
        
        Args:
            text: Text to chunk
            source: Source identifier (e.g., filename)
        
        Returns:
            List of chunk dictionaries with text and metadata
        """
        if not text or len(text) == 0:
            return []
        
        chunks = []
        sentences = self._split_sentences(text)
        current_chunk = ""
        chunk_id = 0
        
        for sentence in sentences:
            if len(current_chunk) + len(sentence) <= self.chunk_size:
                current_chunk += sentence
            else:
                if current_chunk:
                    chunks.append({
                        "id": f"{source}_chunk_{chunk_id}",
                        "text": current_chunk.strip(),
                        "source": source,
                        "chunk_index": chunk_id,
                        "length": len(current_chunk)
                    })
                    chunk_id += 1
                
                # Overlap: keep last part of previous chunk
                overlap_text = current_chunk[-self.overlap:] if len(current_chunk) > self.overlap else current_chunk
                current_chunk = overlap_text + sentence
        
        # Add final chunk
        if current_chunk:
            chunks.append({
                "id": f"{source}_chunk_{chunk_id}",
                "text": current_chunk.strip(),
                "source": source,
                "chunk_index": chunk_id,
                "length": len(current_chunk)
            })
        
        return chunks
    
    def _split_sentences(self, text: str) -> List[str]:
        """Split text into sentences while preserving structure."""
        # Simple sentence splitter - can be enhanced
        sentences = re.split(r'(?<=[.!?])\s+', text)
        return [s.strip() for s in sentences if s.strip()]


def chunk_documents(file_contents: Dict[str, str], chunk_size: int = 500, overlap: int = 100) -> List[Dict[str, Any]]:
    """
    Chunk multiple documents.
    
    Args:
        file_contents: Dictionary of {filename: content}
        chunk_size: Size of each chunk
        overlap: Overlap between chunks
    
    Returns:
        List of all chunks from all files
    """
    chunker = TextChunker(chunk_size=chunk_size, overlap=overlap)
    all_chunks = []
    
    for filename, content in file_contents.items():
        chunks = chunker.chunk_text(content, source=filename)
        all_chunks.extend(chunks)
    
    return all_chunks
