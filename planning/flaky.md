# Flaky tests

Rule: a test that fails twice without a code change moves to quarantine, gets an
owner and a 14 day fix date, and does not block the gate.

## Two full runs, compared

| Run | Passed | Failed | Skipped |
| --- | --- | --- | --- |
| 1 | 19,684 | 4 | 196 |
| 2 | 19,683 | 5 | 196 |

## What each failure did

| Test | Run 1 | Run 2 | In isolation | Verdict |
| --- | --- | --- | --- | --- |
| `tests/gateway/test_memory_monitor.py::test_periodic_timer_fires` | failed | failed | passes | quarantined, failed twice |
| `tests/tools/test_delegate.py::TestDelegateHeartbeat::test_heartbeat_does_not_trip_idle_stale_while_inside_tool` | failed | failed | passes | quarantined, failed twice |
| `tests/xavani_cli/test_opencode_go_flat_namespace.py::test_deepseek_v4_flash_stays_on_opencode_go` | failed | failed | fails | not flaky, a real defect |
| `tests/agent/test_auxiliary_client.py::TestCodexAuxiliaryAdapterTimeout::test_enforces_total_timeout_while_stream_keeps_emitting_events` | failed | passed | passes | flaky, one failure only |
| `tests/plugins/test_achievements_plugin.py::test_evaluate_all_stale_cache_serves_stale_and_refreshes_in_background` | passed | failed | untested | flaky candidate, one failure only |
| `tests/gateway/test_tool_event_identity.py::TestEnvelopeOnLiveRunStream::test_every_streamed_event_carries_the_run_envelope` | passed | failed | untested | flaky candidate, one failure only |

## Quarantine

Both entries failed twice with no code change, so both are quarantined. The list
lives in `tests/flaky/quarantine.txt`, one row each.

| Test | Owner | Fix by | Why it is flaky |
| --- | --- | --- | --- |
| `test_periodic_timer_fires` | QA3 | 2026-11-09 | A timer assertion reads a wall clock. Under 8 workers the margin closes. |
| `test_heartbeat_does_not_trip_idle_stale_while_inside_tool` | QA3 | 2026-11-09 | It expects a touch count inside a fixed window that shrinks under load. |

A quarantined test does not block a gate. It stays in the tree and it must be
fixed or deleted by its fix date. A quarantine that never expires is a delete
with extra steps.

## The one real failure

`test_deepseek_v4_flash_stays_on_opencode_go` expects `deepseek-v4-flash` and the
router returns `deepseek-v4.1-flash`. It fails with every change for 0.4 stashed,
and the previous session handoff already recorded it on 2026-10-24. It is old, it
is real, and task P4.T1 owns the model profile table that closes it.

## Why this record exists

A green suite that hides a timing race teaches the team to ignore red. Two runs
and an isolation run is the cheapest honest way to separate a race from a defect.
