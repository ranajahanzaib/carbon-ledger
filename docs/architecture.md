# Architecture

```text
Browser ── same-origin /api ──> Next.js API proxy ── HTTP ──> FastAPI analytics
                                     │                           │
                                     └─ production edge option ─> Cloudflare Worker ── HTTPS ──┘
                                                                  ├─ DuckDB over Parquet
Berkeley v2026-10 XLSX ── OpenPyXL normalizer ── Parquet snapshot ─┘
```

Workbook discovery, source normalization, DuckDB queries, and serial arithmetic live in the Python service. The edge Worker is a constrained HTTP gateway; Python, Polars, PyArrow, and DuckDB are not bundled into a Workers runtime. In local and production web deployments, the Next.js API route proxies same-origin `/api/*` requests to FastAPI; the Worker can serve as an alternate API gateway.

The project catalog is source-backed. Audit submissions are stateless: certificate text is validated by Pydantic, queried against the snapshot for project presence, and returned to the requesting browser with an insufficiency verdict. The service does not persist audit inputs or generated reports. Rating and audit-evidence routes validate user-supplied JSON previews without activating those records. The architecture has no tenant authentication, persistent audit store, R2 snapshot/report publication, snapshot switching, or watchlists.

The Parquet file is an attributed derived copy of the CC BY 4.0 workbook data. Its manifest identifies the source version and checksum. Ingestion stages the transformed data before replacing the active file. A transaction source must have documented reuse rights and provenance before it can support serial reconciliation.
