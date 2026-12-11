# What the example supports

These are human interpretations of the synthetic records. Read them alongside [the generated ledger](ledger.md).

| Claims | Evidence | Suggested manuscript change |
|---|---|---|
| C1, C2, C5 | Both rate series cover p01–p04. The redesigned mean is 18.0/4, the reference mean is 20.0/4, and all redesigned passes meet the target. The fixture contains no pre-redesign pass/fail series. | “All four redesigned passes met the service target. Their mean throughput was 4.5 Mbit/s, compared with 5.0 Mbit/s for the reference configuration on the same passes.” |
| C3 | The file identifies four test passes. It contains no complete campaign roster. | “Mean throughput on the four test passes was 4.5 Mbit/s.” |
| C4 | The latency series is labeled simulation. Its four observations sum to 48 ms. No device timing log is supplied. | “Simulated command latency averaged 12 ms on the four test passes.” |
| C6 | There is no intermittent-blockage series in the supplied receipts. | Withhold the numeric claim pending a blockage dataset with a documented sampling unit. |

This fixture cannot tell whether the redesigned system would meet a real-time deadline on hardware.
