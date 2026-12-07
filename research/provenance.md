# Provenance by directory

Measured 2026-10-24. Every top-level directory gets an origin, the licence it
carries, the notice it needs, and what 0.4 does with it.

Two licence classes exist in this tree:

- **owned**: code we wrote. It carries the Xavani licence.
- **derived MIT**: code from the engine we forked. MIT requires the copyright line
  and the licence text to stay for as long as that code stays.

The only way to remove a derived notice is to remove the derived code.

| Directory | Origin | Licence carried | Notice needed | Action at 0.4 |
| --- | --- | --- | --- | --- |
| `acp_adapter` | derived MIT | MIT | yes | Keep, port behind the bridge |
| `acp_registry` | derived MIT | MIT | yes | Keep |
| `agent` | derived MIT | MIT | yes | Port the hot path, keep the rest behind the bridge |
| `assets` | owned | Xavani | no | Keep, add logo files to the brand review |
| `bench` | owned | Xavani | no | Keep |
| `cron` | derived MIT | MIT | yes | Keep |
| `data` | derived MIT | MIT | yes | Keep, local only |
| `datagen-config-examples` | derived MIT | MIT | yes | Keep |
| `deploy` | derived MIT | MIT | yes | Rewrite for the private line |
| `docker` | derived MIT | MIT | yes | Keep |
| `docs` | mixed | MIT plus owned pages | yes | Rewrite the pages that name a legacy product |
| `gateway` | derived MIT | MIT | yes | Keep |
| `locales` | derived MIT | MIT | yes | Keep |
| `nix` | derived MIT | MIT | yes | Keep |
| `oag_skills` | derived MIT | MIT | yes | Audit, then keep or archive |
| `optional-skills` | mixed | MIT plus Apache-2.0 | yes, two notices | **Decision needed, see below** |
| `packaging` | derived MIT | MIT | yes | Rewrite for the private line |
| `planning` | owned | Xavani | no | Keep |
| `plugins` | derived MIT | MIT | yes | Keep, remove dead adapters |
| `providers` | derived MIT | MIT | yes | Keep |
| `research` | owned | Xavani | no | Keep |
| `scripts` | mixed | MIT plus owned | yes | Keep |
| `skills` | mixed | MIT plus owned | yes | Author the core pack, audit the rest |
| `tests` | mixed | MIT plus owned | yes | Keep |
| `tools` | derived MIT | MIT | yes | Audit 131 modules down to a designed surface |
| `tui_gateway` | derived MIT | MIT | yes | Keep |
| `ui-tui` | derived MIT | MIT | yes | Replace with the Rust desktop, keep the pane model |
| `web` | derived MIT | MIT | yes | Keep |
| `website` | mixed | MIT plus owned pages | yes | Rewrite the pages that name a legacy product |
| `xavani_cli` | derived MIT | MIT | yes | Port the verbs to `xv`, keep `xavani-legacy` one release |
| `xavani_learner` | derived MIT | MIT | yes | Keep |
| `xavani_memory` | derived MIT | MIT | yes | Keep |
| `xavani_observability` | derived MIT | MIT | yes | Keep |
| `xavani_omera` | derived MIT | MIT | yes | Keep |
| `xavani_operator` | derived MIT | MIT | yes | Keep |
| `xavani_registry` | derived MIT | MIT | yes | Keep |
| `xavani_runtime` | derived MIT | MIT | yes | Keep |
| `xavani_wisdom` | derived MIT | MIT | yes | Keep |

## Generated directories

Three top-level directories carry no source and no licence. They come from a
build step and they leave the tree at clean checkout:

- `__pycache__` from the interpreter
- `node_modules` from the package install
- `xavani_agent.egg-info` from the local install

Task B5 deletes the first two. Task B5 is an owner action because the agent
delete guard blocks recursive deletes in this tree.

## Third-party code that carries its own notice

| Path | Origin | Licence | Notice file | Action at 0.4 |
| --- | --- | --- | --- | --- |
| `optional-skills/cybersecurity/` | imported pack | Apache-2.0 | `optional-skills/cybersecurity/NOTICE` | Remove or rewrite. See decision below. |
| `plugins/xavani-achievements/` | owned plugin | Xavani | `plugins/xavani-achievements/LICENSE` | Keep |

## The decision this forces

The owner asked for a tree with no outside product names. One directory carries
an Apache-2.0 NOTICE that names its source. Apache-2.0 requires that notice while
the code stays. So the tree cannot be both clean and contain that pack.

Three routes:

1. Remove `optional-skills/cybersecurity/`. That resolves the notice and drops the
   skills, which no shipped path needs.
2. Rewrite the pack from scratch. Same result, much more work.
3. Keep the pack and accept one outside name in a NOTICE file.

The register recommends route 1 and records it for the owner in A6.

## Header hygiene

102 of the 110 files in `agent/` carry the MIT header. These 8 do not:

- `agent/api_call_watchdog.py`
- `agent/bounded_response.py`
- `agent/kanban_stop.py`
- `agent/learning_graph.py`
- `agent/learning_mutations.py`
- `agent/message_metadata.py`
- `agent/stream_single_writer.py`
- `agent/turn_context.py`

Task CMP4 adds the header to each one and fails the build on a missing header.

## What this register does not cover

The brand denylist covers the program corpus. It does not cover every dependency.
A third-party package with a name in its own metadata is a dependency fact and not
a branding claim. `research/dependency-licences.md` owns that surface.
