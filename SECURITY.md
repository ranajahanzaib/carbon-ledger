# Security Policy

## Reporting a vulnerability

Report vulnerabilities through [GitHub private vulnerability reporting](https://github.com/ranajahanzaib/carbon-ledger/security/advisories/new). Include the affected version, impact, and steps to reproduce. Do not include private certificates, beneficiary information, credentials, or report contents in public issues.

Please do not probe third-party registries or services while investigating a vulnerability. Reports should target CarbonLedger code and infrastructure only.

## Data handling

The local analytics API processes audit inputs in memory and does not persist or log them. The application has no authentication, tenant isolation, or private report storage. Do not submit confidential production records to a public or shared deployment.
