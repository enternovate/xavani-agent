---
sidebar_position: 12
title: Privacy
description: What Xavani stores, where it goes and how to delete it.
---

# Privacy

Xavani runs on your machine and keeps your data on your machine. This page states
the defaults in plain words and lists every host the product can contact.

## The defaults

| Rule | Value |
| --- | --- |
| Telemetry | None. No analytics, no crash upload, no usage ping. |
| Outbound network | The provider host you configured, the MCP hosts you installed, and nothing else. |
| Transcript retention | 30 days. |
| Log retention | 7 days. |
| Memory | Kept until you delete it. |
| State at rest | Encrypted, with a key held in your operating system keychain. |
| Local mode | `xv --local` refuses every remote provider. |
| Deleting your data | One command, `xv privacy delete --yes`. |

## Every host the product can contact

| Host | Why |
| --- | --- |
| Your configured model provider | Every model call |
| A provider you configured for a second model | Only when routing sends a call there |
| `localhost` | A local model server or a local MCP server |
| Your package host | Only when you run an update, and only after you ask |

There is no other host. An egress allowlist enforces this before a socket opens,
and a refused host is logged with its name.

## What is stored

The full list is in the repository, in `research/privacy/data-map.md`. In short:
sessions and messages, a memory file, logs, job definitions, and the credentials
you gave the product.

Credentials live in files only you can read. The state encryption key lives in the
keychain and never in your home directory.

## Local mode

```bash
xv --local run
```

Local mode refuses a remote provider, disables every web tool and refuses any MCP
server that is not on localhost. The session record states `mode: local`, so a
later reader can prove which rules applied to that session.

If you ask for a remote model in local mode, the command stops with a message that
names the provider it refused. It does not fall back silently.

## Deleting your data

```bash
xv privacy purge --dry-run     # list what would go
xv privacy purge               # delete expired data
xv privacy export --out FILE   # write one archive first
xv privacy delete --yes        # remove everything
```

`delete` refuses to run without `--yes`. It validates every path before it removes
anything, so one bad path means zero deletions.

## Your rights

Xavani is built for South Africa and follows POPIA. You can ask what is held, ask
for a copy, ask for correction and ask for deletion. The export and delete commands
above are the first two. For the rest, write to `enquiries@enternovate.com`.

If you believe your data was handled badly, you may complain to the Information
Regulator of South Africa.

## What this page does not claim

It does not claim that a copy already taken cannot be recalled. It does not claim
that a model provider forgets what you sent it. What leaves your machine is the
provider's to hold under that provider's terms.
