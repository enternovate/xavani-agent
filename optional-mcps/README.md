# Optional MCP servers

Every entry in this directory is our own MCP server. We ship no third-party
MCP server in this catalog.

The loader reads `optional-mcps/<name>/manifest.yaml`. Each manifest has
exactly these keys: `name`, `description`, `transport`, `command`, `args`,
and `pinned`.

## Entries

| Name | Command | What it exposes |
| --- | --- | --- |
| `xv-plan` | `xv plan mcp` | Plan graph queries and evidence capture for the planning loop. |
| `xv-repo` | `xv repo mcp` | The bounded repository map and the content search. |
| `xv-audit` | `xv audit mcp` | Read-only audit queries for the repository. |

All three entries use the `stdio` transport, the `xv` command, and
`pinned: true`.

## Rules

- An entry with `pinned: false` is not allowed. Pin the entry or remove it.
- A manifest that is missing a required key makes the loader raise
  `ValueError`. The message names the file and the key.
- Add a server only when we own it. A third-party server does not belong
  in this catalog.
- The loader reads this directory from the repository root. It does not
  depend on the current working directory.
