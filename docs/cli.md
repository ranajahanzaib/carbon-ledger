# CLI and data commands

The ingestion command is available via `uv run`:

```bash
uv run --project services/analytics --directory services/analytics python -m app.ingestion.berkeley --discover
uv run --project services/analytics --directory services/analytics python -m app.ingestion.berkeley
uv run --project services/analytics --directory services/analytics python -m app.ingestion.berkeley --input /path/to/authorized-workbook.xlsx
```

With no `--input`, the command downloads the pinned Berkeley v2026-10 workbook from the official source and writes the normalized Parquet snapshot and manifest. Discovery lists worksheet names, workbook extents, and populated cells near the top of each sheet; formatted Excel extents are not treated as data columns. Schema drift or duplicate project identifiers stops activation.

Install the `carbonledger` CLI with `uv sync --project services/analytics`. Its first command is a generic, explicitly namespaced integer parser; it does not validate a registry-specific serial format or compare against retirement records:

```bash
uv run --project services/analytics --directory services/analytics carbonledger serial parse \
  --namespace 'registry:scheme:unit' --input '100-199, 250'
```

Machine-readable JSON is the default. Add `--human` for a terminal table, `--input @path.txt` to read a file, or omit `--input` to read stdin. Invalid syntax exits with code 2. The CLI provides dataset discovery/import and generic serial syntax preview; project inspection and report export commands are outside the current CLI surface.
