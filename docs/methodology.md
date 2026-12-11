# Verification methodology

CarbonLedger is an independent reconciliation tool, not a registry, certification authority, assurance opinion, or legal determination.

## Evidence and missing values

Every dataset result is tied to a named snapshot and source row. Missing data remains unknown. Project-level aggregates do not substantiate an individual retirement. The current Berkeley v2026-10 workbook has no transaction serials or retirement beneficiaries, so the retirement workbench cannot return a verified verdict from this source alone.

## Serial intervals

Serial comparisons require a complete, registry-defined namespace. Within one namespace, inclusive integer ranges `[a, b]` and `[c, d]` intersect in `max(0, min(b,d)-max(a,c)+1)` units. Different namespaces are incomparable. Integer identifiers remain exact. The current source has no serial examples, so registry parsers are intentionally not inferred from numeric suffixes.

## Verdicts

- **VERIFIED AGAINST SNAPSHOT** requires positive transaction-level reconciliation evidence and all mandatory policy checks.
- **REVIEW REQUIRED** applies when records are sufficiently present but non-blocking questions remain.
- **CONFLICT DETECTED** requires a material contradiction in distinct source records.
- **INSUFFICIENT EVIDENCE** applies when required records or serial coverage are absent or unsupported.

Successful reconciliation does not prove environmental additionality, permanence, ownership, or entitlement to a climate claim.
