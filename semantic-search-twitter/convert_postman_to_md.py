#!/usr/bin/env python3
"""Convert Postman collection to markdown files."""

import json
import os
from pathlib import Path
from typing import Any, Dict, List


def extract_query_params(url_data: Dict[str, Any]) -> str:
    """Extract and format query parameters from URL data."""
    if not url_data or "query" not in url_data:
        return ""
    
    query_params = []
    for param in url_data["query"]:
        if isinstance(param, dict) and "key" in param:
            description = param.get("description", "")
            value = param.get("value", "")
            disabled = param.get("disabled", False)
            
            if not disabled:
                param_info = f"- `{param['key']}`"
                if value:
                    param_info += f": `{value}`"
                if description:
                    param_info += f"\n  - {description[:100]}"
                query_params.append(param_info)
    
    if not query_params:
        return ""
    
    return "\n**Query Parameters:**\n" + "\n".join(query_params)


def extract_url_info(request: Dict[str, Any]) -> tuple:
    """Extract URL and method from request."""
    if "url" not in request:
        return "", ""
    
    url_data = request["url"]
    if isinstance(url_data, str):
        return url_data, request.get("method", "GET")
    
    # Reconstruct URL from parts
    protocol = url_data.get("protocol", "https")
    host = ".".join(url_data.get("host", ["api", "twitter", "com"]))
    path = "/" + "/".join(url_data.get("path", []))
    
    url = f"{protocol}://{host}{path}"
    return url, request.get("method", "GET")


def process_item(item: Dict[str, Any], level: int = 2) -> List[str]:
    """Process a Postman item (endpoint) and return markdown lines."""
    lines = []
    heading = "#" * level
    
    name = item.get("name", "Untitled")
    lines.append(f"{heading} {name}\n")
    
    # Add description
    if "request" in item:
        request = item["request"]
        description = request.get("description", "")
        if description:
            lines.append(f"{description}\n")
    
    # Extract request details
    if "request" in item:
        request = item["request"]
        method = request.get("method", "GET")
        url, _ = extract_url_info(request)
        
        if url:
            lines.append(f"**Endpoint:** `{method} {url}`\n")
        
        # Add query parameters
        if "url" in request:
            params = extract_query_params(request["url"])
            if params:
                lines.append(params + "\n")
    
    # Add responses if available
    if "response" in item and item["response"]:
        lines.append("**Example Responses:**\n")
        for idx, response in enumerate(item["response"][:2], 1):  # Show first 2 responses
            resp_name = response.get("name", f"Response {idx}")
            resp_code = response.get("code", "200")
            lines.append(f"- {resp_name} (HTTP {resp_code})")
        lines.append("")
    
    # Check for nested items
    if "item" in item and isinstance(item["item"], list):
        for subitem in item["item"]:
            lines.extend(process_item(subitem, level + 1))
    
    return lines


def convert_postman_to_markdown(json_file: str, output_dir: str) -> None:
    """Convert Postman collection to markdown files."""
    print(f"📖 Reading Postman collection from {json_file}")
    
    # Load JSON
    with open(json_file, 'r', encoding='utf-8') as f:
        collection = json.load(f)
    
    os.makedirs(output_dir, exist_ok=True)
    
    # Extract collection info
    collection_name = collection.get("info", {}).get("name", "Twitter API")
    collection_desc = collection.get("info", {}).get("description", "")
    
    print(f"📝 Collection: {collection_name}")
    
    # Create main markdown file
    all_lines = [
        f"# {collection_name}\n",
    ]
    
    # Add collection description
    if collection_desc:
        all_lines.append(collection_desc.strip())
        all_lines.append("")
    
    # Add table of contents
    all_lines.append("## 📚 Table of Contents\n")
    
    # Process items
    items = collection.get("item", [])
    
    for item in items:
        item_name = item.get("name", "")
        all_lines.append(f"- [{item_name}](#{item_name.lower().replace(' ', '-')})")
    
    all_lines.append("")
    
    # Process each category
    for item in items:
        item_lines = process_item(item, level=2)
        all_lines.extend(item_lines)
        all_lines.append("")  # Add spacing between sections
    
    # Write main markdown file
    output_file = os.path.join(output_dir, "twitter-api-v2.md")
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write("\n".join(all_lines))
    
    print(f"✅ Created {output_file}")
    
    # Create individual files for each category
    for item in items:
        item_name = item.get("name", "")
        if not item_name:
            continue
        
        filename = item_name.lower().replace(" ", "_").replace("/", "_") + ".md"
        filepath = os.path.join(output_dir, filename)
        
        lines = [
            f"# {item_name}\n",
        ]
        
        # Add description if available
        if "request" in item:
            desc = item["request"].get("description", "")
            if desc:
                lines.append(f"{desc}\n")
        
        # Process sub-items
        if "item" in item and isinstance(item["item"], list):
            for subitem in item["item"]:
                lines.extend(process_item(subitem, level=3))
        else:
            # This is a single endpoint, not a category
            lines.extend(process_item(item, level=2))
        
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write("\n".join(lines))
        
        print(f"✅ Created {filepath}")


if __name__ == "__main__":
    json_file = "data/raw_docs/Twitter API v2.postman_collection.json"
    output_dir = "data/raw_docs/twitter-api-docs"
    
    convert_postman_to_markdown(json_file, output_dir)
    print(f"\n✨ Conversion complete! Files saved to {output_dir}")
