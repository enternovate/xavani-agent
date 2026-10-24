# Basis register

Every design target in this program has a basis row. A row states a behaviour
and a number. The row does not name the product it came from.

The underlying sources are held in a private research log outside this
repository. That log is reference material only. No line of it is shipped, and
no task in this plan reads it.

A target without a basis row is a guess. Delete it or mark it as a guess.

## Structure targets

| # | Basis | What it implies for Xavani |
| --- | --- | --- |
| B1 | A measured 78 MB Rust harness ships one binary, three crates and a Bazel build. | A Rust core ships as one binary and needs an SDK surface. We port the hot path and not the tools. |
| B2 | A measured hybrid harness carries 76 MB of TypeScript plus 11 MB of Rust. It offers 60+ providers, 31 tools, 14 LSP ops and 28 DAP ops. | A hybrid wins. TypeScript or a WebView for the UI and Rust for the tool core. Provider breadth and IDE wiring are score levers. |
| B3 | A measured 62 MB TypeScript harness separates apps, packages, a native layer and golden snapshots. | A plugin boundary plus golden snapshots keeps a large harness coherent. We adopt typed plugins and snapshot tests. |
| B4 | A measured 36 MB TypeScript harness ships packages, an SDK and a performance directory. | Shipping an SDK and tracking performance as a directory is normal at this scale. We ship `xv` as a library and a CLI. |
| B5 | A measured 0.5 MB Python harness improves itself with a propose, probe, compose loop. | A harness that improves itself does not need to be large. The recursive loop is the product. |
| B6 | A measured 42 MB TypeScript harness ships a native bridge, a licence directory and third-party code. | An MCP server with a native bridge needs licence triage and a bridge layer. |
| B7 | A measured 113 MB Python plus 40 MB TypeScript harness is the line we leave. | A rewrite is justified only where it buys score, cost or latency. |
| B8 | A measured 215 MB desktop harness is a workbench with an extension host and a remote story. | A serious desktop needs LSP, DAP, a palette and a plugin boundary. |
| B9 | A measured skill pack holds 25 flat `SKILL.md` files. | Skills are small data files. Vendoring them is cheap and the index cap is the only risk. |
| B10 | A measured skill catalog holds 27,125 files behind a control plane. | A catalog needs a control plane and a curation step. Copying it would swamp the repo. We curate 40 skills. |
| B11 | A measured harness taxonomy is a markdown requirement list. | The taxonomy is the requirement list. We map every section to a part and a gate. |

## Measured score and cost targets

| # | Basis | What it implies |
| --- | --- | --- |
| B12 | The best measured harness scores 40.4 at $0.64. The second scores 39.2 at $1.28. Both run at high effort. | Cost is a design goal and not a tuning step. Effort caps belong in the product. |
| B13 | A measured Rust harness scores 33.2 at $3.97 and 232 minutes. | Rust does not buy wall time. Context policy and step budget do. |
| B14 | Our own engine sits at 32.0 at $0.97 and 70 minutes. | A +11 point gain must come from policy and not from a language port. This is why Part 6.5 exists. |

## Owner policy, not evidence

| # | Policy | Why it cannot come from a measurement |
| --- | --- | --- |
| P15 | POPIA is the primary privacy regime. | The owner is in South Africa. |
| P16 | No telemetry, no analytics, no crash upload. | Every measured rival ships some cloud surface. We refuse it. |
| P17 | The 0.4 source is private. The public line stops at 0.3.0. | A business decision. |
| P18 | Bench runs cost money and need an approved budget. | Every rival hides its eval spend. We plan ours. |
| P19 | macOS 14 first, Windows second. | The owner's machine is macOS and the desktop is the first surface. |
| P20 | English is the source language. Korean and Simplified Chinese follow. | The repo already carries `ko` and `zh-Hans` docs. |

## What a basis row may never contain

- A product name.
- A repository name or URL.
- A file path inside another product.
- A commit hash from another product.

The brand check fails the build on any of these.