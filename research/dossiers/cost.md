# Telemetry and cost today

This study follows one dollar through our tree. Each claim points at code that runs today.

## 1. Loop

One turn is a bounded tool loop. The loop stops at 300 API calls (`agent/agent_init.py:95`). The condition sits in one line (`agent/conversation_loop.py:765`). Cost attaches to a single event inside that loop. A successful provider response triggers the accounting block. The loop enters it only when the response carries a usage object (`agent/conversation_loop.py:1745`). One helper owns the totals. `accumulate_session_usage` adds each response into the session counters (`run_agent.py:4271`). The same call appends a per-turn row (`run_agent.py:4309`). That row holds six token fields. It holds no cost and no tool name.

## 2. Context management

Input tokens carry most of the bill. Context work is therefore cost work. The compressor fires at half the window (`agent/context_compressor.py:531`). It protects the last 20 messages (`agent/context_compressor.py:533`). An old tool result above 200 characters becomes a short stub (`agent/context_compressor.py:788`). The summary keeps a floor of 2000 tokens (`agent/context_compressor.py:71`). Each choice trims the next prompt. A trim lowers the next input charge.

## 3. Prompt and caching

Cache markers sit on message content (`agent/prompt_caching.py:40`). The default layout spends three markers on history (`agent/prompt_caching.py:67`). A cache hit costs far less than a fresh token. The local store shows the scale. Cached reads total 1,215,429,170 tokens across 475 measured sessions. Fresh input totals 112,502,907 tokens. Cache reads beat fresh input by ten to one. That ratio decides the bill. A cost model without a cache rate is a broken model.

Prompt tokens are a sum of three buckets. The canonical usage type adds input, cache read and cache write (`agent/usage_pricing.py:45`). The output bucket stays separate.

## 4. Tool surface

Tool telemetry exists. It records the wrong thing for cost. The executor writes one row per call (`agent/tool_executor.py:145`). The row carries name, start time, latency, success, retries, error class and session id (`agent/tool_metrics.py:27-33`). It carries no token count. It carries no cost. The aggregate helper groups those rows by tool (`agent/tool_metrics.py:96`). Its display block reports calls, success rate, latency and retries (`agent/tool_metrics.py:121-122`). It reports no money. A search finds no caller outside its module. So the per-tool view has no reader and no cost.

Tool schemas do cost money. They enter the prompt on every call. The estimator counts them as input (`agent/model_metadata.py:1837`).

## 5. Planning and subagents

Delegation splits the bill. A child agent runs under its own session row. The parent id points back at the caller (`tools/delegate_tool.py:1178`). The child stops at 50 steps (`tools/delegate_tool.py:522`). Child usage lands in the child row. The parent usage pane reads parent counters only (`cli.py:10105`). A parent total therefore excludes every child. A store wide report sums every row instead (`xavani_cli/web_server.py:3307`). Child cost arrives there with no parent label.

## 6. State and sessions

The session row is the ledger. The schema opens a sessions table (`xavani_state.py:206`). A cost estimate is one column of that table (`xavani_state.py:227`). The writer takes token counts and five money fields (`xavani_state.py:805`). Its default path adds to each total (`xavani_state.py:867`). Its absolute path sets them (`xavani_state.py:839`).

A read of the local store tests the ledger. The store holds 11,259 session rows. Only 475 carry a token count. The status spread is thin. 224 rows read unknown, 243 read included and 8 read estimated. The summed estimate is 0.0027 USD. The ledger exists. The data does not.

## 7. Telemetry and cost

Seven answers, each with code.

1. **Egress.** The provider request leaves first. Five smaller paths follow. Account usage reads a billing endpoint (`agent/account_usage.py:146`). The price catalog fetches a model list (`agent/model_metadata.py:630`). The update check compares against a remote (`xavani_cli/banner.py:167`). The tracer can forward spans to a collector (`xavani_observability/tracer.py:197`). A third billing read covers credit balance (`agent/account_usage.py:259`). A search for the common analytics packages returns no client. The transport gate can block every host outside an allowlist (`tools/egress_enforcement.py:50`).
2. **Cost site.** `estimate_usage_cost` is the one pricing function (`agent/usage_pricing.py:749`). It reads a table. `_OFFICIAL_DOCS_PRICING` holds 37 entries across 7 provider keys (`agent/usage_pricing.py:89`). Each entry stores a per-million rate (`agent/usage_pricing.py:100`). The arithmetic uses `Decimal` (`agent/usage_pricing.py:798`).
3. **Cache price.** Each table entry carries its own cache-read rate (`agent/usage_pricing.py:100`). One cheap route lists no cache rate (`agent/usage_pricing.py:357-366`). A cached call on that route returns unknown (`agent/usage_pricing.py:778`). A missing rate is not treated as zero. Zero applies to an included subscription route (`agent/usage_pricing.py:655`). A fallback table is zero too (`agent/usage_pricing.py:16`).
4. **Thresholds.** The governor warns at 0.8 of a budget (`agent/budget_governor.py:56`). It reports over budget at 1.0 (`agent/budget_governor.py:74`). The warning latches after one fire (`agent/budget_governor.py:84`). Over budget writes a log line and nothing else (`agent/conversation_loop.py:1813`). No stop exists.
5. **Token source.** Counts come from the provider usage object. `normalize_usage` maps three API shapes into four buckets (`agent/usage_pricing.py:676`). A missing object yields zeros (`agent/usage_pricing.py:693`). The loop skips the block when a response has no usage (`agent/conversation_loop.py:1745`). No row is written. That call vanishes from the ledger.
6. **Files.** Spans land in a JSONL file under the home logs (`xavani_observability/tracer.py:43`). Approval decisions land in a second JSONL file (`xavani_cli/command_telemetry.py:38`). Tool calls land per session (`agent/tool_metrics.py:48`). The ledger is the session table (`xavani_state.py:206`). A web route aggregates the ledger by day and model (`xavani_cli/web_server.py:3297`).
7. **Breakdown.** Per-tool cost: no. Per-phase cost: no. Section 4 proves the first. The ledger holds session rows only. That makes the second answer no.

## 8. Failure handling

Retries burn money. The call loop retries up to a configured cap (`agent/conversation_loop.py:1109`). The cap is read once per call (`agent/conversation_loop.py:1090`). Usage is captured after success only (`agent/conversation_loop.py:1745`). A failed attempt that produced tokens is never billed to the session. A rate limited attempt is likewise free in our books. The provider still charges for it. A watchdog warns at 120 seconds of silence (`agent/api_call_watchdog.py:12`). That guard protects the user. It does not protect the wallet.

## 9. Desktop or CLI surface

The usage pane is the cost view. It recomputes the estimate from live counters (`cli.py:10121`). It prints a status, a source and a total (`cli.py:10148-10152`). Unknown prints as n/a. Included prints as included. The session store stats command reports counts and file size (`xavani_cli/main.py:12603`). It reports no money. A search of the docs finds no cold start figure. The cold start cost is unknown today.

## 10. Licence and transplant decisions

Our agent modules carry an MIT header (`agent/usage_pricing.py:2`). The repository licence is MIT (`LICENSE:1`). Third party notices sit in one file (`THIRD_PARTY_NOTICES.md:1`). We keep the price table as our own data. Most entries name a public price page. We keep the `Decimal` arithmetic and the status vocabulary. We rewrite the governor. It logs an overrun and never trims (`agent/conversation_loop.py:1813`). We keep the transport gate. It bounds egress by host.

## 11. Five things worth taking

1. Money uses `Decimal`, never float (`agent/usage_pricing.py:798`).
2. Cost carries a four word status, not a bare number (`agent/usage_pricing.py:21`).
3. Cache tokens are split out of the prompt total (`agent/usage_pricing.py:733`).
4. The egress gate checks the host before a socket opens (`tools/egress_enforcement.py:50`).
5. Approval telemetry reads an append only log with no new recorder (`xavani_cli/command_telemetry.py:38`).

## 12. Five things we refuse

1. A budget that only logs a warning (`agent/conversation_loop.py:1813`). Risk of cutting: a hard stop can kill a long task mid tool call.
2. A zero price default (`agent/usage_pricing.py:16`). Its only reference is an unused alias (`agent/insights.py:37`). Risk of cutting: a test imports the alias and needs a new target (`tests/agent/test_insights.py:18`).
3. A missing cache rate that voids the whole call (`agent/usage_pricing.py:778`). Risk of cutting: a partly priced call needs a new partial status and new tests.
4. Unknown cost coerced to zero in a report (`agent/insights.py:81`). Risk of cutting: the report must show a gap where it now shows a number.
5. Tool metrics with no token field (`agent/tool_metrics.py:27-33`). Risk of cutting: attribution needs a token delta per call and a store that holds it.
