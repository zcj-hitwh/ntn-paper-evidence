---
name: ntn-paper-evidence
description: Trace NTN and satellite-communications manuscript claims to exact passages, equations, implementation sites, sample populations, receipts, and plotted values. Use for paper evidence ledgers, checking what a result supports, and drafting bounded corrections before submission.
---

# NTN paper evidence

Start with the sentence the author wants a reader to believe. Return one ledger row for each independently falsifiable assertion. A claim that service recovered and a claim that throughput recovered need separate rows even when the paper joins them with “and”.

1. **Locate the assertion.** Quote the shortest complete passage and record the manuscript version and a line, equation, table cell, or figure panel. Trace defined symbols to their first definition. Record the surrounding qualifier when it changes the claim. Report the requested sections actually covered.
2. **Write the comparison in full.** Identify the outcome, unit, comparator, population, aggregation order and evidence class (analysis, simulation or measurement). For “all”, find the denominator. For “improves”, identify both sides of the contrast. Record whether RF-chain, per-satellite or cluster power is held fixed.
3. **Follow the shortest sufficient chain.** For theory, identify the exact proposition, assumptions and quantifiers. For figures, trace the panel to its plotting column and the code that selected rows, then trace those rows to receipts. For runtime, identify the measured platform and which operations were timed. Record a path and line, function, row key or immutable version at each step. Label a missing link explicitly.
4. **Recompute what the records permit.** Match network, slot and realization keys before a paired contrast. Distinguish a mean over networks from a pooled slot mean. For a nonlinear metric, follow the definition's order of operations. For missing or duplicated pairs, report the key differences and withhold the paired estimate. A declining curve alone is no evidence of an error.
5. **Classify and qualify.** Use *supported*, *contradicted*, *scope mismatch* or *unresolved* for the manual verdict. Identify which portion is supported when a sentence mixes several claims. An arithmetic match cannot establish causation, global optimality, or validation on hardware. Record a narrower replacement sentence only if the supplied evidence supports it.
6. **Deliver the ledger.** Include quote and locator, source path and keys, comparison or calculation, sample scope, verdict, and a paste-ready correction or precise evidence request. Never silently adjust a plotted point, add missing observations, or infer measurements from simulated values. Return review notes by default. Edit originals or share material only if requested.

## Optional numerical check

Read [the schema and worked mapping](references/ledger-format.md) before creating a manifest. Run `python scripts/check_evidence.py --help` relative to this skill. The checker locates a literal quote, recomputes simple statistics from a named CSV series, and compares the declared sample and evidence type. It reads local files and writes its report to stdout. It does not infer what prose means, execute research code, inspect figures, or prove the origin of a file.

If only a PDF or aggregate table is available, give a partial ledger with page/panel/cell locations. Mark individual runs, distributions or hardware timing as unverified where the supplied record stops. Do not require the author to create a manifest for a qualitative audit.
