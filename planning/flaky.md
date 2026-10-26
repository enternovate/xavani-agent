# Flaky tests

Rule: a test that fails twice without a code change moves to quarantine, gets an
owner and a 14 day fix date, and does not block the gate.

## Observed

Run 2026-10-26, full suite with parallel workers: 19,684 passed, 4 failed.

| Test | First failure | In isolation | Class |
| --- | --- | --- | --- |
| `tests/agent/test_auxiliary_client.py::TestCodexAuxiliaryAdapterTimeout::test_enforces_total_timeout_while_stream_keeps_emitting_events` | failed | passes in 3.0 s | suspect flaky, timing under load |
| `tests/gateway/test_memory_monitor.py::test_periodic_timer_fires` | failed | passes | suspect flaky, timer under load |
| `tests/tools/test_delegate.py::TestDelegateHeartbeat::test_heartbeat_does_not_trip_idle_stale_while_inside_tool` | failed | passes | suspect flaky, heartbeat under load |
| `tests/xavani_cli/test_opencode_go_flat_namespace.py::test_deepseek_v4_flash_stays_on_opencode_go` | failed | fails | **broken, not flaky** |

## The one real failure

`test_deepseek_v4_flash_stays_on_opencode_go` expects `deepseek-v4-flash` and the
router returns `deepseek-v4.1-flash`. It fails with every change for 0.4 stashed,
so it predates this work.

It is a real defect: two model names differ by a version and the router rewrites
one into the other. Task P4.T1 owns the model profile table and closes it.

## The three timing suspects

Each is a timer or a heartbeat test that reads a wall clock. Under 8 parallel
workers the margin closes. None has failed twice, so none is quarantined yet.

Rule for the next run: a second failure with no code change moves the test to
`tests/flaky/` with an owner and a fix date, and it stops blocking the gate.

## Why this record exists

A green suite that hides a timing race teaches the team to ignore red. The gate
must stay honest, so a flaky test is named, counted and time-boxed rather than
re-run until it passes.
