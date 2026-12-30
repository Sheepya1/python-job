"""File input/output helpers (CSV, gzip, YAML, checksums)."""

from __future__ import annotations

import csv
import gzip
import hashlib
import json
from pathlib import Path
from typing import Any, Iterable, Mapping, Sequence

import yaml

from .models import DataSchemaError

REQUIRED_RAW_COLUMNS: tuple[str, ...] = (
    "openalex_id",
    "doi",
    "title",
    "publication_year",
    "publication_date",
    "type",
    "language",
    "venue",
    "publisher",
    "primary_topic",
    "subfield",
    "field",
    "keywords",
    "n_authors",
    "first_author",
    "countries",
    "is_oa",
    "cited_by_count",
    "fwci",
    "query_groups",
    "landing_page_url",
)


def sha256_file(path: str | Path, chunk_size: int = 1 << 20) -> str:
    """Compute the SHA-256 hex digest of a file."""
    digest = hashlib.sha256()
    with Path(path).open("rb") as handle:
        for chunk in iter(lambda: handle.read(chunk_size), b""):
            digest.update(chunk)
    return digest.hexdigest()


def load_yaml(path: str | Path) -> dict[str, Any]:
    """Load a YAML mapping from ``path``.

    Raises:
        FileNotFoundError: if the file does not exist.
        ValueError: if the document is not a mapping.
    """
    file_path = Path(path)
    if not file_path.exists():
        raise FileNotFoundError(f"YAML file not found: {file_path}")
    with file_path.open("r", encoding="utf-8") as handle:
        data = yaml.safe_load(handle)
    if not isinstance(data, dict):
        raise ValueError(f"expected a mapping in {file_path}, got {type(data).__name__}")
    return data


def read_works_csv(path: str | Path) -> list[dict[str, str]]:
    """Read the OpenAlex works snapshot (plain CSV or ``.csv.gz``).

    Raises:
        FileNotFoundError: if the file does not exist.
        DataSchemaError: if required columns are missing or the file is empty.
    """
    file_path = Path(path)
    if not file_path.exists():
        raise FileNotFoundError(f"snapshot not found: {file_path}")
    opener = gzip.open if file_path.suffix == ".gz" else open
    with opener(file_path, "rt", encoding="utf-8-sig", newline="") as handle:  # type: ignore[operator]
        reader = csv.DictReader(handle)
        header = reader.fieldnames or []
        missing = [column for column in REQUIRED_RAW_COLUMNS if column not in header]
        if missing:
            raise DataSchemaError(
                f"missing required columns in {file_path.name}: {', '.join(missing)}"
            )
        rows = list(reader)
    if not rows:
        raise DataSchemaError(f"no records found in {file_path}")
    return rows


def write_csv(
    rows: Iterable[Mapping[str, Any]],
    path: str | Path,
    fieldnames: Sequence[str] | None = None,
) -> Path:
    """Write mapping rows to a UTF-8-SIG CSV file and return its path."""
    out_path = Path(path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    materialized = list(rows)
    if fieldnames is None:
        if materialized:
            fieldnames = list(materialized[0].keys())
        else:
            raise ValueError(f"cannot infer columns for empty rows: {out_path}")
    with out_path.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(fieldnames), extrasaction="ignore")
        writer.writeheader()
        for row in materialized:
            writer.writerow({key: row.get(key, "") for key in fieldnames})
    return out_path


def write_json(payload: Mapping[str, Any], path: str | Path) -> Path:
    """Write a JSON document with indentation and UTF-8 encoding."""
    out_path = Path(path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    return out_path


def ensure_dir(path: str | Path) -> Path:
    """Create a directory (and parents) if needed and return its path."""
    directory = Path(path)
    directory.mkdir(parents=True, exist_ok=True)
    return directory
