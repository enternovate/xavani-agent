# History secret audit

Measured 2026-10-24 with `gitleaks detect --source . --log-opts=--all`.

## Scan result

| Fact | Value |
| --- | --- |
| Commits scanned | 1318 |
| Bytes scanned | 348.42 MB |
| Raw findings | 5697 |
| Live secrets after review | **0** |

## Findings by rule

| Rule | Count | What it is |
| --- | --- | --- |
| `generic-api-key` | 5462 | Reference documentation dumps and test fixtures |
| `curl-auth-header` | 139 | Documentation examples |
| `curl-auth-user` | 35 | Documentation examples |
| `discord-client-id` | 24 | Test fixtures |
| `jwt` | 18 | Test fixtures |
| `mattermost-access-token` | 12 | Documentation examples |
| `private-key` | 4 | The redaction module's own detection regex |
| `slack-webhook-url` | 3 | Documentation examples |

## The four private key hits

All four sit in `agent/redact.py`, across four commits from 2026-05-19 to
2026-05-30. The match is the literal pattern the redactor uses to find a key:

```text
-----BEGIN RSA PRIVATE KEY----- ... -----END RSA PRIVATE KEY-----
```

That is a detector and not a key. No private key material is in the history.

## The code path findings

36 findings sit in code and not in documentation or tests. Every one is a public
identifier by design:

- `agent/anthropic_adapter.py`: an OAuth client id. A client id is public.
- `agent/google_oauth.py`: a public client secret suffix for an installed app.
  RFC 8252 states an installed app cannot keep a secret.
- `xavani_cli/auth.py`: three OAuth client ids.
- `xavani_cli/copilot_auth.py`: one OAuth client id.
- `optional-skills/productivity/telephony/scripts/telephony.py`: a default voice id.

A client id names the app. It does not grant access. A default voice id names a
voice.

## The documentation volume

5237 of the raw findings sit in two reference dumps under an optional skill:
`references/llms-full.md` and `references/llms-txt.md`, each present twice. These
are upstream documentation pasted into a skill reference. They carry example keys
from the documentation and no live credential.

## Action

1. Add `.gitleaks.toml` with a path allowlist for the four classes above.
2. Keep the scan in CI with `--redact`. A green run is the proof.
3. Rotate nothing. No live secret was found.
4. A planted fake key in `tests/security/fixtures/leak.txt` must still trip the
   scan when it runs without the allowlist. Task SEC3 owns that test.

## Why this audit exists

The repository has been public since 2026-05-19. A secret in the history is the
one exposure that a later wipe cannot fix, because a clone already holds it. This
audit is the evidence that there is none.
