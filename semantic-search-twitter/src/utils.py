"""Utility functions for the semantic search project."""

import os
import json
from typing import List, Dict, Any


def load_text_file(file_path: str) -> str:
    """Load text from a file."""
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            return f.read()
    except Exception as e:
        print(f"Error loading file {file_path}: {e}")
        return ""


def save_json(data: Any, file_path: str) -> None:
    """Save data as JSON file."""
    os.makedirs(os.path.dirname(file_path), exist_ok=True)
    with open(file_path, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2)


def load_json(file_path: str) -> Any:
    """Load data from JSON file."""
    if not os.path.exists(file_path):
        return None
    with open(file_path, 'r', encoding='utf-8') as f:
        return json.load(f)


def get_markdown_files(directory: str) -> List[str]:
    """Get all markdown files from a directory."""
    md_files = []
    if not os.path.exists(directory):
        print(f"Directory not found: {directory}")
        return md_files
    
    for root, dirs, files in os.walk(directory):
        for file in files:
            if file.endswith('.md'):
                md_files.append(os.path.join(root, file))
    
    return md_files


def print_progress(current: int, total: int, prefix: str = "") -> None:
    """Print progress bar."""
    if total == 0:
        return
    percent = 100 * (current / float(total))
    bar_length = 40
    filled = int(bar_length * current // total)
    bar = '█' * filled + '-' * (bar_length - filled)
    print(f"\r{prefix} |{bar}| {percent:.1f}%", end='', flush=True)
    if current == total:
        print()  # New line when done
