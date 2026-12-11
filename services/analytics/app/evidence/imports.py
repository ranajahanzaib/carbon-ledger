from __future__ import annotations

import hashlib
import json
from datetime import date
from typing import Literal
from urllib.parse import urlparse

from pydantic import BaseModel, Field, field_validator


def _http_url(value: str) -> str:
    parsed = urlparse(value)
    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        raise ValueError("Source links must be complete HTTP or HTTPS URLs.")
    return value


class RatingRecord(BaseModel):
    registry: str = Field(min_length=2, max_length=32)
    project_id: str = Field(min_length=1, max_length=100)
    provider: str = Field(min_length=1, max_length=120)
    original_rating: str = Field(min_length=1, max_length=200)
    rating_scale: str = Field(min_length=1, max_length=500)
    rating_scope: str = Field(min_length=1, max_length=200)
    rating_date: date
    source_url: str = Field(max_length=2000)
    methodology_url: str | None = Field(default=None, max_length=2000)
    source_license: str = Field(min_length=1, max_length=300)
    source_record_id: str | None = Field(default=None, max_length=300)

    _source_url = field_validator("source_url")(_http_url)
    _methodology_url = field_validator("methodology_url")(_http_url)


class RatingImportRequest(BaseModel):
    records: list[RatingRecord] = Field(min_length=1, max_length=5000)


class AuditFindingRecord(BaseModel):
    registry: str | None = Field(default=None, max_length=32)
    project_id: str | None = Field(default=None, max_length=100)
    source_name: str = Field(min_length=1, max_length=200)
    source_url: str = Field(max_length=2000)
    source_license: str = Field(min_length=1, max_length=300)
    publication_date: date
    category: str = Field(min_length=1, max_length=100)
    source_classification: Literal["research_conclusion", "allegation", "registry_finding", "company_response", "other"]
    original_finding: str = Field(min_length=1, max_length=10000)
    original_severity: str | None = Field(default=None, max_length=200)
    response_url: str | None = Field(default=None, max_length=2000)
    documented_resolution: str | None = Field(default=None, max_length=2000)

    _source_url = field_validator("source_url")(_http_url)
    _response_url = field_validator("response_url")(_http_url)


class AuditFindingImportRequest(BaseModel):
    records: list[AuditFindingRecord] = Field(min_length=1, max_length=5000)


def preview_import(records: list[BaseModel], record_type: str) -> dict:
    serialized = [record.model_dump(mode="json") for record in records]
    canonical = json.dumps(serialized, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    return {
        "record_type": record_type,
        "record_count": len(serialized),
        "content_sha256": hashlib.sha256(canonical.encode()).hexdigest(),
        "publication_status": "USER_SUPPLIED_UNVERIFIED",
        "persisted": False,
        "records": serialized,
        "limitations": [
            "This preview preserves provider classifications and source attribution without cross-provider normalization.",
            "User-supplied provenance and licensing statements have not been independently verified.",
            "Records are not persisted and do not affect project audits or verdicts.",
        ],
    }
