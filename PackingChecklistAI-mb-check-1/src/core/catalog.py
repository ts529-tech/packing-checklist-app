"""
Catalog loading and management utilities.
"""

import json
from pathlib import Path
from typing import Union

from core.data_model import Catalog, TaskCatalog


def load_catalog(filepath: Union[str, Path]) -> Catalog:
    """
    Load catalog from JSON file.

    Args:
        filepath: Path to catalog JSON file

    Returns:
        Loaded Catalog object

    Raises:
        FileNotFoundError: If file doesn't exist
        ValueError: If JSON is malformed
    """
    path = Path(filepath)

    if not path.exists():
        raise FileNotFoundError(f"Catalog file not found: {filepath}")

    with open(path, 'r') as f:
        try:
            data = json.load(f)
        except json.JSONDecodeError as e:
            raise ValueError(f"Invalid JSON in catalog file: {e}")

    return Catalog.from_raw(data)


def save_catalog(catalog: Catalog, filepath: Union[str, Path]):
    """
    Save catalog to JSON file.

    Args:
        catalog: Catalog to save
        filepath: Output file path
    """
    path = Path(filepath)

    # Convert catalog to dict
    data = {
        "categories": catalog.categories,
        "bundles": catalog.bundles
    }

    path.parent.mkdir(parents=True, exist_ok=True)

    with open(path, 'w') as f:
        json.dump(data, f, indent=2)


def load_task_catalog(filepath: Union[str, Path]) -> TaskCatalog:
    """
    Load task catalog from JSON file.

    Args:
        filepath: Path to task catalog JSON file

    Returns:
        Loaded TaskCatalog object

    Raises:
        FileNotFoundError: If file doesn't exist
        ValueError: If JSON is malformed
    """
    path = Path(filepath)

    if not path.exists():
        raise FileNotFoundError(f"Task catalog file not found: {filepath}")

    with open(path, 'r') as f:
        try:
            data = json.load(f)
        except json.JSONDecodeError as e:
            raise ValueError(f"Invalid JSON in task catalog file: {e}")

    return TaskCatalog.from_raw(data)
