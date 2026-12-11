# Contributing

Contributions that improve data quality, source transparency, usability, accessibility, and reliability are welcome. For substantial changes, open an issue to discuss the scope before submitting a pull request.

## Development setup

Requirements: Python 3.12 or later, [uv](https://docs.astral.sh/uv/), Node.js 22 or later, and [pnpm](https://pnpm.io/).

```bash
git clone https://github.com/ranajahanzaib/carbon-ledger.git
cd carbon-ledger
make install
```

Start the analytics API with `make dev-api` and the web application in another terminal with `pnpm dev`. The checked-in project snapshot supports local development without external credentials.

## Before opening a pull request

Run the checks relevant to your change:

```bash
make test
make lint
make build
```

Include tests for behavior changes and update documentation when commands, API contracts, source coverage, or product limitations change. Keep changes focused and describe user-visible behavior and verification in the pull request.

## Data and evidence contributions

Do not add registry records, ratings, audit findings, coordinates, or source claims without a documented source and permission to reuse them. Preserve original values, source identifiers, retrieval details, license terms, and provenance. Keep provider rating scales separate. Synthetic fixtures must be labeled and isolated from source data. Never infer retirement serials or beneficiaries from project aggregates or project participants.

Use the issue templates to report reproducible defects or propose features. Do not include certificate contents, beneficiary details, credentials, or other private data in public issues.
