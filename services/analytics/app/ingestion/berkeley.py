from __future__ import annotations

import argparse
import hashlib
import json
import urllib.request
import zipfile
from datetime import UTC, datetime
from pathlib import Path

import openpyxl
import polars as pl

ROOT = Path(__file__).resolve().parents[4]
SOURCE_URL = "https://gspp.berkeley.edu/assets/uploads/page/Voluntary-Registry-Offsets-Database--v2026-10.xlsx"
SOURCE_PAGE = "https://gspp.berkeley.edu/berkeley-carbon-trading-project/offsets-database"
ATTRIBUTION = "Pamela Quartson, Barbara K Haya, Tyler Bernard, Aline Abayo, Xinyun Rong, Ivy S So, Micah Elias. (2026). Voluntary Registry Offsets Database v2026-10, Berkeley Carbon Trading Project, University of California, Berkeley."

# These positions are the actual PROJECTS sheet headers (Excel columns A:P, Q:R).
FIELDS = {
    "project_id": 0, "name": 1, "registry": 2, "status": 4, "scope": 5,
    "type": 6, "reduction_removal": 7, "methodology": 8, "region": 10,
    "country": 11, "state": 12, "site_location": 13, "developer": 14,
    "issued": 15, "retired": 16, "remaining": 17, "project_url": 132,
}


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as source:
        for chunk in iter(lambda: source.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def discover_workbook(path: Path) -> dict:
    """Return sheet names, extents and non-empty header rows without trusting sheet names."""
    workbook = openpyxl.load_workbook(path, read_only=True, data_only=True)
    sheets = []
    for sheet in workbook.worksheets:
        candidates = []
        for row_number, row in enumerate(sheet.iter_rows(max_row=min(sheet.max_row, 8), max_col=min(sheet.max_column, 213), values_only=True), 1):
            values = [{"column": index + 1, "value": str(value).strip()} for index, value in enumerate(row) if value is not None and str(value).strip()]
            if values:
                candidates.append({"row": row_number, "cells": values[:35]})
        sheets.append({"name": sheet.title, "rows": sheet.max_row, "columns_with_formatting": sheet.max_column, "observed_rows": candidates})
    workbook.close()
    return {"sheets": sheets}


def ingest(path: Path, output: Path, manifest_path: Path) -> dict:
    workbook = openpyxl.load_workbook(path, read_only=True, data_only=True)
    sheet = workbook["PROJECTS"]
    heading = next(sheet.iter_rows(min_row=4, max_row=4, max_col=169, values_only=True))
    expected = {"project_id": "Project ID", "name": "Project Name", "registry": "Voluntary Registry", "status": "Voluntary Status", "scope": "Scope", "type": "Type", "methodology": "Methodology / Protocol", "country": "Country", "developer": "Project Developer", "issued": "Total Credits \nIssued", "retired": "Total Credits \nRetired", "remaining": "Total Credits Remaining"}
    for field, expected_header in expected.items():
        actual = str(heading[FIELDS[field]] or "").strip()
        if "\n" in expected_header:
            matches = actual.replace("\n", " ").split() == expected_header.replace("\n", " ").split()
        else:
            matches = actual == expected_header
        if not matches:
            raise ValueError(f"Schema drift for {field}: expected {expected_header!r}, found {actual!r}; snapshot not activated.")
    for start in (23, 54, 85, 133):
        years = [heading[i] for i in range(start, start + 31)]
        if years != list(range(1996, 2027)):
            raise ValueError(f"Schema drift in year-series columns at offset {start}; snapshot not activated.")
    rows = []
    coverage = {name: 0 for name in FIELDS}
    registry_counts: dict[str, int] = {}
    scope_counts: dict[str, int] = {}
    for source_row, raw in enumerate(sheet.iter_rows(min_row=5, max_col=164, values_only=True), start=5):
        project_id = raw[0]
        if not isinstance(project_id, str) or not project_id.strip():
            continue
        item = {name: raw[index] for name, index in FIELDS.items()}
        item["issued_by_vintage"] = [float(value or 0) for value in raw[23:54]]
        item["retired_or_canceled_by_year"] = [float(value or 0) for value in raw[54:85]]
        item["remaining_by_vintage"] = [float(value or 0) for value in raw[85:116]]
        item["issued_by_issue_year"] = [float(value or 0) for value in raw[133:164]]
        item["project_id"] = str(item["project_id"]).strip()
        item["source_worksheet"] = "PROJECTS"
        item["source_row"] = source_row
        item["source_snapshot"] = "berkeley-v2026-10"
        for key, value in item.items():
            if key in coverage and value is not None and str(value).strip(): coverage[key] += 1
        registry_counts[str(item["registry"])] = registry_counts.get(str(item["registry"]), 0) + 1
        scope_counts[str(item["scope"])] = scope_counts.get(str(item["scope"]), 0) + 1
        rows.append(item)
    workbook.close()
    if len(rows) != len({row["project_id"] for row in rows}):
        raise ValueError("Duplicate project IDs found; snapshot was not activated.")
    output.parent.mkdir(parents=True, exist_ok=True)
    staging = output.with_suffix(output.suffix + ".tmp")
    pl.DataFrame(rows).write_parquet(staging, compression="zstd")
    staging.replace(output)
    manifest = {
        "snapshot_id": "berkeley-v2026-10", "source_name": "Berkeley Voluntary Registry Offsets Database",
        "source_url": SOURCE_PAGE, "download_url": SOURCE_URL, "source_version": "v2026-10",
        "source_license": "CC BY 4.0", "license_url": "https://creativecommons.org/licenses/by/4.0/",
        "source_attribution": ATTRIBUTION, "downloaded_at": datetime.now(UTC).isoformat(),
        "data_as_of": "2026-10-31", "sha256": sha256(path), "file_size": path.stat().st_size,
        "row_counts": {"projects": len(rows)}, "registry_counts": registry_counts,
        "scope_counts": scope_counts, "field_coverage": {k: {"present": n, "total": len(rows), "fraction": round(n / len(rows), 6)} for k, n in coverage.items()},
        "schema_version": "1", "transformation_version": "1", "validation_errors": [],
        "publication_status": "active", "transaction_level_retirement_records": 0,
        "serial_interval_records": 0, "retirement_beneficiaries": 0,
    }
    manifest_path.parent.mkdir(parents=True, exist_ok=True)
    manifest_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n")
    return manifest


def main() -> None:
    parser = argparse.ArgumentParser(description="Inspect and normalize the official Berkeley VROD workbook.")
    parser.add_argument("--input", type=Path, help="Use an existing v2026-10 XLSX file.")
    parser.add_argument("--discover", action="store_true", help="Print worksheet discovery results.")
    args = parser.parse_args()
    source = args.input or ROOT / "data/raw/berkeley-v2026-10.xlsx"
    if not source.exists():
        source.parent.mkdir(parents=True, exist_ok=True)
        request = urllib.request.Request(SOURCE_URL, headers={"User-Agent": "CarbonLedger/1.0 (data ingestion)"})
        staging = source.with_suffix(source.suffix + ".download")
        try:
            with urllib.request.urlopen(request, timeout=120) as response, staging.open("wb") as target:
                while chunk := response.read(1024 * 1024): target.write(chunk)
            if not zipfile.is_zipfile(staging):
                raise ValueError("Downloaded file is not a valid XLSX archive.")
            staging.replace(source)
        finally:
            staging.unlink(missing_ok=True)
    if args.discover:
        print(json.dumps(discover_workbook(source), indent=2))
    else:
        manifest = ingest(source, ROOT / "data/processed/projects.parquet", ROOT / "data/manifests/berkeley-v2026-10.json")
        print(json.dumps({"snapshot": manifest["snapshot_id"], "projects": manifest["row_counts"]["projects"], "sha256": manifest["sha256"]}, indent=2))


if __name__ == "__main__":
    main()
