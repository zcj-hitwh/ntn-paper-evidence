# Evidence mapping and input contract

The agent assembles a manifest from the author's materials. The human reviewer should be able to disagree with that mapping: a correct computation from the wrong column can still describe the wrong experiment. Keep the author's text next to the mapping.

## Inputs for the numerical helper

The positional argument is a UTF-8 JSON file with three keys, `manuscript`, `receipts`, and `claims`. The first two are paths relative to the manifest directory and must resolve inside it. Files are opened read-only. Use UTF-8 and quote JSON strings normally. No YAML, TeX or Python from the manuscript is executed.

| Claim field | Meaning |
|---|---|
| id, quote | Unique ID and exact passage on one source line. The quote must occur exactly once and contain the stated numeral. For .tex files the checker skips ordinary percent comments. It does not expand TeX or parse verbatim environments. |
| series | Receipt series to use. Each row in the series is included. |
| population, n | Named population and positive integer number of distinct sample keys expected by the assertion. Define the actual keys, sampling unit and exclusions in the evidence notes. |
| kind | simulation, measurement, or analysis. The class comes from the curator. Inspect the original artifact before accepting it. |
| metric, unit | Exact identifiers matching the receipts. A count of successful rows uses the underlying Boolean metric, unit `boolean`. |
| op | Equal-weight `mean`, `sum`, or `count_true` (sum of 0/1 values). No automatic unit conversion, weighting, interval estimation, or across-series pairing. |
| stated | Decimal string exactly as displayed, e.g. `"5.0"`. Up to 32 integer and 16 fractional digits. Exact rational arithmetic, rounded half away from zero once, at the quote's precision. |

CSV columns are `series,sample,population,kind,metric,unit,value`. Each series describes one population, evidence class, metric and unit. A sample key occurs once per series. Use a compound key such as `network/slot/draw` when needed. For an equal-network estimate, supply one verified network summary per row and preserve its upstream aggregation in the manual ledger. Missing samples within a population of the right size are only detectable against a separate expected-key manifest.

## From a claim to a bounded replacement

For a claim of *restored throughput*, collect baseline, impaired and redesigned controls, their units and matched sample keys. Check the reference statistic independently. In the demo the reference values sum to 20.0 and redesigned values sum to 18.0 across the same four named passes. The mean fell from 5.0 to 4.5 Mbit/s even though all four redesigned passes met the service target. This paired interpretation is a human cross-series check beyond the helper's row-level outputs.

Do not write “restored service” without checking that the service target failed under the impaired control. If only the redesigned records exist, say “met the target on all four passes.” For a theorem, ask which fields, users and times the equivalence preserves. For a runtime claim, identify the platform, the deadline and excluded work. An iteration count cannot establish latency.

## Verdict and exit codes

`MATCH` verifies the declared statistic, denominator and metadata. `CONTRADICTED` means the same scoped series gives a different numerical value. `SCOPE_MISMATCH` means a population, sample count, metric, unit or evidence class differs; the broader claim remains unverified. `UNRESOLVED` covers a missing/ambiguous quote, missing numeral or absent series. None of these validates a model, a paper, or a causal interpretation.

The CLI returns 0 when all curated checks match, 1 when at least one needs review, and 2 for invalid inputs or usage. JSON output includes original quote locations, CSV line numbers, sample IDs, asserted and observed scope, and the exact fraction for a computed statistic. Both formats include SHA-256 hashes of the three inputs.
