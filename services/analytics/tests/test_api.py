from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_overview_is_source_backed_and_exposes_capability_limitations():
    response = client.get("/v1/overview")
    assert response.status_code == 200
    payload = response.json()
    assert payload["projects"] == 12015
    assert payload["serial_interval_records"] == 0
    assert payload["beneficiary_records"] == 0
    assert len(payload["annual"]) == 31


def test_project_search_and_audit_keep_missing_serials_unknown():
    results = client.get("/v1/projects", params={"registry": "VCS", "q": "KARIBA", "page_size": 3})
    assert results.status_code == 200
    assert results.json()["items"][0]["project_id"] == "VCS902"
    audit = client.post("/v1/audits", json={"registry": "VCS", "project_id": "VCS902", "serial_text": "certificate input"}).json()
    assert audit["verdict"] == "INSUFFICIENT EVIDENCE"
    assert [check["status"] for check in audit["checks"]] == ["PASS", "UNKNOWN", "UNKNOWN"]
    assert audit["checks"][0]["evidence"].startswith("berkeley-v2026-10:PROJECTS:")
    assert len(audit["reproducibility_hash"]) == 64
    repeated = client.post("/v1/audits", json={"registry": "VCS", "project_id": "VCS902", "serial_text": "certificate input"}).json()
    assert repeated["reproducibility_hash"] == audit["reproducibility_hash"]


def test_pdf_report_exports_attribution_and_limitations():
    audit = client.post("/v1/audits", json={"registry": "VCS", "project_id": "VCS902", "serial_text": "serials"}).json()
    response = client.post("/v1/reports", json=audit)
    assert response.status_code == 200
    assert response.headers["content-type"] == "application/pdf"
    assert response.content.startswith(b"%PDF")
    tampered = audit | {"verdict": "VERIFIED AGAINST SNAPSHOT"}
    assert client.post("/v1/reports", json=tampered).status_code == 422


def test_serial_parser_and_overlap_api_keep_namespace_explicit():
    parsed = client.post("/v1/serials/parse", json={"namespace": "vcs:project-1:vintage-2020:unit", "serial_text": "1-5, 8"})
    assert parsed.status_code == 200
    assert parsed.json()["registry_specific"] is False
    assert parsed.json()["source_coverage_available"] is False
    assert parsed.json()["total_quantity"] == "6"
    reversed_range = client.post("/v1/serials/parse", json={"namespace": "n", "serial_text": "9-2"})
    assert reversed_range.status_code == 422
    overlap = client.post("/v1/serials/overlap", json={"submitted": {"namespace": "n", "start": "1", "end": "10"}, "existing": {"namespace": "n", "start": "8", "end": "12"}})
    assert overlap.status_code == 200
    assert overlap.json()["relation"] == "PARTIAL_OVERLAP"
    assert overlap.json()["overlap_quantity"] == "3"
    incomparable = client.post("/v1/serials/overlap", json={"submitted": {"namespace": "n", "start": "1", "end": "10"}, "existing": {"namespace": "other", "start": "8", "end": "12"}})
    assert incomparable.json()["relation"] == "INCOMPARABLE_NAMESPACE"


def test_audit_includes_syntax_preview_without_claiming_retirement_verification():
    audit = client.post("/v1/audits", json={"registry": "VCS", "project_id": "VCS902", "serial_text": "10-12", "serial_namespace": "vcs:project-902:vintage-2020:unit"})
    assert audit.status_code == 200
    payload = audit.json()
    assert payload["verdict"] == "INSUFFICIENT EVIDENCE"
    assert payload["parsed_serials"]["total_quantity"] == "3"
    assert [item["status"] for item in payload["checks"] if item["name"] == "Serial syntax"] == ["PASS"]
    invalid = client.post("/v1/audits", json={"registry": "VCS", "project_id": "VCS902", "serial_text": "12-10", "serial_namespace": "vcs:project-902:vintage-2020:unit"})
    assert invalid.status_code == 422


def test_user_supplied_rating_and_finding_previews_keep_provenance_unverified():
    rating = {"registry": "VCS", "project_id": "VCS902", "provider": "Example Provider", "original_rating": "B", "rating_scale": "A-D", "rating_scope": "project", "rating_date": "2026-01-15", "source_url": "https://example.org/rating", "source_license": "Authorized user supplied"}
    preview = client.post("/v1/ratings/import-preview", json={"records": [rating]})
    assert preview.status_code == 200
    assert preview.json()["publication_status"] == "USER_SUPPLIED_UNVERIFIED"
    assert preview.json()["persisted"] is False
    assert preview.json()["records"][0]["original_rating"] == "B"
    assert len(preview.json()["content_sha256"]) == 64
    assert client.post("/v1/ratings/import-preview", json={"records": [rating | {"source_url": "javascript:alert(1)"}]}).status_code == 422

    finding = {"source_name": "Example Research", "source_url": "https://example.org/report", "source_license": "CC BY 4.0", "publication_date": "2026-01-15", "category": "additionality", "source_classification": "research_conclusion", "original_finding": "Example text"}
    evidence = client.post("/v1/audit-evidence/import-preview", json={"records": [finding]})
    assert evidence.status_code == 200
    assert evidence.json()["records"][0]["source_classification"] == "research_conclusion"
    assert evidence.json()["persisted"] is False
