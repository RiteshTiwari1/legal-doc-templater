"""
Text processing utilities (chunking, cleaning).
Created by UOIONHHC
"""
import re
from typing import List

def clean_text(text: str) -> str:
    """Clean and normalize text."""
    # Remove extra whitespace
    text = re.sub(r'\s+', ' ', text)
    # Remove leading/trailing whitespace
    text = text.strip()
    return text

def chunk_text(text: str, max_chunk_size: int = 50000, overlap: int = 1000) -> List[str]:
    """
    Split text into chunks for processing.
    
    Args:
        text: Text to chunk
        max_chunk_size: Maximum characters per chunk
        overlap: Number of characters to overlap between chunks
    
    Returns:
        List of text chunks
    """
    if len(text) <= max_chunk_size:
        return [text]
    
    chunks = []
    start = 0
    
    while start < len(text):
        end = start + max_chunk_size
        
        # If not the last chunk, try to break at sentence boundary
        if end < len(text):
            # Look for sentence endings near the end
            last_period = text.rfind('.', start, end)
            last_newline = text.rfind('\n', start, end)
            
            # Use the later of the two
            break_point = max(last_period, last_newline)
            
            if break_point > start:
                end = break_point + 1
        
        chunk = text[start:end]
        chunks.append(chunk)
        
        # Move start forward with overlap
        start = end - overlap
        if start >= len(text):
            break
    
    return chunks

def generate_template_id(title: str) -> str:
    """Generate a template ID from title."""
    # Convert to lowercase, replace spaces with underscores
    base = title.lower().replace(' ', '_')
    # Remove special characters
    base = re.sub(r'[^a-z0-9_]', '', base)
    # Add prefix
    return f"tpl_{base}"

