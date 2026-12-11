# API

FastAPI serves OpenAPI at `/openapi.json` and interactive docs at `/docs`.

Available endpoints:

| Method and path                            | Behavior                                                                                                                                                     |
| ------------------------------------------ | ------------------------------------------------------------------------------------------------------------------------------------------------------------ |
| `GET /health`, `GET /ready`                | Service and imported snapshot availability.                                                                                                                  |
| `GET /v1/overview`                         | Snapshot catalog totals, registry/scope summaries, annual aggregate series, and explicit zero transaction/serial/beneficiary counts.                         |
| `GET /v1/projects`                         | Parameterized search/filter/pagination over the active Parquet snapshot.                                                                                     |
| `GET /v1/projects/{registry}/{project_id}` | Registry-qualified source project record.                                                                                                                    |
| `POST /v1/serials/parse`                   | Parse a generic integer/range input under a caller-supplied complete namespace; explicitly not a registry-specific validation.                               |
| `POST /v1/serials/overlap`                 | Exact overlap arithmetic for two caller-supplied intervals; explicitly does not check published retirement evidence.                                         |
| `POST /v1/ratings/import-preview`          | Validate and hash a stateless JSON preview while preserving provider-specific ratings and attribution.                                                       |
| `POST /v1/audit-evidence/import-preview`   | Validate and hash a stateless JSON preview while preserving source classifications and response references.                                                  |
| `POST /v1/audits`                          | Stateless project-presence check; always insufficient without transaction serial and beneficiary evidence. Includes a deterministic substantive-result hash. |
| `POST /v1/reports`                         | Create a printable PDF dossier from a CarbonLedger audit JSON object. The response is not persisted.                                                         |

The API is stateless and has no authenticated accounts, private audit history, re-verification, snapshot administration, persistent rating/evidence activation, cursor pagination, rate limiting, or ETag support. Import previews do not persist records or independently validate source authority or licensing. Serial syntax and overlap endpoints are generic utilities; they do not load registry transactions or establish certificate validity.

Generate TypeScript OpenAPI types from a running service with:

```bash
ANALYTICS_OPENAPI_URL=http://localhost:8000 pnpm api:generate
```
