# Integrity rules

Current audit policy version: `baseline-1`.

| Check                                   | Current behavior                                                                                                                   |
| --------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------- |
| Project existence                       | PASS only when the registry-qualified project ID occurs in the active source project table.                                        |
| Serial syntax preview                   | PASS when generic integer/range syntax parses under a user-supplied namespace; this does not establish registry-specific validity. |
| Serial validity/reconciliation/coverage | UNKNOWN: no source serial schema or transaction rows.                                                                              |
| Retirement conflict                     | UNKNOWN: no transaction serial intervals to compare.                                                                               |
| Quantity consistency                    | UNKNOWN: project-level aggregates cannot corroborate a submitted retirement quantity.                                              |
| Beneficiary disclosure/match            | UNKNOWN: no retirement beneficiary field exists.                                                                                   |
| Vintage/date                            | UNKNOWN at certificate transaction level.                                                                                          |
| Project status                          | Source project status may be shown as contextual data, not as a certificate check.                                                 |
| Ratings and audit evidence              | UNKNOWN; no sourced records are activated. JSON preview submissions are not evidence in an audit.                                  |
| Evidence completeness                   | INSUFFICIENT for a retirement verification with this snapshot alone.                                                               |

The current audit route therefore always returns `INSUFFICIENT EVIDENCE`, even when project existence passes. No aggregate integrity score is computed.
