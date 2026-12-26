"""Stores uploaded datasets in memory and on disk.

Each upload is saved as its original file under ``storage/datasets`` with a
small JSON file beside it, so datasets survive a server restart. A dataset is
read back from disk the first time it is needed after a restart and then kept
in memory.
"""

import io
import json
import re
from pathlib import Path
from typing import Dict

import pandas as pd

STORAGE_DIR = Path(__file__).resolve().parents[2] / "storage" / "datasets"

datasets: Dict[str, pd.DataFrame] = {}

_ID_PATTERN = re.compile(r"^[0-9a-f-]{36}$")


def read_dataframe(filename: str, contents: bytes) -> pd.DataFrame:
    """Read CSV or Excel bytes into a DataFrame."""
    if filename.lower().endswith(".csv"):
        return pd.read_csv(io.BytesIO(contents))
    if filename.lower().endswith((".xlsx", ".xls")):
        return pd.read_excel(io.BytesIO(contents))
    raise ValueError("Only CSV and Excel files are supported")


def _paths(dataset_id: str) -> tuple[Path, Path] | None:
    # Only accept ids we generated (UUIDs), so a request can't reach other files.
    if not _ID_PATTERN.match(dataset_id):
        return None
    return (
        STORAGE_DIR / f"{dataset_id}.data",
        STORAGE_DIR / f"{dataset_id}.json",
    )


def save_dataset(
    dataset_id: str,
    df: pd.DataFrame,
    filename: str | None = None,
    contents: bytes | None = None,
) -> None:
    datasets[dataset_id] = df

    paths = _paths(dataset_id)
    if paths is None or filename is None or contents is None:
        return

    data_path, meta_path = paths
    STORAGE_DIR.mkdir(parents=True, exist_ok=True)
    data_path.write_bytes(contents)
    meta_path.write_text(json.dumps({"filename": filename}))


def get_dataset_filename(dataset_id: str) -> str | None:
    paths = _paths(dataset_id)
    if paths is None or not paths[1].exists():
        return None
    return json.loads(paths[1].read_text()).get("filename")


def get_dataset(
    dataset_id: str,
) -> pd.DataFrame | None:
    if dataset_id in datasets:
        return datasets[dataset_id]

    paths = _paths(dataset_id)
    if paths is None:
        return None

    data_path, _ = paths
    filename = get_dataset_filename(dataset_id)
    if filename is None or not data_path.exists():
        return None

    df = read_dataframe(filename, data_path.read_bytes())
    datasets[dataset_id] = df
    return df
