# CarbonLedger

CarbonLedger is an open-source research workbench for exploring voluntary carbon-credit project records and evaluating published evidence. It pairs a FastAPI + DuckDB analytics service and Python CLI with a Next.js workspace backed by the Berkeley Carbon Trading Project Voluntary Registry Offsets Database (**v2026-10**).

> CarbonLedger is not an official registry, certification authority, environmental quality score, or legal opinion. The included Berkeley snapshot is project-level and does not contain individual retirement transactions, serial ranges, or beneficiary fields, so certificate-level retirement checks report `INSUFFICIENT EVIDENCE` rather than fabricating a pass or conflict.

![CarbonLedger Integrity Overview](docs/screenshots/overview.png)

## What problem it solves

Carbon-market due diligence often conflates project-level registry listings with transaction-level retirement proof, or mixes incompatible rating scales without provenance. CarbonLedger separates what a published dataset can actually establish from what remains unknown:

- **Explicit evidence boundaries:** Checks distinguish `PASS`, `FAIL`, and `UNKNOWN` per criterion and require source-backed records before issuing a verdict.
- **Exact integer interval arithmetic:** Serial ranges are parsed and compared as arbitrary-precision integers within explicit namespaces (`overlap_count = max(0, min(a.end, b.end) - max(a.start, b.start) + 1)`), never inferred from aggregate totals.
- **Reproducible provenance:** Every snapshot carries its release metadata, SHA-256 digest, and source capability report.

## Key features

- **Integrity overview (`/`):** Snapshot totals (`12,015` projects, `2,742,052,432` tCO2e issued, `1,603,918,722` tCO2e retired), annual issuance/retirement activity (2015–2026), registry coverage breakdown, and explicit transaction-data limitations.
- **Project explorer (`/projects`):** Search by project name, ID, or developer and filter across ACR, ART, CAR, Gold Standard (`GOLD`), Isometric (`ISO`), and Verra (`VCS`).
- **Retirement workbench (`/verify`):** Live serial-interval syntax preview, project-presence verification against the active snapshot, deterministic reproducibility hash, and JSON evidence / PDF dossier exports.
- **Rating & audit evidence previews (`/ratings`, `/audit-evidence`):** Validate user-supplied JSON records while preserving original provider scales and source classifications; preview records are never stored or applied to verdicts.
- **Data sources & methodology (`/data-sources`, `/methodology`):** Source attribution, SHA-256 provenance, capability boundaries, and verdict definitions.
- **CLI & OpenAPI service:** `carbonledger` CLI for explicit-namespace serial interval parsing, plus FastAPI endpoints with interactive `/docs`.

## Screenshots

### Project explorer

Search and filter across 12,015 indexed projects with registry, country, scope, status, and aggregate issuance/retirement totals.

![CarbonLedger Project Explorer](docs/screenshots/projects-explorer.png)

### Retirement workbench

Live serial-interval parsing, source-backed project checks, explicit `UNKNOWN` reporting where transaction data is absent, and JSON/PDF evidence export.

![CarbonLedger Retirement Workbench](docs/screenshots/retirement-workbench.png)

### Data sources & provenance

Published snapshot metadata, SHA-256 verification, and explicit capability boundaries for the Berkeley v2026-10 release.

![CarbonLedger Data Sources](docs/screenshots/data-sources.png)

## Data snapshot

The repository includes a normalized Berkeley Carbon Trading Project Voluntary Registry Offsets Database **v2026-10** snapshot (data through October 31, 2026): **12,015** unique project rows across ACR, ART, CAR, Gold Standard, Isometric, and Verra.

- Normalized Parquet data and provenance manifest are checked in under `data/processed/` and `data/manifests/`.
- Attribution and CC BY 4.0 terms are in [ATTRIBUTION.md](./ATTRIBUTION.md) and [DATA_LICENSES.md](./DATA_LICENSES.md).
- See the measured [data capability report](./docs/data-capabilities.md).

## Quick start

Prerequisites: Python 3.12+, [uv](https://docs.astral.sh/uv/), Node.js 22+, [pnpm](https://pnpm.io/), and optionally Docker Compose.

Install dependencies:

```bash
make install
```

Start the FastAPI analytics server (port `8000`):

```bash
make dev-api
```

In a second terminal, start the Next.js web application (port `3000`):

```bash
pnpm dev
```

Open [http://localhost:3000](http://localhost:3000). The analytics API and interactive OpenAPI documentation are available at [http://localhost:8000](http://localhost:8000) and [http://localhost:8000/docs](http://localhost:8000/docs).

### Docker Compose

Start both services together:

```bash
docker compose up --build
```

### Re-ingesting the Berkeley workbook

The active Parquet release is included, so local startup does not require Berkeley or Cloudflare credentials. To fetch and re-ingest the official workbook:

```bash
make data-fetch
make data-inspect
make data-coverage
```

To inspect or import an existing local `.xlsx` workbook without downloading:

```bash
uv run --project services/analytics --directory services/analytics python -m app.ingestion.berkeley --discover --input /path/to/workbook.xlsx
uv run --project services/analytics --directory services/analytics python -m app.ingestion.berkeley --input /path/to/workbook.xlsx
```

## CLI & API usage

Parse explicit-namespace integer serial intervals from the CLI:

```bash
uv run --project services/analytics --directory services/analytics \
  carbonledger serial parse --namespace 'registry:scheme:unit' --input '100-199, 250'
```

Note: The CLI parses explicit-namespace integer syntax only; it does not infer registry formats or verify a retirement against published records. See [docs/cli.md](./docs/cli.md) and [docs/api.md](./docs/api.md) for full details.

## Architecture

- `services/analytics`: FastAPI, Pydantic, DuckDB project queries, workbook ingestion, exact integer interval primitives, and property-based tests.
- `apps/web`: Next.js App Router, strict TypeScript, Tailwind CSS, and responsive workspace views.
- `packages/api-client`: Typed OpenAPI client shared by the web app.
- `infrastructure/cloudflare`: Workers edge gateway configuration for a separately deployed Python analytics origin.
- `data`: CC BY 4.0 derived project snapshot, source manifest, and schema definitions.

See [docs/architecture.md](./docs/architecture.md) for the system overview.

## Testing & verification

Run the backend unit and property-based test suite:

```bash
make test
```

Run frontend linting and production build:

```bash
make lint
make build
```

## Source constraints

The Berkeley workbook license does not grant rights to its separately linked raw registry files. Any serial-level adapter must use a documented source that permits reuse and preserve original serial text, namespaces, record IDs, source references, and transaction corrections. Individual serials must never be inferred from aggregate totals. Rating and audit evidence appears only when authorized source records are available.

## Attribution & terms

Third-party data and generated runtime declarations retain their own terms. See [DATA_LICENSES.md](./DATA_LICENSES.md) and [CONTRIBUTING.md](./CONTRIBUTING.md).

## License & custom work

[![Hire me](https://img.shields.io/badge/Open%20to%20work-work%40withrana.com-brightgreen)](mailto:work@withrana.com) [![LinkedIn](https://img.shields.io/badge/LinkedIn-workwithrana-0A66C2?style=flat&logo=linkedin&logoColor=white)](https://www.linkedin.com/in/workwithrana)
[![Upwork](https://img.shields.io/badge/Upwork-Hire%20Me-14A800?style=flat&logo=upwork&logoColor=white)](https://www.upwork.com/freelancers/~01bbcf6edb91a8df5f)
[![Contra](https://img.shields.io/badge/Contra-Hire%20Me-000000?style=flat)](https://contra.com/ranajahanzaib/)

**License:** MIT, see [LICENSE](LICENSE). Free for personal, academic, and commercial use.

**Author:** Rana Jahanzaib

**Need this built for your stack?** Email me what you're working on: work@withrana.com
