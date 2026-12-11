from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
from io import BytesIO

import duckdb
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response
from pydantic import BaseModel, Field, model_validator
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.platypus import KeepTogether, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle
from app.reconciliation.intervals import SerialInterval, overlap
from app.reconciliation.parsing import SerialParseRequest, parse_serial_text
from app.evidence.imports import AuditFindingImportRequest, RatingImportRequest, preview_import
SNAPSHOT = "berkeley-v2026-10"


def find_data_dir() -> Path:
    for parent in Path(__file__).resolve().parents:
        candidate = parent / "data"
        if (candidate / "processed").is_dir() and (candidate / "manifests").is_dir():
            return candidate
    raise RuntimeError("CarbonLedger data directory is missing; set CARBONLEDGER_DATA_DIR.")


DATA_DIR = Path(os.environ["CARBONLEDGER_DATA_DIR"]) if os.getenv("CARBONLEDGER_DATA_DIR") else find_data_dir()
PARQUET = Path(os.getenv("CARBONLEDGER_PROJECTS_PARQUET", DATA_DIR / "processed/projects.parquet"))
MANIFEST = DATA_DIR / "manifests/berkeley-v2026-10.json"

app = FastAPI(title="CarbonLedger Analytics API", version="1.0.0", description="Evidence-based registry dataset exploration and retirement reconciliation.")
app.add_middleware(CORSMiddleware, allow_origins=os.getenv("CORS_ORIGINS", "http://localhost:3000").split(","), allow_methods=["GET", "POST"], allow_headers=["*"])


class VerifyRequest(BaseModel):
    registry: str = Field(min_length=2, max_length=32)
    project_id: str = Field(min_length=1, max_length=100)
    serial_text: str = Field(min_length=1, max_length=20000)
    serial_namespace: str | None = Field(default=None, min_length=1, max_length=200)
    claimed_beneficiary: str | None = Field(default=None, max_length=500)
    claimed_quantity: int | None = Field(default=None, ge=1)
    vintage: int | None = Field(default=None, ge=1900, le=2200)


class IntervalInput(BaseModel):
    namespace: str = Field(min_length=1, max_length=200)
    start: str = Field(pattern=r"^[0-9]+$", max_length=200)
    end: str = Field(pattern=r"^[0-9]+$", max_length=200)

    @model_validator(mode="after")
    def ordered(self):
        if int(self.end) < int(self.start):
            raise ValueError("Interval end must be greater than or equal to its start.")
        return self


class IntervalOverlapRequest(BaseModel):
    submitted: IntervalInput
    existing: IntervalInput


def connect() -> duckdb.DuckDBPyConnection:
    if not PARQUET.exists():
        raise HTTPException(503, detail={"code": "DATASET_NOT_INGESTED", "message": "Run `make data-ingest` with the official workbook before using dataset endpoints."})
    con = duckdb.connect(database=":memory:", read_only=False)
    path_sql = str(PARQUET).replace("'", "''")
    con.execute(f"CREATE VIEW projects AS SELECT * FROM read_parquet('{path_sql}')")
    return con


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok", "snapshot": SNAPSHOT if PARQUET.exists() else "not-ingested"}


@app.get("/ready")
def ready() -> dict[str, bool]:
    if not PARQUET.exists():
        raise HTTPException(503, detail="Official Berkeley project dataset has not been ingested.")
    return {"ready": True}


@app.get("/v1/overview")
def overview() -> dict:
    con = connect()
    try:
        totals = con.execute("""SELECT count(*) projects, sum(issued) issued, sum(retired) retired,
            count(*) FILTER (WHERE registry='VCS' AND lower(type)='redd+') verra_redd_projects,
            count(*) FILTER (WHERE registry='VCS' AND lower(scope) LIKE '%forestry%') verra_forestry_projects
            FROM projects""").fetchone()
        by_registry = con.execute("SELECT registry, count(*) projects, sum(issued) issued, sum(retired) retired FROM projects GROUP BY registry ORDER BY projects DESC").fetchall()
        by_scope = con.execute("SELECT scope, count(*) projects, sum(issued) issued, sum(retired) retired FROM projects GROUP BY scope ORDER BY projects DESC LIMIT 8").fetchall()
        annual = con.execute("""SELECT year, sum(list_extract(issued_by_issue_year, year - 1995)) issued,
            sum(list_extract(retired_or_canceled_by_year, year - 1995)) retired_or_canceled
            FROM projects CROSS JOIN range(1996, 2027) AS years(year) GROUP BY year ORDER BY year""").fetchall()
        return {"snapshot": SNAPSHOT, "data_as_of": "2026-10-31", "projects": totals[0], "credits_issued": totals[1], "credits_retired": totals[2], "verra_redd_projects": totals[3], "verra_forestry_projects": totals[4], "beneficiary_records": 0, "transaction_level_retirement_records": 0, "serial_interval_records": 0, "annual": [dict(zip(["year", "issued", "retired_or_canceled"], r)) for r in annual], "registries": [dict(zip(["registry", "projects", "issued", "retired"], r)) for r in by_registry], "scopes": [dict(zip(["scope", "projects", "issued", "retired"], r)) for r in by_scope]}
    finally:
        con.close()


@app.get("/v1/projects")
def projects(q: str | None = None, registry: str | None = None, country: str | None = None, scope: str | None = None, page: int = Query(1, ge=1), page_size: int = Query(25, ge=1, le=100)) -> dict:
    con = connect()
    try:
        where, args = [], []
        for field, value in (("registry", registry), ("country", country), ("scope", scope)):
            if value:
                where.append(f"lower({field}) = lower(?)"); args.append(value)
        if q:
            where.append("(lower(project_id) LIKE lower(?) OR lower(name) LIKE lower(?) OR lower(coalesce(developer,'')) LIKE lower(?))")
            args.extend([f"%{q}%"] * 3)
        clause = " WHERE " + " AND ".join(where) if where else ""
        total = con.execute("SELECT count(*) FROM projects" + clause, args).fetchone()[0]
        rows = con.execute(f"SELECT project_id, name, registry, status, scope, type, methodology, country, region, developer, issued, retired, remaining, project_url FROM projects{clause} ORDER BY retired DESC NULLS LAST, name LIMIT ? OFFSET ?", [*args, page_size, (page - 1) * page_size]).fetchall()
        keys = ["project_id", "name", "registry", "status", "scope", "type", "methodology", "country", "region", "developer", "issued", "retired", "remaining", "project_url"]
        return {"items": [dict(zip(keys, row)) for row in rows], "total": total, "page": page, "page_size": page_size, "snapshot": SNAPSHOT}
    finally:
        con.close()


@app.get("/v1/projects/{registry}/{project_id}")
def project(registry: str, project_id: str) -> dict:
    con = connect()
    try:
        row = con.execute("SELECT * FROM projects WHERE lower(registry)=lower(?) AND lower(project_id)=lower(?)", [registry, project_id]).fetchone()
        if row is None: raise HTTPException(404, "Project not found in the active snapshot.")
        names = [x[0] for x in con.description]
        return dict(zip(names, row))
    finally:
        con.close()


@app.post("/v1/serials/parse")
def parse_serials(request: SerialParseRequest) -> dict:
    try:
        return parse_serial_text(request.namespace, request.serial_text).model_dump(mode="json")
    except ValueError as exc:
        raise HTTPException(422, detail={"code": "UNSUPPORTED_SERIAL_SYNTAX", "message": str(exc)}) from exc


@app.post("/v1/serials/overlap")
def serial_overlap(request: IntervalOverlapRequest) -> dict:
    submitted = SerialInterval(request.submitted.namespace, int(request.submitted.start), int(request.submitted.end))
    existing = SerialInterval(request.existing.namespace, int(request.existing.start), int(request.existing.end))
    quantity = overlap(submitted, existing)
    if quantity is None:
        relation = "INCOMPARABLE_NAMESPACE"
    elif quantity == 0:
        relation = "ADJACENT" if submitted.end + 1 == existing.start or existing.end + 1 == submitted.start else "DISJOINT"
    elif submitted.start == existing.start and submitted.end == existing.end:
        relation = "EXACT_MATCH"
    elif submitted.start <= existing.start and submitted.end >= existing.end:
        relation = "SUBMITTED_CONTAINS_EXISTING"
    elif existing.start <= submitted.start and existing.end >= submitted.end:
        relation = "EXISTING_CONTAINS_SUBMITTED"
    else:
        relation = "PARTIAL_OVERLAP"
    return {"relation": relation, "overlap_quantity": None if quantity is None else str(quantity), "submitted_quantity": str(submitted.quantity), "existing_quantity": str(existing.quantity), "registry_evidence_checked": False, "note": "This compares only the supplied intervals. It does not establish that either interval is a published retirement."}


@app.post("/v1/ratings/import-preview")
def preview_ratings(request: RatingImportRequest) -> dict:
    return preview_import(request.records, "rating")


@app.post("/v1/audit-evidence/import-preview")
def preview_audit_evidence(request: AuditFindingImportRequest) -> dict:
    return preview_import(request.records, "audit_evidence")


@app.post("/v1/audits")
def audit(request: VerifyRequest) -> dict:
    parsed_serials = None
    if request.serial_namespace:
        try:
            parsed_serials = parse_serial_text(request.serial_namespace, request.serial_text).model_dump(mode="json")
        except ValueError as exc:
            raise HTTPException(422, detail={"code": "UNSUPPORTED_SERIAL_SYNTAX", "message": str(exc)}) from exc
    con = connect()
    try:
        project_row = con.execute("SELECT project_id, name, registry, source_worksheet, source_row FROM projects WHERE lower(registry)=lower(?) AND lower(project_id)=lower(?)", [request.registry, request.project_id]).fetchone()
    finally:
        con.close()
    manifest = json.loads(MANIFEST.read_text()) if MANIFEST.exists() else {}
    source_ref = f"{SNAPSHOT}:{project_row[3]}:{project_row[4]}" if project_row else None
    result = {"verdict": "INSUFFICIENT EVIDENCE", "snapshot": SNAPSHOT, "dataset_sha256": manifest.get("sha256"), "source_attribution": manifest.get("source_attribution"), "engine_version": "1.0.0", "policy_version": "baseline-1", "input": request.model_dump(mode="json"), "project": None if project_row is None else {"project_id": project_row[0], "name": project_row[1], "registry": project_row[2], "source_worksheet": project_row[3], "source_row": project_row[4]}, "checks": [{"name": "Project existence", "status": "PASS" if project_row else "UNKNOWN", "evidence": source_ref}, *([{"name": "Serial syntax", "status": "PASS", "detail": "Parsed with the explicit namespace and generic integer grammar; registry-specific validity is not established."}] if parsed_serials else []), {"name": "Serial reconciliation", "status": "UNKNOWN", "detail": "The Berkeley workbook has no transaction-level serial ranges."}, {"name": "Beneficiary comparison", "status": "UNKNOWN", "detail": "The workbook has no retirement beneficiary fields."}], "parsed_serials": parsed_serials, "serial_conflicts": "UNKNOWN", "matched_quantity": None, "unverified_quantity": request.claimed_quantity, "claimed_beneficiary": request.claimed_beneficiary, "next_actions": ["Provide a retirement record source with documented serial ranges and a license permitting this use.", "Provide a published transaction-level record containing the beneficiary to compare."]}
    canonical = json.dumps(result, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
    result["reproducibility_hash"] = hashlib.sha256(canonical.encode()).hexdigest()
    return result


@app.post("/v1/reports")
def create_report(submitted_audit: dict) -> Response:
    if submitted_audit.get("verdict") not in {"VERIFIED AGAINST SNAPSHOT", "REVIEW REQUIRED", "CONFLICT DETECTED", "INSUFFICIENT EVIDENCE"}:
        raise HTTPException(422, "A valid CarbonLedger audit result is required.")
    try:
        request = VerifyRequest.model_validate(submitted_audit.get("input"))
    except Exception as exc:
        raise HTTPException(422, "A valid audit input is required for reproducible report generation.") from exc
    audit_result = audit(request)
    if audit_result["reproducibility_hash"] != submitted_audit.get("reproducibility_hash") or audit_result["verdict"] != submitted_audit.get("verdict"):
        raise HTTPException(422, "Audit result does not match a reproducible check against the active snapshot.")
    from xml.sax.saxutils import escape

    buffer = BytesIO()
    provenance = json.loads(MANIFEST.read_text()) if MANIFEST.exists() else {}
    document = SimpleDocTemplate(buffer, pagesize=letter, title="CarbonLedger Evidence Dossier", leftMargin=48, rightMargin=48, topMargin=58, bottomMargin=45)
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(name="LedgerTitle", parent=styles["Title"], fontName="Helvetica-Bold", fontSize=18, leading=21, textColor=colors.HexColor("#123128"), alignment=0, spaceAfter=6))
    styles.add(ParagraphStyle(name="LedgerSection", parent=styles["Heading2"], fontName="Helvetica-Bold", fontSize=10.5, leading=12, textColor=colors.HexColor("#123128"), spaceBefore=9, spaceAfter=3))
    styles.add(ParagraphStyle(name="LedgerBody", parent=styles["BodyText"], fontName="Helvetica", fontSize=8.5, leading=11.5, textColor=colors.HexColor("#293b35"), spaceAfter=2))
    styles.add(ParagraphStyle(name="LedgerSmall", parent=styles["BodyText"], fontName="Helvetica", fontSize=7.2, leading=9, textColor=colors.HexColor("#52655e")))
    styles.add(ParagraphStyle(name="LedgerMono", parent=styles["Code"], fontName="Courier", fontSize=6.5, leading=8, wordWrap="CJK"))

    def page_marks(canvas, doc):
        canvas.saveState()
        canvas.setFillColor(colors.HexColor("#0c1915"))
        canvas.rect(0, letter[1] - 43, letter[0], 43, fill=1, stroke=0)
        canvas.setFillColor(colors.HexColor("#8fe0bd"))
        canvas.setFont("Helvetica-Bold", 9)
        canvas.drawString(48, letter[1] - 27, "CARBONLEDGER  /  INDEPENDENT EVIDENCE REVIEW")
        canvas.setStrokeColor(colors.HexColor("#d6dfdb"))
        canvas.line(48, 37, letter[0] - 48, 37)
        canvas.setFillColor(colors.HexColor("#52655e"))
        canvas.setFont("Helvetica", 7)
        canvas.drawString(48, 25, "Independent reconciliation against a specified dataset snapshot")
        canvas.drawRightString(letter[0] - 48, 25, f"Page {doc.page}")
        canvas.restoreState()

    story = [Paragraph("Retirement evidence dossier", styles["LedgerTitle"]), Paragraph("Prepared from published registry project data. Transaction-level evidence is evaluated separately and may remain unavailable.", styles["LedgerBody"]), Spacer(1, 7)]
    summary = Table([["VERDICT", Paragraph(escape(audit_result["verdict"]), styles["LedgerBody"]), "SNAPSHOT", Paragraph(escape(audit_result.get("snapshot", "unknown")), styles["LedgerMono"])], ["ENGINE / POLICY", Paragraph(escape(f"{audit_result.get('engine_version')} / {audit_result.get('policy_version')}"), styles["LedgerBody"]), "SOURCE HASH", Paragraph(escape(audit_result.get("dataset_sha256", "not provided")), styles["LedgerMono"])]], colWidths=[76, 154, 72, 202])
    summary.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#edf4f1")), ("TEXTCOLOR", (0, 0), (0, -1), colors.HexColor("#52655e")), ("TEXTCOLOR", (2, 0), (2, -1), colors.HexColor("#52655e")), ("FONTNAME", (0, 0), (-1, -1), "Helvetica"), ("FONTNAME", (1, 0), (1, 0), "Helvetica-Bold"), ("FONTSIZE", (0, 0), (-1, -1), 7), ("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEADING", (0, 0), (-1, -1), 10), ("GRID", (0, 0), (-1, -1), .35, colors.HexColor("#d2ded8")), ("LEFTPADDING", (0, 0), (-1, -1), 7), ("RIGHTPADDING", (0, 0), (-1, -1), 7), ("TOPPADDING", (0, 0), (-1, -1), 7), ("BOTTOMPADDING", (0, 0), (-1, -1), 7)]))
    story += [summary, Paragraph("Executive summary", styles["LedgerSection"]), Paragraph("This is an independent reconciliation against the named snapshot. A project record is contextual evidence only. Berkeley v2026-10 has no transaction-level serial ranges or retirement beneficiaries, so the retirement verification remains insufficient even when the project is present.", styles["LedgerBody"]), Paragraph("This dossier is not an official registry certificate, assurance opinion, or legal determination. Retirement verification does not prove environmental additionality, ownership, permanence, or entitlement to a climate claim.", styles["LedgerBody"])]

    submitted = audit_result["input"]
    details = [["Registry", escape(submitted["registry"])], ["Project ID", escape(submitted["project_id"])], ["Certificate serial text", escape(submitted["serial_text"]).replace("\n", "<br/>")]]
    if submitted.get("claimed_quantity") is not None: details.append(["Claimed quantity", str(submitted["claimed_quantity"])])
    if submitted.get("vintage") is not None: details.append(["Claimed vintage", str(submitted["vintage"])])
    if submitted.get("claimed_beneficiary"): details.append(["Claimed beneficiary", escape(submitted["claimed_beneficiary"])])
    detail_table = Table([[Paragraph(f"<b>{escape(label)}</b>", styles["LedgerBody"]), Paragraph(value, styles["LedgerBody"])] for label, value in details], colWidths=[126, 378])
    detail_table.setStyle(TableStyle([("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#f4f7f6")), ("GRID", (0, 0), (-1, -1), .35, colors.HexColor("#dce4e0")), ("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 7), ("RIGHTPADDING", (0, 0), (-1, -1), 7), ("TOPPADDING", (0, 0), (-1, -1), 6), ("BOTTOMPADDING", (0, 0), (-1, -1), 6)]))
    story += [Paragraph("Certificate details", styles["LedgerSection"]), detail_table]
    project = audit_result.get("project")
    story.append(Paragraph("Registry reconciliation", styles["LedgerSection"]))
    if project:
        story.append(Paragraph(f"Project found: {escape(project.get('name', ''))} ({escape(project.get('registry', ''))} {escape(project.get('project_id', ''))}). Evidence reference: {escape(project.get('source_worksheet', ''))} row {project.get('source_row', '')}.", styles["LedgerBody"]))
    else:
        story.append(Paragraph("No matching registry-qualified project was found in this snapshot.", styles["LedgerBody"]))
    rule_rows = [["CHECK", "RESULT", "EVIDENCE OR LIMITATION"]]
    for check in audit_result.get("checks", []):
        rule_rows.append([Paragraph(escape(check.get("name", "Check")), styles["LedgerBody"]), Paragraph(escape(check.get("status", "UNKNOWN")), styles["LedgerBody"]), Paragraph(escape(check.get("detail", check.get("evidence", "No additional evidence"))), styles["LedgerBody"])])
    checks = Table(rule_rows, colWidths=[120, 66, 318], repeatRows=1)
    checks.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#e7efeb")), ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"), ("FONTSIZE", (0, 0), (-1, 0), 7), ("GRID", (0, 0), (-1, -1), .35, colors.HexColor("#dce4e0")), ("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 6), ("RIGHTPADDING", (0, 0), (-1, -1), 6), ("TOPPADDING", (0, 0), (-1, -1), 5), ("BOTTOMPADDING", (0, 0), (-1, -1), 5)]))
    story += [Paragraph("Rule results", styles["LedgerSection"]), checks, Paragraph("Recommended next actions", styles["LedgerSection"])]
    for action in audit_result.get("next_actions", []): story.append(Paragraph(f"- {escape(action)}", styles["LedgerBody"]))
    story.append(KeepTogether([Paragraph("Methodology, provenance, and limitations", styles["LedgerSection"]), Paragraph("Serial overlap requires complete registry-specific namespaces and inclusive exact-integer intervals. The selected Berkeley snapshot has no individual transaction serials; aggregates are never expanded into serial ranges. Missing records remain unknown.", styles["LedgerBody"]), Paragraph("Pamela Quartson, Barbara K Haya, Tyler Bernard, Aline Abayo, Xinyun Rong, Ivy S So, Micah Elias. (2026). Voluntary Registry Offsets Database v2026-10, Berkeley Carbon Trading Project, University of California, Berkeley. CC BY 4.0.", styles["LedgerSmall"]), Paragraph(f"Source URL: {escape(provenance.get('source_url', ''))}", styles["LedgerSmall"]), Paragraph(f"Dataset SHA-256: {audit_result.get('dataset_sha256', 'not provided')}", styles["LedgerMono"]), Paragraph(f"Reproducibility hash: {audit_result.get('reproducibility_hash', 'not provided')}", styles["LedgerMono"])]))
    document.build(story, onFirstPage=page_marks, onLaterPages=page_marks)
    return Response(buffer.getvalue(), media_type="application/pdf", headers={"content-disposition": "attachment; filename=carbonledger-evidence-dossier.pdf", "cache-control": "no-store"})
