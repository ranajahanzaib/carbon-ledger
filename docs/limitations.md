# Limitations

- Berkeley v2026-10 project and annual aggregate data cannot verify individual retirement certificates.
- No serial numbers, transaction IDs, or retirement beneficiary fields are present in the imported workbook.
- No independent ratings or structured audit findings are bundled. JSON preview routes preserve user-supplied information but do not store, publish, or independently verify it.
- Dataset updates require a manual/reproducible import; there is no scheduled silent replacement.
- User audits and generated PDFs are stateless; there is no sign-in, tenant isolation, or private report library.
- There is no R2 snapshot/report storage, database-backed audit history, snapshot rollback, or persistent rating/evidence catalog.
- The available routes are overview, project explorer, retirement workbench, rating preview, audit evidence preview, data sources, and methodology. Retirement ledger, project dossiers, conflict investigation, beneficiary exploration, project comparison, saved reports, watchlists, and snapshot history are outside this release.
- Automated accessibility conformance testing and performance benchmarks have not been published. The interface has not been audited or certified for WCAG 2.2 AA.
- A generic serial text parser and pairwise interval endpoint are available for caller-supplied namespaces only. They do not validate registry-specific formats or query retirement evidence.

Missing transaction evidence yields an unknown or insufficient result rather than a verification pass.
