# Manuscript evidence ledger

Manuscript: manuscript.tex. Receipts: receipts.csv.

| ID / source line | Quoted claim | Series / CSV lines | Computed | Check | Evidence |
|---|---|---|---:|---|---|
| C1 / 4 | With reallocation, all 4 simulated passes met the service target. | service / 2, 3, 4, 5 | 4 | MATCH | Declared statistic and scope agree. |
| C2 / 5 | Reallocation restored the reference mean throughput of 5.0 Mbit/s. | adapted / 6, 7, 8, 9 | 4.5 | CONTRADICTED | Receipt statistic differs at the quoted precision. |
| C3 / 6 | The mean throughput across the entire campaign was 4.5 Mbit/s. | adapted / 6, 7, 8, 9 | — | SCOPE_MISMATCH | population: claim=entire-campaign, receipts=four-test-passes |
| C4 / 7 | Hardware measurements gave a mean command latency of 12 ms. | latency / 14, 15, 16, 17 | — | SCOPE_MISMATCH | kind: claim=measurement, receipts=simulation |
| C5 / 8 | The reference configuration averaged 5.0 Mbit/s on the four test passes. | reference / 10, 11, 12, 13 | 5.0 | MATCH | Declared statistic and scope agree. |
| C6 / 9 | Under intermittent blockage the mean throughput was 3.0 Mbit/s. | blocked / — | — | UNRESOLVED | No receipts for this series. |

Input SHA-256 digests

- manifest: `fff3fb1de7b807f1e5d80dd602c78e805899c651b8aab0850b115909eb52122a`
- manuscript: `4bc669a1c6b117a0f2af9cba652aa674f00ab050cb8e2a544fbb0abfe5fa73cd`
- receipts: `47b1d7a3a03e5d18eb740d97d03c6e4537e491bfecf710fe38acaa8ed8cd0a96`
