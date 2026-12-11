# ntn-paper-evidence

[简体中文](README_CN.md) · [Agent instructions](skills/ntn-paper-evidence/SKILL.md) · [Example ledger](examples/ledger.md) · [MIT license](LICENSE)

A read-only Agent Skill for tracing claims in satellite-communications papers to their supporting equations, code, figures and result records. A small offline Python checker reproduces numerical claims from a curated mapping. The agent handles interpretation and missing links.

**What recovered?** In the fictional example, all four redesigned passes meet a service target. The paper also claims throughput recovered. The same four passes give 4.5 Mbit/s after redesign and 5.0 Mbit/s for the reference. The ledger separates those claims so an author can correct the second while keeping the first. A third claim uses a simulation time as hardware evidence. Its arithmetic agrees and its evidence class does not.

## Install and use

~~~sh
npx skills add zcj-hitwh/ntn-paper-evidence --skill ntn-paper-evidence
~~~

Try: “Trace the strongest claim in our abstract to the figure, plotting column and result rows. Check the sample keys and evidence class. Give me the narrowest sentence that the evidence supports.”

## Reproduce the synthetic example

Run from the repository root with Python 3.9 or newer. The checker uses only the standard library, makes no network requests and writes to stdout.

~~~sh
python -X utf8 skills/ntn-paper-evidence/scripts/check_evidence.py examples/claims.json
python -X utf8 skills/ntn-paper-evidence/scripts/check_evidence.py examples/claims.json --format json
python -B -m unittest discover -s tests -v
~~~

The example intentionally exits **1** and produces six rows: two matches, one numerical contradiction, two scope mismatches and one unresolved claim. Exit 2 indicates an input error. See the [input contract](skills/ntn-paper-evidence/references/ledger-format.md) to adapt the checker to your own paper. The [editor's notes](examples/editor_notes.md) show how to turn findings into bounded manuscript revisions.

**Companion project:** [satcom-audit](https://github.com/zcj-hitwh/satcom-audit) checks assumptions in a satellite simulation. This skill starts at an individual sentence and asks how far the available evidence supports it. It does not automatically parse PDFs, establish causation or verify the truth of curator-supplied metadata. All public research examples here are synthetic.
