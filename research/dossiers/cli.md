# Command line surface

The command line is our oldest public surface. Three layers of history sit in one tree. This study counts what each layer registers. It also measures what a user waits for.

## 1. Loop

One invocation starts at the console script. The script maps to `xavani.py`. That module runs a fast entry check before any heavy import (`xavani.py:45`). A bare `--version` or `--help` prints and exits at line 87. Every other invocation falls through to the argument parser.

The parser lives in `xavani_cli/_parser.py`. `build_top_level_parser` returns three objects (`xavani_cli/_parser.py:86`). The caller then attaches every other subcommand by hand. `xavani_cli/main.py:10361` is the first of 57 such registrations. Dispatch is a `func` default on each parser. The chat parser gets its handler at `xavani_cli/main.py:10356`.

The step limit disagrees across two files. The chat help text names 90 iterations (`xavani_cli/_parser.py:329`). The configuration default is 300 (`xavani_cli/config.py:616`). A reader of help gets the wrong number.

## 2. Context management

The legacy module carries the whole import wall. `python3 -X importtime -c "import cli"` prints 1,616 import records. The `cli` line alone shows 781 ms of cumulative import time. Peak memory for that path is 197.5 MiB. The newer parser module is far lighter. `python3 -X importtime -c "import xavani_cli.main"` prints 336 records.

Every start pays three fixed costs. The fast entry check runs first (`xavani.py:87`). The home tree is created next (`xavani.py:126`). The import wall comes third. Two gates then keep more work off the start path. Plugin discovery is skipped when the first positional token is a known name (`xavani_cli/main.py:10315`). That known set holds 59 entries (`xavani_cli/main.py:10234`). The set covers every live subcommand. A parity test proves it (`tests/xavani_cli/test_startup_plugin_gating.py:153`). The second gate is the fast entry set of four flags (`xavani.py:45`).

## 3. Prompt and caching

The text the tool shows is the product of two sources. No single list drives help and completion. Help descriptions come from the command record (`xavani_cli/commands.py:317`). The epilogue is a literal block in the parser file. It holds 35 example lines (`xavani_cli/_parser.py:44`). Those lines mention 19 distinct verbs. The parser registers 58 commands. So help covers about a third of the surface.

Two caches sit near the start path. The name lookup is built once at import (`xavani_cli/commands.py:296`). A rebuild function exists for later mutation. The update check keeps its own timestamped cache. The version printer calls it directly (`xavani_cli/_startup_fast.py:238`).

## 4. Tool surface

The top level declares 17 flags. The chat subparser declares 22. Ten flags carry a relaunch tag. `_inherited_flag` sets that tag on the action object (`xavani_cli/_parser.py:30`). A relaunch can then rebuild the same command line.

The guard rules are visible in the flag set. `--toolsets` narrows the tool list for one run (`xavani_cli/_parser.py:141`). `--accept-hooks` auto-approves unseen shell hooks (`xavani_cli/_parser.py:171`). `--yolo` bypasses every approval prompt (`xavani_cli/_parser.py:191`). The last two are the dangerous pair. Both are opt-in and both are documented in the help text.

## 5. Planning and subagents

The command line does no planning of its own. It hands the request to a handler and waits. The one structural decision is which layer owns the call. `_maybe_delegate_to_full_cli` makes that choice (`xavani.py:600`). A bare invocation reaches it twice. The first call sits in the main routine (`xavani.py:486`). The second sits in the console wrapper (`xavani.py:643`). The delegate skips when no subcommand is present. So the double call is cheap but redundant.

Subcommand handlers live as module functions. `_cmd_journey_dispatch` is a plain example (`xavani_cli/main.py:10174`). Each one takes the parsed namespace and returns. No handler spawns a nested parser.

## 6. State and sessions

The home tree is created at import time. Six directories are made with owner-only permissions (`xavani.py:113`). The loop applies mode 0700 to each one (`xavani.py:126`). That happens before any credential file can be read. A failed chmod is ignored on filesystems that refuse it.

Session resume has two flags at the top level. `--resume` takes a session id (`xavani_cli/_parser.py:146`). `--continue` takes an optional name. Both are re-declared on the chat parser. Doctor reports the same tree under a named group (`xavani_cli/doctor.py:913`).

## 7. Telemetry and cost

Telemetry is forced off at import. `xavani.py` sets the disable variable to 1 (`xavani.py:107`). It also sets the do-not-track variable. Both assignments overwrite any inherited value. The comment above them states the policy. No cost meter lives in this layer. Cost is counted further down the stack.

The version command can reach the network. The canonical printer asks for update status (`xavani_cli/_startup_fast.py:238`). That call is bounded by its own timeouts and cache. A failure prints nothing. The fast entry itself makes no network call.

## 8. Failure handling

Exit codes tell the story of the bugs. `python3 cli.py --version` exits with code 2. It does not honour the flag. It boots the full interactive banner first. The benchmark tool refuses the run until told to ignore the failure. Argument errors are equally blunt. `python3 xavani.py policies` exits 2 with an invalid-choice message. The wrapper routes that name and the parser does not know it (`xavani.py:592`).

Two health checks guard the state. The first runs before heavy work (`xavani.py:629`). `check_xavani_home` returns a list of problems (`xavani_home_check.py:180`). It tests writability, free space above 50 MB (`xavani_home_check.py:216`) and the filesystem type (`xavani_home_check.py:225`). File locking is the last probe. The function never raises.

Doctor is the second and larger check (`xavani_cli/doctor.py:376`). It runs 163 individual checks. It groups them under 19 named sections. They are Gateway Service, Version, Token Vault, Security Advisories, Python Environment, Required Packages and Configuration Files. The next block adds Config Structure, Auth Providers, Operator, Directory Structure, Command Installation and External Tools. The last group covers Credential Rotation, API Connectivity, Tool Availability, Skills Hub, Memory Provider and Profiles.

## 9. Desktop or CLI surface

Five measurements set the scale of this surface. Each comes from a command that ran in the repo root.

```
$ python3 -c "from xavani_cli.commands import COMMAND_REGISTRY as R; print(len(R))"
91
$ ls xavani_cli/subcommands/*.py | grep -v __init__ | grep -v _shared | wc -l
44
$ python3 xavani.py policies 2>&1 | grep -o '{chat,[^}]*}' | tr ',' '\n' | wc -l
58
$ hyperfine --warmup 2 --runs 5 -i 'python3 cli.py --version'
mean 6.304 s, sigma 0.570 s, min 5.663 s
$ hyperfine --warmup 2 --runs 5 'python3 xavani.py --version'
mean 52.2 ms, sigma 6.8 ms, min 41.9 ms
```

The slash registry holds 91 entries (`xavani_cli/commands.py:74`). The argument parser registers 58 subcommands. The known-name gate lists 59. The console wrapper hard-codes 26. The last two are internal routing lists.

Cold start measures 6.304 s for the legacy entry. The `-i` flag is needed because that command exits 2. The fast entry measures 52.2 ms on the same machine. That run prints a version and exits 0. The ratio is roughly 120 to 1.

Shell completion reads the live parser. `_walk` descends the real subparser tree (`xavani_cli/completion.py:19`). It collects canonical names from the parser action (`xavani_cli/completion.py:33`). So shell completion cannot drift from the parser. Slash completion reads the registry instead (`xavani_cli/commands.py:1219`). The two completions cover different command sets.

## 10. Licence and transplant decisions

Every file carries the same header. The licence is MIT (`xavani_cli/_parser.py:2`). The copyright line names the holder. We keep the fast entry and the home check as they are. Both are small and both are proven. We rewrite the parser assembly. A generated tree is cheaper to keep honest than 57 inline calls.

We keep the shell completion walker. It derives from the parser and needs no list. We drop the parallel subcommand package. Its modules build parsers that nothing calls (`xavani_cli/subcommands/acp.py:14`). Moving that code is a licence-safe operation because the header is uniform.

## 11. Five things worth taking

1. **The pre-import version path.** It answers in 52.2 ms and avoids the 1,616-record import wall (`xavani.py:87`). Keep the ordering rule that puts it above every heavy import.
2. **The registry as one lookup table.** Names, aliases and shortcut names resolve through one map (`xavani_cli/commands.py:296`). Keep the single build point.
3. **The parser-derived completion.** It walks the real tree and never stores a second list (`xavani_cli/completion.py:33`). Keep the walk and delete every hand-written name list.
4. **The home check before state.** It tests writability, space and locking before a database opens (`xavani_home_check.py:180`). Keep it and keep the never-raise contract.
5. **Doctor's named groups.** Nineteen named sections make a failure readable (`xavani_cli/doctor.py:376`). Keep the section labels as stable output.

## 12. Five things we refuse

1. **The unused second version printer.** `try_fast_version` has no caller (`xavani_cli/_startup_fast.py:253`). The live path holds its own copy and reports 0.3.0 against a package version of 0.3.1 (`xavani_cli/__init__.py:21`). Cutting it removes a second source of truth. The risk is losing update-status output if the live path is also trimmed.
2. **The hand-kept wrapper list.** `_CLI_SUBCOMMANDS` holds 26 names (`xavani.py:592`). Thirty-eight live subcommands are absent and six entries have no parser. Cutting it forces one routing rule. The risk is a short delay while the wrapper learns the parser names.
3. **The parallel subcommand package.** Forty-four modules and 4,658 lines build parsers that nobody calls (`xavani_cli/subcommands/acp.py:14`). Cutting it removes a second definition of every command. The risk is losing the extraction work already done.
4. **The stale step-limit help.** The text says 90 while the default is 300 (`xavani_cli/_parser.py:329`). Cutting the sentence is better than editing it. The risk is that users lose any hint about the limit.
5. **The size-only registry test.** `assert len(COMMAND_REGISTRY) > 30` passes even if 61 of 91 entries vanish (`tests/xavani_cli/test_commands.py:52`). Cutting it forces a real count and a description check. The risk is a brittle test that fails on every legitimate addition.
