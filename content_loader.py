import json
from pathlib import Path
from typing import List, Union, Iterable, Any


def _extract_texts_from_data(data: Any) -> List[str]:
    """
    Normalize various JSON structures into a flat list of text strings.

    Supported formats:
    - ["text 1", "text 2", ...]
    - [{"text": "..."}, {"text": "..."}]
    - {"documents": ["...", "..."]}
    - {"documents": [{"text": "..."}, ...]}
    """
    texts: List[str] = []

    # Top-level list
    if isinstance(data, list):
        for item in data:
            if isinstance(item, str):
                texts.append(item)
            elif isinstance(item, dict) and "text" in item and isinstance(item["text"], str):
                texts.append(item["text"])
        return texts

    # Top-level dict with "documents" key
    if isinstance(data, dict) and "documents" in data:
        docs = data["documents"]
        if isinstance(docs, list):
            for item in docs:
                if isinstance(item, str):
                    texts.append(item)
                elif isinstance(item, dict) and "text" in item and isinstance(item["text"], str):
                    texts.append(item["text"])
        return texts

    # Fallback: single string
    if isinstance(data, str):
        return [data]

    return texts


def load_texts_from_json(json_path: Union[str, Path], encoding: str = "utf-8") -> List[str]:
    """
    Load text entries from a JSON file and return them as a list of strings.

    The JSON file can be in one of the supported formats described in
    `_extract_texts_from_data`.
    """
    path = Path(json_path)
    if not path.is_file():
        raise FileNotFoundError(f"JSON file not found: {path}")

    with path.open("r", encoding=encoding) as f:
        data = json.load(f)

    texts = _extract_texts_from_data(data)
    if not texts:
        raise ValueError(f"No text entries found in JSON file: {path}")

    return texts


__all__ = ["load_texts_from_json"]


