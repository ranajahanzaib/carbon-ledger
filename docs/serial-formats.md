# Serial formats

The Berkeley v2026-10 workbook contains no serial format examples. CarbonLedger therefore does not claim to parse Verra, ACR, CAR, ART, Gold Standard, or Isometric serial formats. The interval primitives and generic syntax preview require a user-supplied complete namespace and exact integer endpoints. This does not validate a registry grammar, serial authenticity, or retirement evidence; no registry transaction source is connected.

The generic parser accepts nonnegative integer values or inclusive `start-end` / `start..end` ranges, separated by commas, semicolons, or line breaks. A namespace is supplied separately and applied to each interval. The parser preserves each original token and returns all integer values as decimal strings. Its reported total is the union quantity, so repeated or overlapping submitted ranges are not double-counted. This grammar is an input utility, not a claim about any registry serial format.

Registry-specific parsing requires an authorized source that documents the serial grammar and namespace. Any parser must preserve original values and cover individual serials, disjoint ranges, large integers, leading zeros, and malformed or reversed ranges. Annual totals cannot establish serial ranges.
