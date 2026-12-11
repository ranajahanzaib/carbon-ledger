# Audit evidence

The Berkeley snapshot contains no structured Carbon Market Watch findings, academic finding set, or registry-issued review/suspension notices. A source link in a project row is not itself a finding. Imported records retain their original classification—allegation, research conclusion, registry determination, public response, or other—and their own attribution and evidence references.

`POST /v1/audit-evidence/import-preview` accepts JSON finding records with source name and URL, source license, publication date, project reference where known, finding category, original source classification and text, optional source severity, response URL, and documented resolution. The endpoint validates and hashes a stateless preview; it does not persist or independently verify submitted claims, and it does not affect audit verdicts.
