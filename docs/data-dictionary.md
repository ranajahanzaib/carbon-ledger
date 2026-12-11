# Data dictionary

The source mapping is implemented in `services/analytics/app/ingestion/berkeley.py` and validated against the `PROJECTS` worksheet headings before a snapshot is activated.

| Normalized field                              | Source heading                                                       | Meaning / caveat                                                                                        |
| --------------------------------------------- | -------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------- |
| `project_id`                                  | Project ID                                                           | Original registry project identifier, kept as text.                                                     |
| `name`                                        | Project Name                                                         | Original project name.                                                                                  |
| `registry`                                    | Voluntary Registry                                                   | Berkeley registry code (ACR, ART, CAR, GOLD, ISO, VCS).                                                 |
| `status`                                      | Voluntary Status                                                     | Registry status as harmonized by Berkeley.                                                              |
| `scope`, `type`                               | Scope, Type                                                          | Berkeley classification; taxonomy is not an independent quality grade.                                  |
| `methodology`                                 | Methodology / Protocol                                               | Original/harmonized methodology text; missing on 15.54% of project rows.                                |
| `region`, `country`, `state`, `site_location` | Region, Country, State, Project Site Location                        | Location text. Only country and region are populated for all rows; no project coordinates are supplied. |
| `developer`                                   | Project Developer                                                    | Project participant field; never treated as retirement beneficiary.                                     |
| `issued`, `retired`, `remaining`              | Total Credits Issued, Total Credits Retired, Total Credits Remaining | Berkeley project aggregates, not individual transactions.                                               |
| `issued_by_vintage`                           | X–BB                                                                 | 1996–2026 aggregate credit quantity by vintage.                                                         |
| `retired_or_canceled_by_year`                 | BC–CG                                                                | 1996–2026 aggregate retired/cancelled quantity by event year; these are not transaction rows.           |
| `remaining_by_vintage`                        | CH–DL                                                                | 1996–2026 aggregate remaining quantity by vintage.                                                      |
| `issued_by_issue_year`                        | ED–FH                                                                | 1996–2026 aggregate issued quantity by registry issuance year.                                          |
| `project_url`                                 | Project Website                                                      | Source-provided URL, present for 5.61% of rows.                                                         |
| `source_worksheet`, `source_row`              | Import provenance                                                    | Exact workbook worksheet and row used for the normalized record.                                        |
| `source_snapshot`                             | Import provenance                                                    | `berkeley-v2026-10`.                                                                                    |

The data manifest contains row counts, measured field coverage, hash, source attribution/license, version and transformation metadata. Nulls are preserved rather than imputed.
