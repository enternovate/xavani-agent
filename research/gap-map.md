# Gap map, 60 rules with one row each
rule	what Xavani has today	closes in
1	the loop tests call count and budget at agent/conversation_loop.py:765	holds, tests/agent/ loop tests
2	the step cap is declared twice and two docstrings lie about it	P7.T1
3	a grace call runs once past the cap at agent/conversation_loop.py:787	holds, conversation_loop.py:787
4	every exit sets one reason from a closed set in turn_completion_explainer.py	holds, turn_completion_explainer.py keys
5	a text answer sets text_response at agent/conversation_loop.py:4065	holds, tests/run_agent/ exit tests
6	a user cancel keeps the partial turn at agent/conversation_loop.py:772	holds, tests/run_agent/ cancel tests
7	a spent budget reports the cap it hit at agent/conversation_loop.py:787	holds, tests/agent/test_budget_governor.py
8	a stuck turn stops at 8 identical failing calls	holds, conversation_loop.py:3355
9	a soft stuck reminder at 5 calls with a reset does not exist	P2.T6
10	every turn writes a cost record at agent/usage_pricing.py:749	holds, usage_pricing.py and cost tests
11	a tool call resolves through one registry entry at tools/registry.py:706	holds, tests/tools/test_registry.py
12	a post-turn hook runs after the answer at conversation_loop.py:10	holds, conversation_loop.py:10 hook list
13	context is measured in tokens at agent/context_engine.py:50	holds, tests/agent/ context tests
14	the exact count comes from the provider usage block at context_compressor.py:626	holds, context_compressor.py:626
15	the estimate divides by four and rounds up at model_metadata.py:1738	holds, model_metadata.py:1738
16	two image token figures exist, 1600 and 1500	P3.T1
17	elision starts at 0.60 of the window	P3.T2
18	summarization starts at 0.85 of the window	P3.T4
19	the recent window is 0.30 floored at 2 turns	P3.T2
20	a 24,000 character tool cap with a recall id is absent	P3.T2
21	the preamble and the recent window are never elided	holds, context_compressor.py:532
22	pruning runs before summarization at context_compressor.py:1563	holds, context_compressor.py:1563
23	assembly determinism is unproven	P3.T5
24	a summary failure drops the middle in silence	P3.T4
25	the prefix is system prompt plus sorted schemas plus map	holds, tests/agent/test_system_prompt.py
26	the prefix carries volatile data at context_prefetch.py:118	P3.T6
27	tool schemas sort by name at tools/registry.py:670	holds, tests/tools/test_registry.py schema order
28	volatile data enters the first user message at conversation_loop.py:918	holds, conversation_loop.py:918
29	a breakpoint sits at the end of the system block at prompt_caching.py:96	holds, tests/agent/test_prompt_caching.py
30	at most 4 breakpoints at agent/prompt_caching.py:99	holds, tests/agent/test_prompt_caching.py cap
31	no prompt token budget exists and the measuring tool is dead	P3.T6
32	no prompt snapshot test and no ADR rule	QA6
33	tools declare a partial schema, not the five declared fields	P2.T3
34	131 tool modules resolve 44 tools, not a designed 30 to 35	P5.T6
35	a path guard exists at tools/path_security.py:46 with no test	P2.T1
36	no workspace root rejection test	P2.T1
37	no symlink escape test	P2.T1
38	no credential name class test	P2.T1
39	no read-before-write content hash	P2.T2
40	at most 8 read-only calls at a time at tool_executor.py:64	holds, tests/agent/test_tool_executor.py concurrency
41	a write is not serialized against a read on overlap	P2.T4
42	one result is capped at 100,000 characters	holds, budget_config.py:21
43	one turn is capped at 200,000 characters	holds, budget_config.py:22
44	a large result becomes a file plus a pointer	holds, budget_config.py:23
45	guard rules run before dispatch at tool_guardrails.py:245	holds, tests/agent/test_tool_guardrails.py
46	an error does not name the fix	SUP6
47	a provider is not routed from effort with a recorded fallback	P4.T6
48	every provider does not stream usage with cache fields	P7.T1
49	the voice stage does not run in the adapter	P5V.T5
50	keys do not come from the keychain first	P7.T2
51	a key never enters a log, proven by agent/redact.py	holds, tests/agent/test_redact.py
52	a hung call has no timeout it cannot outlive	P7.T2
53	effort levels carry no hard dollar caps	P4.T2
54	planning is not decided by a policy table	P4.T3
55	more than four subagent kinds can be created	P4.T5
56	a child cap is 50 steps, 600 seconds, 3 children and depth 1	holds, delegate_tool.py:522 and tests
57	a child that hit its cap still reads as completed	P4.T5
58	a skill loads only when named at skills/writing/voice	P5.T2
59	a task does not close on stored evidence	P4.T4
60	a benchmark does not report cost, wall time and a held-out split	SUP10
