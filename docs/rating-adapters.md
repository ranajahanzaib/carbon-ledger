# Rating adapters

The Berkeley snapshot contains no Calyx Global, BeZero Carbon, Sylvera, or other provider ratings. Ratings remain provider-specific: CarbonLedger does not average or translate one provider's grade into another's. Gated services are not scraped.

`POST /v1/ratings/import-preview` accepts JSON records with a registry-qualified project ID, provider, original rating, provider scale, scope and date, source URL, source license, and optional methodology URL or source record ID. It validates fields and computes a content hash. The response is labeled `USER_SUPPLIED_UNVERIFIED`; records are not stored, independently checked for authorization, or included in audits.
