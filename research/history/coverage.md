# Xavani removed-symbol coverage and decision record			
# Source: research/history/coverage.tsv (513 unique symbol+path rows).			
# Columns: symbol, state, subject, decision, reason (TAB separated).			
# The state column is copied from the mined table. That scan read only			
# agent/, tools/, gateway/ and xavani_cli/, so it called every test, doc and			
# root-level symbol absent. Each absent row was re-checked for a live			
# definition before the rules were applied; survivors carry kept with the			
# file:line that proves it. Symbol identifiers are verbatim source names.			
symbol	state	subject	decision	reason
Branch	present	chore(security): remove internal planning docs and scrub ref	kept	used today, defined at xavani_operator/quantum/state.py:28 (143 references in the tree)
ClaudeMarketplaceSource	present	feat: security hardening, global CLI, subagent personas, res	kept	used today, defined at tools/skills_hub.py:611 (4 references in the tree)
ClawHubSource	present	feat: security hardening, global CLI, subagent personas, res	kept	used today, defined at tools/skills_hub.py:552 (19 references in the tree)
ContextTokenStore	present	feat: security hardening, global CLI, subagent personas, res	kept	used today, defined at gateway/platforms/weixin.py:60 (4 references in the tree)
FakeAdapter	absent	feat: rebrand + institutional hardening + mandatory research	dropped on purpose	documentation or fixture for a removed line
GitHubAuth	present	feat: security hardening, global CLI, subagent personas, res	kept	used today, defined at tools/skills_hub.py:89 (48 references in the tree)
GitHubSource	present	feat: security hardening, global CLI, subagent personas, res	kept	used today, defined at tools/skills_hub.py:226 (65 references in the tree)
HermesACPAgent	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	legacy vendor identifier replaced at the de-brand sweep; renamed to XavaniACPAgent at acp_adapter/server.py:454
HermesAgent	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	legacy vendor identifier replaced at the de-brand sweep
HermesCLI	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	legacy vendor identifier replaced at the de-brand sweep; renamed to XavaniCLI at cli.py:2646
HermesIndexSource	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	legacy vendor identifier replaced at the de-brand sweep
HermesOverlay	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	legacy vendor identifier replaced at the de-brand sweep; renamed to XavaniOverlay at xavani_cli/providers.py:44
HermesTokenStorage	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	legacy vendor identifier replaced at the de-brand sweep; renamed to XavaniTokenStorage at tools/mcp_oauth.py:219
HubLockFile	present	feat: security hardening, global CLI, subagent personas, res	kept	used today, defined at tools/skills_hub.py:655 (28 references in the tree)
LobeHubSource	present	feat: security hardening, global CLI, subagent personas, res	kept	used today, defined at tools/skills_hub.py:615 (9 references in the tree)
MyCLI	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	documentation or fixture for a removed line
NousPortalAdapter	absent	feat: rebrand + institutional hardening + mandatory research	dropped on purpose	legacy vendor identifier replaced at the de-brand sweep
NousProfile	absent	feat: rebrand + institutional hardening + mandatory research	dropped on purpose	legacy vendor identifier replaced at the de-brand sweep
OAGCLI	absent	feat: rename upstream → xavani across entire codebase + fix	kept	verified present today at oag_cli.py:123
OptionalSkillSource	present	feat: security hardening, global CLI, subagent personas, res	kept	used today, defined at tools/skills_hub.py:399 (15 references in the tree)
SafeLogFilter	present	feat: rebrand + institutional hardening + mandatory research	kept	used today, defined at xavani_cli/safe_logging.py:208 (586 references in the tree)
SkillBundle	present	feat: security hardening, global CLI, subagent personas, res	kept	used today, defined at tools/skills_hub.py:624 (19 references in the tree)
SkillMeta	present	feat: security hardening, global CLI, subagent personas, res	kept	used today, defined at tools/skills_hub.py:71 (61 references in the tree)
SkillSource	absent	feat: security hardening, global CLI, subagent personas, res	must restore	the Skills Hub was cut to stubs: every source subclasses _StubSource and returns no results, so `xavani skills search` finds nothing; the source ABC has to come back with the hub
SkillsShSource	present	feat: security hardening, global CLI, subagent personas, res	kept	used today, defined at tools/skills_hub.py:324 (19 references in the tree)
Superposition	absent	chore(security): remove internal planning docs and scrub ref	kept	verified present today at xavani_operator/quantum/state.py:40; the module moved outside the four trees the sweep read
TapsManager	present	feat: security hardening, global CLI, subagent personas, res	kept	used today, defined at tools/skills_hub.py:674 (26 references in the tree)
TestApplyProfileOverrideHermesHomeGuard	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	its feature was removed and the test went with it
TestAuxiliaryClientIntegration	absent	feat: rebrand + institutional hardening + mandatory research	dropped on purpose	its feature was removed and the test went with it
TestClearNousRateLimit	absent	feat: rebrand + institutional hardening + mandatory research	dropped on purpose	its feature was removed and the test went with it
TestEnsureHermesHome	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	its feature was removed and the test went with it
TestFindHermesMd	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	its feature was removed and the test went with it
TestFormatRemaining	absent	feat: rebrand + institutional hardening + mandatory research	dropped on purpose	its feature was removed and the test went with it
TestGetDefaultHermesRoot	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	its feature was removed and the test went with it
TestGetHermesHome	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	its feature was removed and the test went with it
TestGetHermesHomeProfileWarning	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	its feature was removed and the test went with it
TestHermesApiServerToolset	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	its feature was removed and the test went with it
TestHermesConstantsFallback	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	its feature was removed and the test went with it
TestHermesHomeForTargetUser	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	its feature was removed and the test went with it
TestHermesHomeIsolation	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	its feature was removed and the test went with it
TestHermesHomeLeakGuard	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	its feature was removed and the test went with it
TestHermesTimeNow	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	its feature was removed and the test went with it
TestHermesTokenStorage	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	its feature was removed and the test went with it
TestHermesToolsGeneration	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	its feature was removed and the test went with it
TestIsGenuineNousRateLimit	absent	feat: rebrand + institutional hardening + mandatory research	dropped on purpose	its feature was removed and the test went with it
TestLegacyHermesUnitDetection	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	its feature was removed and the test went with it
TestLoginNousSkipKeepsCurrent	absent	feat: rebrand + institutional hardening + mandatory research	dropped on purpose	its feature was removed and the test went with it
TestNousRateLimitRemaining	absent	feat: rebrand + institutional hardening + mandatory research	dropped on purpose	its feature was removed and the test went with it
TestParseResetSeconds	absent	feat: rebrand + institutional hardening + mandatory research	dropped on purpose	its feature was removed and the test went with it
TestRecordNousRateLimit	absent	feat: rebrand + institutional hardening + mandatory research	dropped on purpose	its feature was removed and the test went with it
TestRemoveLegacyHermesUnits	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	its feature was removed and the test went with it
TestResolveHermesBin	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	its feature was removed and the test went with it
TestResolveHermesBinWindowsPyGuard	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	its feature was removed and the test went with it
TestResolveVerifyFallback	absent	feat: rebrand + institutional hardening + mandatory research	dropped on purpose	its feature was removed and the test went with it
TestSystemUnitHermesHome	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	its feature was removed and the test went with it
TypingTicketCache	absent	feat: security hardening, global CLI, subagent personas, res	must restore	the Weixin adapter is a stub, so the typing indicator never fires on a platform the gateway still lists as supported
UrlSource	present	feat: security hardening, global CLI, subagent personas, res	kept	used today, defined at tools/skills_hub.py:619 (12 references in the tree)
WeixinAdapter	present	feat: security hardening, global CLI, subagent personas, res	kept	used today, defined at gateway/platforms/weixin.py:91 (15 references in the tree)
WellKnownSkillSource	present	feat: security hardening, global CLI, subagent personas, res	kept	used today, defined at tools/skills_hub.py:470 (20 references in the tree)
Workstream	absent	chore(security): remove internal planning docs and scrub ref	kept	verified present today at xavani_operator/workstreams/base.py:24; the module moved outside the four trees the sweep read
XavaniCLI	present	feat: rebrand + institutional hardening + mandatory research	kept	used today, defined at xavani.py:286 (394 references in the tree)
XavaniIndexSource	absent	feat: security hardening, global CLI, subagent personas, res	must restore	the centralized skills index (search plus resolved install paths, zero GitHub calls) was removed with the hub; `xavani skills` still ships and always reports no entries
_absolute_hermes_path	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	legacy vendor identifier replaced at the de-brand sweep; renamed to _absolute_xavani_path at xavani_cli/kanban_db.py:5003
_account_dir	absent	feat: security hardening, global CLI, subagent personas, res	dropped on purpose	local helper replaced during a refactor; the Weixin adapter at gateway/platforms/weixin.py ships as stubs in this fork
_account_file	absent	feat: security hardening, global CLI, subagent personas, res	dropped on purpose	local helper replaced during a refactor; the Weixin adapter at gateway/platforms/weixin.py ships as stubs in this fork
_aes128_ecb_decrypt	absent	feat: security hardening, global CLI, subagent personas, res	dropped on purpose	local helper replaced during a refactor; the Weixin adapter at gateway/platforms/weixin.py ships as stubs in this fork
_aes128_ecb_encrypt	absent	feat: security hardening, global CLI, subagent personas, res	dropped on purpose	local helper replaced during a refactor; the Weixin adapter at gateway/platforms/weixin.py ships as stubs in this fork
_aes_padded_size	absent	feat: security hardening, global CLI, subagent personas, res	dropped on purpose	local helper replaced during a refactor; the Weixin adapter at gateway/platforms/weixin.py ships as stubs in this fork
_api_get	present	feat: security hardening, global CLI, subagent personas, res	kept	used today, defined at gateway/platforms/weixin.py:131 (19 references in the tree)
_api_post	present	feat: security hardening, global CLI, subagent personas, res	kept	used today, defined at gateway/platforms/weixin.py:135 (40 references in the tree)
_assert_weixin_cdn_url	absent	feat: security hardening, global CLI, subagent personas, res	dropped on purpose	local helper replaced during a refactor; the Weixin adapter at gateway/platforms/weixin.py ships as stubs in this fork
_base_info	present	feat: security hardening, global CLI, subagent personas, res	kept	present in the tree, referenced in 6 places starting at agent/auxiliary_client.py
_build_fake_upstream	absent	feat: rebrand + institutional hardening + mandatory research	dropped on purpose	documentation or fixture for a removed line
_build_hermes_tools_mcp_entry	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	legacy vendor identifier replaced at the de-brand sweep; renamed to _build_xavani_tools_mcp_entry at xavani_cli/codex_runtime_plugin_migration.py:566
_build_retrying_fake_upstream	absent	feat: rebrand + institutional hardening + mandatory research	dropped on purpose	documentation or fixture for a removed line
_bump_view_many	absent	feat: rename upstream → xavani across entire codebase + fix	kept	verified present today at tests/tools/test_skill_usage.py:17
_cdn_download_url	absent	feat: security hardening, global CLI, subagent personas, res	dropped on purpose	local helper replaced during a refactor; the Weixin adapter at gateway/platforms/weixin.py ships as stubs in this fork
_cdn_upload_url	absent	feat: security hardening, global CLI, subagent personas, res	dropped on purpose	local helper replaced during a refactor; the Weixin adapter at gateway/platforms/weixin.py ships as stubs in this fork
_check_hermes_model_warning	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	legacy vendor identifier replaced at the de-brand sweep
_check_xavani_model_warning	absent	feat: rebrand + institutional hardening + mandatory research	dropped on purpose	local helper replaced during a refactor; xavani_cli/model_switch.py
_coerce_bool	present	feat: security hardening, global CLI, subagent personas, res	kept	used today, defined at xavani_cli/moa_config.py:179 (19 references in the tree)
_copy_skills	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	local helper replaced during a refactor; scripts/lib/node-bootstrap.sh
_count_skills	present	feat: rename upstream → xavani across entire codebase + fix	kept	used today, defined at xavani_cli/dump.py:69 (12 references in the tree)
_count_stripped	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	local helper replaced during a refactor; scripts/lib/node-bootstrap.sh
_cron_summary	present	feat: rename upstream → xavani across entire codebase + fix	kept	used today, defined at xavani_cli/dump.py:87 (2 references in the tree)
_download_and_decrypt_media	absent	feat: security hardening, global CLI, subagent personas, res	dropped on purpose	local helper replaced during a refactor; the Weixin adapter at gateway/platforms/weixin.py ships as stubs in this fork
_download_bytes	absent	feat: security hardening, global CLI, subagent personas, res	dropped on purpose	local helper replaced during a refactor; the Weixin adapter at gateway/platforms/weixin.py ships as stubs in this fork
_enable	absent	feat: rename upstream → xavani across entire codebase + fix	kept	verified present today at tests/xavani_cli/test_plugin_scanner_recursion.py:62
_ensure_hermes_home_managed	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	legacy vendor identifier replaced at the de-brand sweep; renamed to _ensure_xavani_home_managed at xavani_cli/config.py:577
_env_value	absent	feat: rename upstream → xavani across entire codebase + fix	kept	verified present today at tests/xavani_cli/test_whatsapp_setup_ordering.py:45
_extract_text	present	feat: security hardening, global CLI, subagent personas, res	kept	used today, defined at agent/plugin_llm.py:529 (32 references in the tree)
_fetch_pypi_latest	present	feat: rename upstream → xavani across entire codebase + fix	kept	used today, defined at xavani_cli/banner.py:198 (5 references in the tree)
_find_bundled_tui	present	feat: rename upstream → xavani across entire codebase + fix	kept	used today, defined at xavani_cli/main.py:1039 (8 references in the tree)
_find_hermes_md	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	legacy vendor identifier replaced at the de-brand sweep; renamed to _find_xavani_md at agent/prompt_builder.py:101
_find_legacy_hermes_units	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	legacy vendor identifier replaced at the de-brand sweep; renamed to _find_legacy_xavani_units at xavani_cli/gateway.py:1616
_full_state_fixture	absent	feat: rebrand + institutional hardening + mandatory research	dropped on purpose	documentation or fixture for a removed line
_future_iso	absent	feat: rebrand + institutional hardening + mandatory research	dropped on purpose	documentation or fixture for a removed line
_get_config	present	feat: security hardening, global CLI, subagent personas, res	kept	used today, defined at tools/homeassistant_tool.py:40 (13 references in the tree)
_get_default_hermes_home	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	legacy vendor identifier replaced at the de-brand sweep; renamed to _get_default_xavani_home at xavani_cli/profiles.py:230
_get_hermes_home	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	legacy vendor identifier replaced at the de-brand sweep; renamed to _get_xavani_home at cron/scheduler.py:146
_get_hermes_home	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	legacy vendor identifier replaced at the de-brand sweep; renamed to _get_xavani_home at tools/tirith_security.py:153
_get_hermes_version	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	legacy vendor identifier replaced at the de-brand sweep; renamed to _get_xavani_version at agent/transports/codex_app_server_session.py:812
_get_hermes_version	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	legacy vendor identifier replaced at the de-brand sweep; renamed to _get_xavani_version at gateway/platforms/qqbot/utils.py:20
_get_updates	absent	feat: security hardening, global CLI, subagent personas, res	dropped on purpose	local helper replaced during a refactor; the Weixin adapter at gateway/platforms/weixin.py ships as stubs in this fork
_get_upload_url	present	feat: security hardening, global CLI, subagent personas, res	kept	used today, defined at gateway/platforms/weixin.py:143 (3 references in the tree)
_guarded_http_get	absent	feat: security hardening, global CLI, subagent personas, res	dropped on purpose	local helper replaced during a refactor; the hub at tools/skills_hub.py was cut to stubs in this fork
_guess_chat_type	present	feat: security hardening, global CLI, subagent personas, res	kept	used today, defined at gateway/platforms/qqbot/adapter.py:3014 (6 references in the tree)
_guest_mention_entity	absent	feat: rename upstream → xavani across entire codebase + fix	kept	verified present today at tests/gateway/test_telegram_format.py:884
_has_exhausted_bucket	absent	feat: rebrand + institutional hardening + mandatory research	dropped on purpose	local helper replaced during a refactor; agent/nous_rate_guard.py
_has_exhausted_bucket_in_object	absent	feat: rebrand + institutional hardening + mandatory research	dropped on purpose	local helper replaced during a refactor; agent/nous_rate_guard.py
_has_hermes_agent_browser	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	legacy vendor identifier replaced at the de-brand sweep; renamed to _has_xavani_agent_browser at xavani_cli/dep_ensure.py:61
_has_sensitive_name	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	local helper replaced during a refactor; scripts/lib/node-bootstrap.sh
_headers	present	feat: security hardening, global CLI, subagent personas, res	kept	used today, defined at oag_skills/mcp/fastmcp/templates/api_wrapper.py:21 (48 references in the tree)
_hermes_bin_dir	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	legacy vendor identifier replaced at the de-brand sweep; renamed to _xavani_bin_dir at tools/tirith_security.py:226
_hermes_exe_shims	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	legacy vendor identifier replaced at the de-brand sweep; renamed to _xavani_exe_shims at xavani_cli/main.py:7282
_hermes_home	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	legacy vendor identifier replaced at the de-brand sweep; renamed to _xavani_home at oag_skills/blockchain/hyperliquid/scripts/hyperliquid_client.py:53
_hermes_home	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	legacy vendor identifier replaced at the de-brand sweep; renamed to _xavani_home at oag_skills/productivity/telephony/scripts/telephony.py:76
_hermes_home	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	legacy vendor identifier replaced at the de-brand sweep; renamed to _xavani_home at optional-skills/blockchain/hyperliquid/scripts/hyperliquid_client.py:53
_hermes_home	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	legacy vendor identifier replaced at the de-brand sweep; renamed to _xavani_home at optional-skills/productivity/telephony/scripts/telephony.py:76
_hermes_home	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	legacy vendor identifier replaced at the de-brand sweep; renamed to _xavani_home at plugins/platforms/google_chat/oauth.py:102
_hermes_home	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	legacy vendor identifier replaced at the de-brand sweep; renamed to _xavani_home at xavani_cli/webhook.py:32
_hermes_home_for_target_user	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	legacy vendor identifier replaced at the de-brand sweep; renamed to _xavani_home_for_target_user at xavani_cli/gateway.py:2092
_hermes_home_path	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	legacy vendor identifier replaced at the de-brand sweep; renamed to _xavani_home_path at agent/file_safety.py:14
_hermes_path_argv	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	legacy vendor identifier replaced at the de-brand sweep; renamed to _xavani_path_argv at xavani_cli/kanban_db.py:5057
_hermes_path_markers	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	legacy vendor identifier replaced at the de-brand sweep; renamed to _xavani_path_markers at xavani_cli/uninstall.py:267
_hermes_version	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	legacy vendor identifier replaced at the de-brand sweep
_idempotency_race_worker	absent	feat: rename upstream → xavani across entire codebase + fix	kept	verified present today at tests/stress/test_atypical_scenarios.py:693
_inject_context_hermes_home	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	legacy vendor identifier replaced at the de-brand sweep; renamed to _inject_context_xavani_home at tools/environments/local.py:182
_invoke_jwt	absent	feat: rebrand + institutional hardening + mandatory research	dropped on purpose	documentation or fixture for a removed line
_is_default_hermes_home	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	legacy vendor identifier replaced at the de-brand sweep; renamed to _is_default_xavani_home at xavani_cli/uninstall.py:366
_is_hermes_provider_credential	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	legacy vendor identifier replaced at the de-brand sweep; renamed to _is_xavani_provider_credential at tools/env_passthrough.py:57
_is_nous_auxiliary_client	absent	feat: rebrand + institutional hardening + mandatory research	dropped on purpose	legacy vendor identifier replaced at the de-brand sweep
_is_stale_session_ret	absent	feat: security hardening, global CLI, subagent personas, res	dropped on purpose	local helper replaced during a refactor; the Weixin adapter at gateway/platforms/weixin.py ships as stubs in this fork
_is_trading_dir	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	local helper replaced during a refactor; scripts/lib/node-bootstrap.sh
_isolate_hermes	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	legacy vendor identifier replaced at the de-brand sweep; renamed to _isolate_xavani at tests/run_agent/test_concurrent_interrupt.py:18
_isolate_hermes_home	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	legacy vendor identifier replaced at the de-brand sweep; renamed to _isolate_xavani_home at tests/conftest.py:376
_isolate_hermes_home	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	legacy vendor identifier replaced at the de-brand sweep; renamed to _isolate_xavani_home at tests/test_mcp_serve.py:33
_isolate_hermes_home	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	legacy vendor identifier replaced at the de-brand sweep; renamed to _isolate_xavani_home at tests/tools/test_local_interrupt_cleanup.py:33
_isolated_hermes_home	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	legacy vendor identifier replaced at the de-brand sweep; renamed to _isolated_xavani_home at tests/xavani_cli/test_set_config_value.py:20
_json_dumps	absent	feat: security hardening, global CLI, subagent personas, res	dropped on purpose	local helper replaced during a refactor; the Weixin adapter at gateway/platforms/weixin.py ships as stubs in this fork
_jwt_with_claims	absent	feat: rebrand + institutional hardening + mandatory research	dropped on purpose	documentation or fixture for a removed line
_kanban_worker_skill_available	present	feat: rename upstream → xavani across entire codebase + fix	kept	used today, defined at xavani_cli/kanban_db.py:5111 (5 references in the tree)
_load_hermes_env	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	legacy vendor identifier replaced at the de-brand sweep; renamed to _load_xavani_env at xavani_cli/send_cmd.py:202
_load_hermes_env_vars	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	legacy vendor identifier replaced at the de-brand sweep; renamed to _load_xavani_env_vars at tools/environments/docker.py:100
_load_hermes_index	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	legacy vendor identifier replaced at the de-brand sweep
_load_hermes_md	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	legacy vendor identifier replaced at the de-brand sweep; renamed to _load_xavani_md at agent/prompt_builder.py:1307
_load_stale_index_cache	absent	feat: security hardening, global CLI, subagent personas, res	dropped on purpose	local helper replaced during a refactor; the hub at tools/skills_hub.py was cut to stubs in this fork
_load_supermemory_config	absent	feat: rename upstream → xavani across entire codebase + fix	kept	verified present today at plugins/memory/supermemory/__init__.py:107
_load_sync_buf	absent	feat: security hardening, global CLI, subagent personas, res	dropped on purpose	local helper replaced during a refactor; the Weixin adapter at gateway/platforms/weixin.py ships as stubs in this fork
_load_xavani_index	absent	feat: security hardening, global CLI, subagent personas, res	dropped on purpose	local helper replaced during a refactor; the hub at tools/skills_hub.py was cut to stubs in this fork
_load_yaml	present	feat: rename upstream → xavani across entire codebase + fix	kept	used today, defined at xavani_cli/profile_distribution.py:247 (7 references in the tree)
_looks_like_chatty_line_for_weixin	absent	feat: security hardening, global CLI, subagent personas, res	dropped on purpose	local helper replaced during a refactor; the Weixin adapter at gateway/platforms/weixin.py ships as stubs in this fork
_looks_like_heading_line_for_weixin	absent	feat: security hardening, global CLI, subagent personas, res	dropped on purpose	local helper replaced during a refactor; the Weixin adapter at gateway/platforms/weixin.py ships as stubs in this fork
_make_channel_message	absent	feat: rename upstream → xavani across entire codebase + fix	kept	verified present today at tests/gateway/test_telegram_channel_posts.py:105
_make_cli	absent	feat: rename upstream → xavani across entire codebase + fix	kept	verified present today at tests/cli/test_cli_copy_command.py:12
_make_enabled_plugin	absent	feat: rename upstream → xavani across entire codebase + fix	kept	verified present today at tests/test_transform_llm_output_hook.py:31
_make_get_files	absent	feat: rename upstream → xavani across entire codebase + fix	kept	verified present today at tests/tools/test_file_sync.py:30
_make_hermes_provider_class	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	legacy vendor identifier replaced at the de-brand sweep; renamed to _make_xavani_provider_class at tools/mcp_oauth_manager.py:95
_make_hermes_tree	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	legacy vendor identifier replaced at the de-brand sweep; renamed to _make_xavani_tree at tests/xavani_cli/test_backup.py:24
_make_manager	absent	feat: rename upstream → xavani across entire codebase + fix	kept	verified present today at tests/tools/test_file_sync.py:40
_make_runner	absent	feat: rename upstream → xavani across entire codebase + fix	kept	verified present today at tests/gateway/test_update_streaming.py:40
_make_ssl_connector	absent	feat: security hardening, global CLI, subagent personas, res	dropped on purpose	local helper replaced during a refactor; the Weixin adapter at gateway/platforms/weixin.py ships as stubs in this fork
_manager_provider_with_context	absent	feat: rename upstream → xavani across entire codebase + fix	kept	verified present today at tests/tools/test_mcp_oauth_metadata.py:103
_map_outcome_to_hermes	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	legacy vendor identifier replaced at the de-brand sweep; renamed to _map_outcome_to_xavani at acp_adapter/permissions.py:104
_media_reference	absent	feat: security hardening, global CLI, subagent personas, res	dropped on purpose	local helper replaced during a refactor; the Weixin adapter at gateway/platforms/weixin.py ships as stubs in this fork
_mention_entity	absent	feat: rename upstream → xavani across entire codebase + fix	kept	verified present today at tests/gateway/test_telegram_group_gating.py:115
_mention_entity	absent	feat: rename upstream → xavani across entire codebase + fix	kept	verified present today at tests/gateway/test_telegram_mention_boundaries.py:32
_message_type_from_media	absent	feat: security hardening, global CLI, subagent personas, res	dropped on purpose	local helper replaced during a refactor; the Weixin adapter at gateway/platforms/weixin.py ships as stubs in this fork
_mime_from_filename	absent	feat: security hardening, global CLI, subagent personas, res	dropped on purpose	local helper replaced during a refactor; the Weixin adapter at gateway/platforms/weixin.py ships as stubs in this fork
_mint_payload	absent	feat: rebrand + institutional hardening + mandatory research	dropped on purpose	documentation or fixture for a removed line
_module_hermes_argv	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	legacy vendor identifier replaced at the de-brand sweep; renamed to _module_xavani_argv at xavani_cli/kanban_db.py:4995
_normalize_bundle_path	absent	feat: security hardening, global CLI, subagent personas, res	dropped on purpose	local helper replaced during a refactor; the hub at tools/skills_hub.py was cut to stubs in this fork
_normalize_markdown_blocks	absent	feat: security hardening, global CLI, subagent personas, res	dropped on purpose	local helper replaced during a refactor; the Weixin adapter at gateway/platforms/weixin.py ships as stubs in this fork
_offer_openclaw_migration	present	feat: rename upstream → xavani across entire codebase + fix	kept	used today, defined at xavani_cli/setup.py:2993 (20 references in the tree)
_pack_markdown_blocks_for_weixin	absent	feat: security hardening, global CLI, subagent personas, res	dropped on purpose	local helper replaced during a refactor; the Weixin adapter at gateway/platforms/weixin.py ships as stubs in this fork
_parse_aes_key	absent	feat: security hardening, global CLI, subagent personas, res	dropped on purpose	local helper replaced during a refactor; the Weixin adapter at gateway/platforms/weixin.py ships as stubs in this fork
_parse_buckets_from_headers	absent	feat: rebrand + institutional hardening + mandatory research	dropped on purpose	local helper replaced during a refactor; agent/nous_rate_guard.py
_parse_reset_seconds	absent	feat: rebrand + institutional hardening + mandatory research	dropped on purpose	local helper replaced during a refactor; agent/nous_rate_guard.py
_pkcs7_pad	absent	feat: security hardening, global CLI, subagent personas, res	dropped on purpose	local helper replaced during a refactor; the Weixin adapter at gateway/platforms/weixin.py ships as stubs in this fork
_plant_skill	absent	feat: rename upstream → xavani across entire codebase + fix	kept	verified present today at tests/cron/test_cron_prompt_injection_skill.py:63
_pre_update_backup_dir	present	feat: rename upstream → xavani across entire codebase + fix	kept	used today, defined at xavani_cli/backup.py:798 (3 references in the tree)
_print_setup_summary	present	feat: rename upstream → xavani across entire codebase + fix	kept	used today, defined at xavani_cli/setup.py:367 (15 references in the tree)
_profile_arg	present	feat: rename upstream → xavani across entire codebase + fix	kept	used today, defined at xavani_cli/gateway.py:1298 (17 references in the tree)
_quarantine_running_hermes_exe	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	legacy vendor identifier replaced at the de-brand sweep; renamed to _quarantine_running_xavani_exe at xavani_cli/main.py:7297
_quick_snapshot_root	present	feat: rename upstream → xavani across entire codebase + fix	kept	used today, defined at xavani_cli/backup.py:511 (12 references in the tree)
_random_wechat_uin	absent	feat: security hardening, global CLI, subagent personas, res	dropped on purpose	local helper replaced during a refactor; the Weixin adapter at gateway/platforms/weixin.py ships as stubs in this fork
_read_index_cache	present	feat: security hardening, global CLI, subagent personas, res	kept	used today, defined at tools/skills_hub.py:883 (15 references in the tree)
_register_handler	present	feat: rebrand + institutional hardening + mandatory research	kept	used today, defined at xavani_cli/oag_commands.py:131 (10 references in the tree)
_register_into_hermes_commands	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	legacy vendor identifier replaced at the de-brand sweep; renamed to _register_into_xavani_commands at xavani_cli/oag_commands.py:764
_remove_hermes_pkce	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	legacy vendor identifier replaced at the de-brand sweep; renamed to _remove_xavani_pkce at agent/credential_sources.py:211
_reset_hermes_time_cache	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	legacy vendor identifier replaced at the de-brand sweep; renamed to _reset_xavani_time_cache at tests/test_timezone.py:27
_resolve_hermes_argv	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	legacy vendor identifier replaced at the de-brand sweep; renamed to _resolve_xavani_argv at xavani_cli/kanban_db.py:5070
_resolve_hermes_bin	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	legacy vendor identifier replaced at the de-brand sweep; renamed to _resolve_xavani_bin at gateway/run.py:1224
_resolve_hermes_home	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	legacy vendor identifier replaced at the de-brand sweep; renamed to _resolve_xavani_home at tools/credential_files.py:60
_rewrite_headers_for_weixin	absent	feat: security hardening, global CLI, subagent personas, res	dropped on purpose	local helper replaced during a refactor; the Weixin adapter at gateway/platforms/weixin.py ships as stubs in this fork
_rewrite_table_block_for_weixin	absent	feat: security hardening, global CLI, subagent personas, res	dropped on purpose	local helper replaced during a refactor; the Weixin adapter at gateway/platforms/weixin.py ships as stubs in this fork
_run	present	feat: rename upstream → xavani across entire codebase + fix	kept	used today, defined at tui_gateway/slash_worker.py:22 (521 references in the tree)
_run_apply_profile_override	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	documentation or fixture for a removed line
_run_first_time_quick_setup	present	feat: rename upstream → xavani across entire codebase + fix	kept	used today, defined at xavani_cli/setup.py:3360 (5 references in the tree)
_run_gateway_import	absent	feat: rename upstream → xavani across entire codebase + fix	kept	verified present today at tests/gateway/test_config_env_bridge_authority.py:28
_run_migrate_agent	absent	feat: rebrand + institutional hardening + mandatory research	dropped on purpose	local helper replaced during a refactor; xavani.py
_run_migrate_openclaw	absent	feat: rebrand + institutional hardening + mandatory research	dropped on purpose	legacy vendor identifier replaced at the de-brand sweep
_run_quick_setup	present	feat: rename upstream → xavani across entire codebase + fix	kept	used today, defined at xavani_cli/setup.py:3403 (4 references in the tree)
_safe_id	absent	feat: security hardening, global CLI, subagent personas, res	dropped on purpose	local helper replaced during a refactor; the Weixin adapter at gateway/platforms/weixin.py ships as stubs in this fork
_save_supermemory_config	absent	feat: rename upstream → xavani across entire codebase + fix	kept	verified present today at plugins/memory/supermemory/__init__.py:153
_save_sync_buf	absent	feat: security hardening, global CLI, subagent personas, res	dropped on purpose	local helper replaced during a refactor; the Weixin adapter at gateway/platforms/weixin.py ships as stubs in this fork
_search_one_source	absent	feat: security hardening, global CLI, subagent personas, res	dropped on purpose	local helper replaced during a refactor; the hub at tools/skills_hub.py was cut to stubs in this fork
_send_message	present	feat: security hardening, global CLI, subagent personas, res	kept	used today, defined at gateway/platforms/weixin.py:139 (9 references in the tree)
_send_typing	absent	feat: security hardening, global CLI, subagent personas, res	dropped on purpose	local helper replaced during a refactor; the Weixin adapter at gateway/platforms/weixin.py ships as stubs in this fork
_setup_hermes_auth	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	legacy vendor identifier replaced at the de-brand sweep; renamed to _setup_xavani_auth at tests/xavani_cli/test_auth_codex_provider.py:34
_setup_hermes_auth	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	legacy vendor identifier replaced at the de-brand sweep; renamed to _setup_xavani_auth at tests/xavani_cli/test_auth_xai_oauth_provider.py:46
_setup_nous_auth	absent	feat: rebrand + institutional hardening + mandatory research	dropped on purpose	legacy vendor identifier replaced at the de-brand sweep
_should_split_short_chat_block_for_weixin	absent	feat: security hardening, global CLI, subagent personas, res	dropped on purpose	local helper replaced during a refactor; the Weixin adapter at gateway/platforms/weixin.py ships as stubs in this fork
_skill_meta_to_dict	present	feat: security hardening, global CLI, subagent personas, res	kept	used today, defined at tools/skills_hub.py:637 (4 references in the tree)
_source_matches	absent	feat: security hardening, global CLI, subagent personas, res	dropped on purpose	local helper replaced during a refactor; the hub at tools/skills_hub.py was cut to stubs in this fork
_spawn_hermes_action	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	legacy vendor identifier replaced at the de-brand sweep; renamed to _spawn_xavani_action at xavani_cli/web_server.py:809
_split_delivery_units_for_weixin	absent	feat: security hardening, global CLI, subagent personas, res	dropped on purpose	local helper replaced during a refactor; the Weixin adapter at gateway/platforms/weixin.py ships as stubs in this fork
_split_markdown_blocks	absent	feat: security hardening, global CLI, subagent personas, res	dropped on purpose	local helper replaced during a refactor; the Weixin adapter at gateway/platforms/weixin.py ships as stubs in this fork
_split_table_row	absent	feat: security hardening, global CLI, subagent personas, res	dropped on purpose	local helper replaced during a refactor; the Weixin adapter at gateway/platforms/weixin.py ships as stubs in this fork
_split_text_for_weixin_delivery	absent	feat: security hardening, global CLI, subagent personas, res	dropped on purpose	local helper replaced during a refactor; the Weixin adapter at gateway/platforms/weixin.py ships as stubs in this fork
_start_runner	absent	feat: rebrand + institutional hardening + mandatory research	dropped on purpose	documentation or fixture for a removed line
_state_path	present	feat: rebrand + institutional hardening + mandatory research	kept	used today, defined at xavani_cli/active_sessions.py:208 (31 references in the tree)
_strip_sensitive	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	local helper replaced during a refactor; scripts/lib/node-bootstrap.sh
_sync_buf_path	absent	feat: security hardening, global CLI, subagent personas, res	dropped on purpose	local helper replaced during a refactor; the Weixin adapter at gateway/platforms/weixin.py ships as stubs in this fork
_sync_hermes_home_from_systemd_unit	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	legacy vendor identifier replaced at the de-brand sweep; renamed to _sync_xavani_home_from_systemd_unit at xavani_cli/gateway.py:715
_tmp_hermes_home	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	legacy vendor identifier replaced at the de-brand sweep; renamed to _tmp_xavani_home at tests/plugins/image_gen/test_openai_codex_provider.py:59
_tmp_hermes_home	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	legacy vendor identifier replaced at the de-brand sweep; renamed to _tmp_xavani_home at tests/plugins/image_gen/test_openai_provider.py:37
_upload_ciphertext	absent	feat: security hardening, global CLI, subagent personas, res	dropped on purpose	local helper replaced during a refactor; the Weixin adapter at gateway/platforms/weixin.py ships as stubs in this fork
_validate_bundle_rel_path	absent	feat: security hardening, global CLI, subagent personas, res	dropped on purpose	local helper replaced during a refactor; the hub at tools/skills_hub.py was cut to stubs in this fork
_validate_category_name	absent	feat: security hardening, global CLI, subagent personas, res	dropped on purpose	local helper replaced during a refactor; the hub at tools/skills_hub.py was cut to stubs in this fork
_validate_skill_name	absent	feat: security hardening, global CLI, subagent personas, res	dropped on purpose	local helper replaced during a refactor; the hub at tools/skills_hub.py was cut to stubs in this fork
_verifier_exit_code	absent	feat(bench): llm_judge verifier, per-task timeout, category	kept	verified present today at scripts/task_bench/run_bench.py:185
_verifier_pytest	absent	feat(bench): llm_judge verifier, per-task timeout, category	kept	verified present today at scripts/task_bench/run_bench.py:168
_wrap_copy_friendly_lines_for_weixin	absent	feat: security hardening, global CLI, subagent personas, res	dropped on purpose	local helper replaced during a refactor; the Weixin adapter at gateway/platforms/weixin.py ships as stubs in this fork
_write_auth_store	absent	feat: rebrand + institutional hardening + mandatory research	dropped on purpose	documentation or fixture for a removed line
_write_auth_store	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	documentation or fixture for a removed line
_write_full_zip_backup	present	feat: rename upstream → xavani across entire codebase + fix	kept	used today, defined at xavani_cli/backup.py:721 (4 references in the tree)
_write_index_cache	present	feat: security hardening, global CLI, subagent personas, res	kept	used today, defined at tools/skills_hub.py:868 (18 references in the tree)
_write_xai_pool_entry	absent	feat: rebrand + institutional hardening + mandatory research	dropped on purpose	documentation or fixture for a removed line
_write_yaml	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	local helper replaced during a refactor; scripts/lib/node-bootstrap.sh
_xavani_version	present	feat: rebrand + institutional hardening + mandatory research	kept	present in the tree, referenced in 3 places starting at gateway/platforms/email.py
append_audit_log	present	feat: security hardening, global CLI, subagent personas, res	kept	used today, defined at tools/skills_hub.py:838 (14 references in the tree)
bundle_content_hash	present	feat: security hardening, global CLI, subagent personas, res	kept	used today, defined at tools/skills_hub.py:633 (9 references in the tree)
check_for_skill_updates	present	feat: security hardening, global CLI, subagent personas, res	kept	used today, defined at tools/skills_hub.py:855 (11 references in the tree)
check_hermes_requires	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	legacy vendor identifier replaced at the de-brand sweep; renamed to check_xavani_requires at xavani_cli/profile_distribution.py:301
check_weixin_requirements	present	feat: security hardening, global CLI, subagent personas, res	kept	used today, defined at gateway/platforms/weixin.py:114 (8 references in the tree)
create_source_router	present	feat: security hardening, global CLI, subagent personas, res	kept	used today, defined at tools/skills_hub.py:742 (29 references in the tree)
display_hermes_home	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	legacy vendor identifier replaced at the de-brand sweep; renamed to display_xavani_home at xavani_constants.py:261
ensure_hermes_home	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	legacy vendor identifier replaced at the de-brand sweep; renamed to ensure_xavani_home at xavani_cli/config.py:550
ensure_hub_dirs	present	feat: security hardening, global CLI, subagent personas, res	kept	used today, defined at tools/skills_hub.py:842 (9 references in the tree)
format_managed_message	present	feat: rename upstream → xavani across entire codebase + fix	kept	used today, defined at xavani_cli/config.py:319 (11 references in the tree)
format_remaining	present	feat: rebrand + institutional hardening + mandatory research	kept	present in the tree, referenced in 1 places starting at agent/conversation_loop.py
fresh_constants	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	documentation or fixture for a removed line
generate_changelog	absent	fix: update all upstream URLs to enternovate/xavani-agent, a	kept	verified present today at scripts/release.py:1570
generate_hermes_tools_module	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	legacy vendor identifier replaced at the de-brand sweep; renamed to generate_xavani_tools_module at tools/code_execution_tool.py:240
get_default_hermes_root	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	legacy vendor identifier replaced at the de-brand sweep; renamed to get_default_xavani_root at xavani_constants.py:130
get_hermes_dir	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	legacy vendor identifier replaced at the de-brand sweep; renamed to get_xavani_dir at xavani_constants.py:240
get_hermes_home	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	legacy vendor identifier replaced at the de-brand sweep; renamed to get_xavani_home at xavani_constants.py:48
get_hermes_home_override	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	legacy vendor identifier replaced at the de-brand sweep; renamed to get_xavani_home_override at xavani_constants.py:40
has_legacy_hermes_units	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	legacy vendor identifier replaced at the de-brand sweep; renamed to has_legacy_xavani_units at xavani_cli/gateway.py:1654
hermes_auth_only_env	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	legacy vendor identifier replaced at the de-brand sweep; renamed to xavani_auth_only_env at tests/xavani_cli/test_codex_cli_model_picker.py:41
hermes_available	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	legacy vendor identifier replaced at the de-brand sweep; renamed to xavani_available at oag_skills/creative/kanban-video-orchestrator/scripts/monitor.py:34
hermes_available	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	legacy vendor identifier replaced at the de-brand sweep; renamed to xavani_available at optional-skills/creative/kanban-video-orchestrator/scripts/monitor.py:34
hermes_client_tag	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	legacy vendor identifier replaced at the de-brand sweep
hermes_env	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	legacy vendor identifier replaced at the de-brand sweep; renamed to xavani_env at tests/cron/test_cron_no_agent.py:26
hermes_home	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	legacy vendor identifier replaced at the de-brand sweep; renamed to xavani_home at tests/agent/test_external_skills.py:28
hermes_home	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	legacy vendor identifier replaced at the de-brand sweep; renamed to xavani_home at tests/agent/test_skill_commands_reload.py:43
hermes_home	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	legacy vendor identifier replaced at the de-brand sweep; renamed to xavani_home at tests/cli/test_cli_goal_interrupt.py:33
hermes_home	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	legacy vendor identifier replaced at the de-brand sweep; renamed to xavani_home at tests/cli/test_save_conversation_location.py:30
hermes_home	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	legacy vendor identifier replaced at the de-brand sweep; renamed to xavani_home at tests/gateway/test_config_env_bridge_authority.py:105
hermes_home	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	legacy vendor identifier replaced at the de-brand sweep; renamed to xavani_home at tests/gateway/test_goal_verdict_send.py:28
hermes_home	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	legacy vendor identifier replaced at the de-brand sweep; renamed to xavani_home at tests/test_xavani_logging.py:55
hermes_home	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	legacy vendor identifier replaced at the de-brand sweep; renamed to xavani_home at tests/tools/test_delegate_subagent_timeout_diagnostic.py:36
hermes_home	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	legacy vendor identifier replaced at the de-brand sweep; renamed to xavani_home at tests/tui_gateway/test_goal_command.py:26
hermes_home	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	legacy vendor identifier replaced at the de-brand sweep; renamed to xavani_home at tests/xavani_cli/test_debug.py:22
hermes_home	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	legacy vendor identifier replaced at the de-brand sweep; renamed to xavani_home at tests/xavani_cli/test_goals.py:23
hermes_home_with_config	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	legacy vendor identifier replaced at the de-brand sweep; renamed to xavani_home_with_config at tests/agent/test_external_skills_dirs_cache.py:32
hermes_lsp_bin_dir	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	legacy vendor identifier replaced at the de-brand sweep; renamed to xavani_lsp_bin_dir at agent/lsp/install.py:122
hermes_xai_user_agent	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	legacy vendor identifier replaced at the de-brand sweep; renamed to xavani_xai_user_agent at tools/xai_http.py:30
install	present	feat: rebrand + institutional hardening + mandatory research	kept	used today, defined at xavani_cli/safe_logging.py:284 (8098 references in the tree)
install_from_quarantine	present	feat: security hardening, global CLI, subagent personas, res	kept	used today, defined at tools/skills_hub.py:863 (5 references in the tree)
is_genuine_nous_rate_limit	present	feat: rebrand + institutional hardening + mandatory research	kept	used today, defined at agent/nous_rate_guard.py:35 (5 references in the tree)
is_nous_hermes_non_agentic	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	legacy vendor identifier replaced at the de-brand sweep
is_nous_xavani_non_agentic	absent	feat: rebrand + institutional hardening + mandatory research	dropped on purpose	legacy vendor identifier replaced at the de-brand sweep
is_safe_url	present	feat: rebrand + institutional hardening + mandatory research	kept	used today, defined at gateway/security.py:211 (152 references in the tree)
isolated_hermes_home	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	legacy vendor identifier replaced at the de-brand sweep; renamed to isolated_xavani_home at tests/tools/test_credential_pool_env_fallback.py:39
iter_sync_files	present	feat: rename upstream → xavani across entire codebase + fix	kept	used today, defined at tools/environments/file_sync.py:58 (17 references in the tree)
load_hermes_dotenv	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	legacy vendor identifier replaced at the de-brand sweep; renamed to load_xavani_dotenv at xavani_cli/env_loader.py:146
load_weixin_account	absent	feat: security hardening, global CLI, subagent personas, res	must restore	Weixin account state no longer loads from disk; the adapter is a stub while WEIXIN_* config is still parsed
main	present	feat: rename upstream → xavani across entire codebase + fix	kept	used today, defined at batch_runner.py:1157 (5416 references in the tree)
main	present	feat: rebrand + institutional hardening + mandatory research	kept	used today, defined at xavani.py:620 (5416 references in the tree)
migrate_hermes	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	legacy vendor identifier replaced at the de-brand sweep
nous_portal_tags	present	feat: rebrand + institutional hardening + mandatory research	kept	used today, defined at agent/portal_tags.py:17 (7 references in the tree)
parallel_search_sources	present	feat: security hardening, global CLI, subagent personas, res	kept	used today, defined at tools/skills_hub.py:756 (6 references in the tree)
parse_verifier	present	feat(bench): llm_judge verifier, per-task timeout, category	kept	used today, defined at scripts/task_bench/run_bench.py:249 (23 references in the tree)
qr_login	present	feat: security hardening, global CLI, subagent personas, res	kept	used today, defined at gateway/platforms/weixin.py:123 (5 references in the tree)
quarantine_bundle	present	feat: security hardening, global CLI, subagent personas, res	kept	used today, defined at tools/skills_hub.py:651 (10 references in the tree)
rate_guard_env	absent	feat: rebrand + institutional hardening + mandatory research	dropped on purpose	documentation or fixture for a removed line
read_hermes_oauth_credentials	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	legacy vendor identifier replaced at the de-brand sweep; renamed to read_xavani_oauth_credentials at agent/anthropic_adapter.py:1312
reclaimer_loop	absent	feat: rename upstream → xavani across entire codebase + fix	kept	verified present today at tests/stress/test_concurrency_mixed.py:148
reclaimer_loop	absent	feat: rename upstream → xavani across entire codebase + fix	kept	verified present today at tests/stress/test_concurrency_reclaim_race.py:102
record_nous_rate_limit	present	feat: rebrand + institutional hardening + mandatory research	kept	used today, defined at agent/nous_rate_guard.py:27 (4 references in the tree)
remove_hermes_env_vars_windows	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	legacy vendor identifier replaced at the de-brand sweep; renamed to remove_xavani_env_vars_windows at xavani_cli/uninstall.py:319
remove_legacy_hermes_units	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	legacy vendor identifier replaced at the de-brand sweep; renamed to remove_legacy_xavani_units at xavani_cli/gateway.py:1678
remove_path_from_windows_registry	present	feat: rename upstream → xavani across entire codebase + fix	kept	used today, defined at xavani_cli/uninstall.py:280 (2 references in the tree)
remove_portable_tooling_windows	present	feat: rename upstream → xavani across entire codebase + fix	kept	used today, defined at xavani_cli/uninstall.py:345 (2 references in the tree)
reset_hermes_home_override	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	legacy vendor identifier replaced at the de-brand sweep; renamed to reset_xavani_home_override at xavani_constants.py:35
resolve_hermes_bin	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	legacy vendor identifier replaced at the de-brand sweep; renamed to resolve_xavani_bin at xavani_cli/relaunch.py:84
route	present	chore(security): remove internal planning docs and scrub ref	kept	used today, defined at model_router.py:178 (872 references in the tree)
run_hermes_oauth_login_pure	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	legacy vendor identifier replaced at the de-brand sweep; renamed to run_xavani_oauth_login_pure at agent/anthropic_adapter.py:1207
save_config	present	feat: rename upstream → xavani across entire codebase + fix	kept	used today, defined at xavani_cli/config.py:4683 (353 references in the tree)
save_weixin_account	absent	feat: security hardening, global CLI, subagent personas, res	must restore	Weixin account tokens are never persisted; tests/gateway/test_weixin.py is skipped at file level until the adapter returns
send_weixin_direct	present	feat: security hardening, global CLI, subagent personas, res	kept	used today, defined at gateway/platforms/weixin.py:127 (5 references in the tree)
server	present	feat: rename upstream → xavani across entire codebase + fix	kept	used today, defined at tests/tui_gateway/test_goal_command.py:41 (7664 references in the tree)
set_hermes_home_override	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	legacy vendor identifier replaced at the de-brand sweep; renamed to set_xavani_home_override at xavani_constants.py:25
shared_store_env	absent	feat: rebrand + institutional hardening + mandatory research	dropped on purpose	documentation or fixture for a removed line
show_startup_explanation	absent	feat: rebrand + institutional hardening + mandatory research	kept	verified present today at xavani.py:183
show_xavani_banner	absent	feat: rebrand + institutional hardening + mandatory research	kept	verified present today at xavani.py:241
slack_app_manifest	present	feat: rename upstream → xavani across entire codebase + fix	kept	used today, defined at xavani_cli/commands.py:1129 (10 references in the tree)
test_auto_create_thread_falls_back_to_hermes_when_only_mentions	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	its feature was removed and the test went with it
test_auxiliary_client_nous_extra_body_uses_helper	absent	feat: rebrand + institutional hardening + mandatory research	dropped on purpose	its feature was removed and the test went with it
test_blocks_sensitive_home_and_hermes_paths	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	its feature was removed and the test went with it
test_cache_invalidates_on_mtime_change	absent	feat: rename upstream → xavani across entire codebase + fix	kept	verified present today at tests/agent/test_external_skills_dirs_cache.py:78
test_cache_reuses_result_without_reparsing	absent	feat: rename upstream → xavani across entire codebase + fix	kept	verified present today at tests/agent/test_external_skills_dirs_cache.py:60
test_check_website_access_uses_dynamic_hermes_home	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	its feature was removed and the test went with it
test_cmd_proxy_providers_runs	absent	feat: rebrand + institutional hardening + mandatory research	dropped on purpose	its feature was removed and the test went with it
test_cmd_proxy_start_refuses_unknown_provider	absent	feat: rebrand + institutional hardening + mandatory research	dropped on purpose	its feature was removed and the test went with it
test_cmd_proxy_start_refuses_when_unauthenticated	absent	feat: rebrand + institutional hardening + mandatory research	dropped on purpose	its feature was removed and the test went with it
test_cmd_proxy_status_runs	absent	feat: rebrand + institutional hardening + mandatory research	dropped on purpose	its feature was removed and the test went with it
test_codex_picker_uses_live_codex_catalog	absent	feat: rename upstream → xavani across entire codebase + fix	kept	verified present today at tests/xavani_cli/test_codex_cli_model_picker.py:84
test_config_display_busy_input_mode_wins_over_stale_env	absent	feat: rename upstream → xavani across entire codebase + fix	kept	verified present today at tests/gateway/test_config_env_bridge_authority.py:141
test_config_gateway_timeout_wins_over_stale_env	absent	feat: rename upstream → xavani across entire codebase + fix	kept	verified present today at tests/gateway/test_config_env_bridge_authority.py:124
test_config_max_turns_wins_over_stale_env	absent	feat: rename upstream → xavani across entire codebase + fix	kept	verified present today at tests/gateway/test_config_env_bridge_authority.py:111
test_config_timezone_wins_over_stale_env	absent	feat: rename upstream → xavani across entire codebase + fix	kept	verified present today at tests/gateway/test_config_env_bridge_authority.py:150
test_copilot_uses_hermes_slug	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	its feature was removed and the test went with it
test_create_job_default_is_not_no_agent	absent	feat: rename upstream → xavani across entire codebase + fix	kept	verified present today at tests/cron/test_cron_no_agent.py:78
test_create_job_no_agent_requires_script	absent	feat: rename upstream → xavani across entire codebase + fix	kept	verified present today at tests/cron/test_cron_no_agent.py:52
test_create_job_no_agent_stores_field	absent	feat: rename upstream → xavani across entire codebase + fix	kept	verified present today at tests/cron/test_cron_no_agent.py:59
test_cronjob_tool_create_does_not_require_prompt_when_no_agent	absent	feat: rename upstream → xavani across entire codebase + fix	kept	verified present today at tests/cron/test_cron_no_agent.py:176
test_cronjob_tool_create_no_agent_with_script_succeeds	absent	feat: rename upstream → xavani across entire codebase + fix	kept	verified present today at tests/cron/test_cron_no_agent.py:116
test_cronjob_tool_create_no_agent_without_script_errors	absent	feat: rename upstream → xavani across entire codebase + fix	kept	verified present today at tests/cron/test_cron_no_agent.py:106
test_cronjob_tool_update_no_agent_without_script_errors	absent	feat: rename upstream → xavani across entire codebase + fix	kept	verified present today at tests/cron/test_cron_no_agent.py:162
test_cronjob_tool_update_toggles_no_agent	absent	feat: rename upstream → xavani across entire codebase + fix	kept	verified present today at tests/cron/test_cron_no_agent.py:136
test_dockerfile_chowns_runtime_node_modules_to_hermes_user	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	its feature was removed and the test went with it
test_does_not_match_unrelated_models	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	its feature was removed and the test went with it
test_does_not_match_unrelated_models	absent	feat: rebrand + institutional hardening + mandatory research	dropped on purpose	its feature was removed and the test went with it
test_env_lookup_reads_hermes_dotenv	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	its feature was removed and the test went with it
test_env_value_survives_when_config_omits_key	absent	feat: rename upstream → xavani across entire codebase + fix	kept	verified present today at tests/gateway/test_config_env_bridge_authority.py:159
test_forced_legacy_env_skips_invoke_scope_and_jwt_storage	absent	feat: rebrand + institutional hardening + mandatory research	dropped on purpose	its feature was removed and the test went with it
test_get_adapter_case_insensitive	absent	feat: rebrand + institutional hardening + mandatory research	dropped on purpose	its feature was removed and the test went with it
test_get_adapter_returns_instance	absent	feat: rebrand + institutional hardening + mandatory research	dropped on purpose	its feature was removed and the test went with it
test_get_adapter_returns_xai_instance	absent	feat: rebrand + institutional hardening + mandatory research	dropped on purpose	its feature was removed and the test went with it
test_get_adapter_unknown_provider_raises	absent	feat: rebrand + institutional hardening + mandatory research	dropped on purpose	its feature was removed and the test went with it
test_get_container_exec_info_not_skipped_when_hermes_dev_zero	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	its feature was removed and the test went with it
test_get_container_exec_info_skipped_when_hermes_dev	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	its feature was removed and the test went with it
test_get_nous_auth_status_auth_store_fallback	absent	feat: rebrand + institutional hardening + mandatory research	dropped on purpose	its feature was removed and the test went with it
test_get_nous_auth_status_checks_credential_pool	absent	feat: rebrand + institutional hardening + mandatory research	dropped on purpose	its feature was removed and the test went with it
test_get_nous_auth_status_empty_returns_not_logged_in	absent	feat: rebrand + institutional hardening + mandatory research	dropped on purpose	its feature was removed and the test went with it
test_get_nous_auth_status_prefers_runtime_auth_store_over_stale_pool	absent	feat: rebrand + institutional hardening + mandatory research	dropped on purpose	its feature was removed and the test went with it
test_get_nous_auth_status_reports_revoked_refresh_session	absent	feat: rebrand + institutional hardening + mandatory research	dropped on purpose	its feature was removed and the test went with it
test_goal_verdict_budget_exhausted_sends_pause	absent	feat: rename upstream → xavani across entire codebase + fix	kept	verified present today at tests/gateway/test_goal_verdict_send.py:159
test_goal_verdict_continue_enqueues_continuation	absent	feat: rename upstream → xavani across entire codebase + fix	kept	verified present today at tests/gateway/test_goal_verdict_send.py:131
test_goal_verdict_done_sent_via_adapter_send	absent	feat: rename upstream → xavani across entire codebase + fix	kept	verified present today at tests/gateway/test_goal_verdict_send.py:104
test_goal_verdict_skipped_when_no_active_goal	absent	feat: rename upstream → xavani across entire codebase + fix	kept	verified present today at tests/gateway/test_goal_verdict_send.py:188
test_goal_verdict_survives_adapter_without_send	absent	feat: rename upstream → xavani across entire codebase + fix	kept	verified present today at tests/gateway/test_goal_verdict_send.py:204
test_has_hermes_agent_browser_legacy_node_modules_path	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	its feature was removed and the test went with it
test_has_hermes_agent_browser_posix_path	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	its feature was removed and the test went with it
test_has_hermes_agent_browser_windows_path	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	its feature was removed and the test went with it
test_hermes_cli_init_does_not_eagerly_resolve_runtime_provider	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	its feature was removed and the test went with it
test_hermes_client_tag_format	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	its feature was removed and the test went with it
test_hermes_client_tag_includes_current_version	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	its feature was removed and the test went with it
test_hermes_launcher_wrapper_clears_python_env_before_exec	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	its feature was removed and the test went with it
test_hermes_provider_forwards_401_triggers_refresh	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	its feature was removed and the test went with it
test_hermes_provider_forwards_asend_values	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	its feature was removed and the test went with it
test_hermes_provider_subclass_exists	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	its feature was removed and the test went with it
test_hermes_src_root_inserted_at_front	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	its feature was removed and the test went with it
test_import_loads_env_from_hermes_home	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	its feature was removed and the test went with it
test_init_env_args_prefers_shell_env_over_hermes_dotenv	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	its feature was removed and the test went with it
test_init_env_args_uses_hermes_dotenv_for_allowlisted_env	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	its feature was removed and the test went with it
test_kilo_overlay_uses_hermes_slug	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	its feature was removed and the test went with it
test_kimi_for_coding_overlay_uses_hermes_slug	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	its feature was removed and the test went with it
test_legacy_auth_mode_bypasses_usable_invoke_jwt	absent	feat: rebrand + institutional hardening + mandatory research	dropped on purpose	its feature was removed and the test went with it
test_load_hermes_env_bridges_config_yaml_scalars	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	its feature was removed and the test went with it
test_load_hermes_env_does_not_override_existing	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	its feature was removed and the test went with it
test_load_hermes_env_handles_missing_files	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	its feature was removed and the test went with it
test_make_tui_argv_dev_prebuilds_hermes_ink	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	its feature was removed and the test went with it
test_managed_access_token_refresh_failure_quarantines_tokens	absent	feat: rebrand + institutional hardening + mandatory research	dropped on purpose	its feature was removed and the test went with it
test_managed_gateway_access_token_uses_newer_shared_token	absent	feat: rebrand + institutional hardening + mandatory research	dropped on purpose	its feature was removed and the test went with it
test_manager_builds_hermes_provider_subclass	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	its feature was removed and the test went with it
test_matches_real_nous_hermes_chat_models	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	its feature was removed and the test went with it
test_matches_real_nous_xavani_chat_models	absent	feat: rebrand + institutional hardening + mandatory research	dropped on purpose	its feature was removed and the test went with it
test_metadata_as_dict_with_hermes	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	its feature was removed and the test went with it
test_mint_retry_uses_latest_rotated_refresh_token	absent	feat: rebrand + institutional hardening + mandatory research	dropped on purpose	its feature was removed and the test went with it
test_none_like_inputs_are_safe	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	its feature was removed and the test went with it
test_none_like_inputs_are_safe	absent	feat: rebrand + institutional hardening + mandatory research	dropped on purpose	its feature was removed and the test went with it
test_normal_path_still_works	absent	feat: rename upstream → xavani across entire codebase + fix	kept	verified present today at tests/xavani_cli/test_codex_cli_model_picker.py:72
test_nous_adapter_authenticated_with_agent_key	absent	feat: rebrand + institutional hardening + mandatory research	dropped on purpose	its feature was removed and the test went with it
test_nous_adapter_authenticated_with_refresh_token_only	absent	feat: rebrand + institutional hardening + mandatory research	dropped on purpose	its feature was removed and the test went with it
test_nous_adapter_concurrent_refresh_serialized	absent	feat: rebrand + institutional hardening + mandatory research	dropped on purpose	its feature was removed and the test went with it
test_nous_adapter_get_credential_raises_on_refresh_failure	absent	feat: rebrand + institutional hardening + mandatory research	dropped on purpose	its feature was removed and the test went with it
test_nous_adapter_get_credential_raises_when_no_agent_key_returned	absent	feat: rebrand + institutional hardening + mandatory research	dropped on purpose	its feature was removed and the test went with it
test_nous_adapter_get_credential_raises_when_not_logged_in	absent	feat: rebrand + institutional hardening + mandatory research	dropped on purpose	its feature was removed and the test went with it
test_nous_adapter_get_credential_uses_runtime_resolver	absent	feat: rebrand + institutional hardening + mandatory research	dropped on purpose	its feature was removed and the test went with it
test_nous_adapter_metadata	absent	feat: rebrand + institutional hardening + mandatory research	dropped on purpose	its feature was removed and the test went with it
test_nous_adapter_not_authenticated_when_no_auth_file	absent	feat: rebrand + institutional hardening + mandatory research	dropped on purpose	its feature was removed and the test went with it
test_nous_adapter_not_authenticated_when_provider_missing	absent	feat: rebrand + institutional hardening + mandatory research	dropped on purpose	its feature was removed and the test went with it
test_nous_adapter_quarantines_terminal_refresh_failure	absent	feat: rebrand + institutional hardening + mandatory research	dropped on purpose	its feature was removed and the test went with it
test_nous_adapter_retry_credential_forces_legacy_mint	absent	feat: rebrand + institutional hardening + mandatory research	dropped on purpose	its feature was removed and the test went with it
test_nous_adapter_retry_credential_skips_opaque_bearer	absent	feat: rebrand + institutional hardening + mandatory research	dropped on purpose	its feature was removed and the test went with it
test_nous_device_code_login_retries_legacy_scope_when_invoke_refused	absent	feat: rebrand + institutional hardening + mandatory research	dropped on purpose	its feature was removed and the test went with it
test_nous_inference_auth_logs_do_not_include_secret_values	absent	feat: rebrand + institutional hardening + mandatory research	dropped on purpose	its feature was removed and the test went with it
test_nous_portal_tags_contains_product_and_client	absent	feat: rebrand + institutional hardening + mandatory research	dropped on purpose	its feature was removed and the test went with it
test_nous_portal_tags_returns_fresh_list	absent	feat: rebrand + institutional hardening + mandatory research	dropped on purpose	its feature was removed and the test went with it
test_nous_provider_profile_uses_helper	absent	feat: rebrand + institutional hardening + mandatory research	dropped on purpose	its feature was removed and the test went with it
test_persist_nous_credentials_allows_recovery_from_401	absent	feat: rebrand + institutional hardening + mandatory research	dropped on purpose	its feature was removed and the test went with it
test_persist_nous_credentials_custom_label_survives_reseed	absent	feat: rebrand + institutional hardening + mandatory research	dropped on purpose	its feature was removed and the test went with it
test_persist_nous_credentials_embeds_custom_label	absent	feat: rebrand + institutional hardening + mandatory research	dropped on purpose	its feature was removed and the test went with it
test_persist_nous_credentials_idempotent_no_duplicate_pool_entries	absent	feat: rebrand + institutional hardening + mandatory research	dropped on purpose	its feature was removed and the test went with it
test_persist_nous_credentials_mirrors_to_shared_store	absent	feat: rebrand + institutional hardening + mandatory research	dropped on purpose	its feature was removed and the test went with it
test_persist_nous_credentials_no_label_uses_auto_derived	absent	feat: rebrand + institutional hardening + mandatory research	dropped on purpose	its feature was removed and the test went with it
test_persist_nous_credentials_reloads_pool_after_singleton_write	absent	feat: rebrand + institutional hardening + mandatory research	dropped on purpose	its feature was removed and the test went with it
test_persist_nous_credentials_writes_both_pool_and_providers	absent	feat: rebrand + institutional hardening + mandatory research	dropped on purpose	its feature was removed and the test went with it
test_recommended_update_command_defaults_to_hermes_update	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	its feature was removed and the test went with it
test_refresh_non_reuse_error_keeps_original_description	absent	feat: rebrand + institutional hardening + mandatory research	dropped on purpose	its feature was removed and the test went with it
test_refresh_token_exchange_sends_refresh_token_header	absent	feat: rebrand + institutional hardening + mandatory research	dropped on purpose	its feature was removed and the test went with it
test_refresh_token_persisted_when_mint_returns_insufficient_credits	absent	feat: rebrand + institutional hardening + mandatory research	dropped on purpose	its feature was removed and the test went with it
test_refresh_token_persisted_when_mint_times_out	absent	feat: rebrand + institutional hardening + mandatory research	dropped on purpose	its feature was removed and the test went with it
test_refresh_token_reuse_detection_surfaces_actionable_message	absent	feat: rebrand + institutional hardening + mandatory research	dropped on purpose	its feature was removed and the test went with it
test_refresh_token_reuse_error_code_is_terminal	absent	feat: rebrand + institutional hardening + mandatory research	dropped on purpose	its feature was removed and the test went with it
test_registry_defaults_to_hermes_home	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	its feature was removed and the test went with it
test_registry_lists_nous	absent	feat: rebrand + institutional hardening + mandatory research	dropped on purpose	its feature was removed and the test went with it
test_registry_lists_xai	absent	feat: rebrand + institutional hardening + mandatory research	dropped on purpose	its feature was removed and the test went with it
test_reload_env_rpc_calls_hermes_cli_reload_env	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	its feature was removed and the test went with it
test_resolve_hermes_argv_absolutizes_relative_exe_shim	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	its feature was removed and the test went with it
test_resolve_hermes_argv_avoids_implicit_windows_batch_shim	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	its feature was removed and the test went with it
test_resolve_hermes_argv_falls_back_to_module_form_when_no_path_shim	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	its feature was removed and the test went with it
test_resolve_hermes_argv_hermes_bin_bare_cmd_uses_module_fallback	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	its feature was removed and the test went with it
test_resolve_hermes_argv_hermes_bin_bare_name_ignores_cwd	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	its feature was removed and the test went with it
test_resolve_hermes_argv_hermes_bin_bare_name_uses_path	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	its feature was removed and the test went with it
test_resolve_hermes_argv_hermes_bin_unresolved_bare_name_falls_back	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	its feature was removed and the test went with it
test_resolve_hermes_argv_honors_hermes_bin_path_override	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	its feature was removed and the test went with it
test_resolve_hermes_argv_module_actually_runs	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	its feature was removed and the test went with it
test_resolve_hermes_argv_prefers_path_shim	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	its feature was removed and the test went with it
test_resolve_nous_runtime_credentials_does_not_apply_legacy_ttl_to_invoke_jwt	absent	feat: rebrand + institutional hardening + mandatory research	dropped on purpose	its feature was removed and the test went with it
test_resolve_nous_runtime_credentials_falls_back_when_invoke_scope_missing	absent	feat: rebrand + institutional hardening + mandatory research	dropped on purpose	its feature was removed and the test went with it
test_resolve_nous_runtime_credentials_invoke_jwt_is_idempotent	absent	feat: rebrand + institutional hardening + mandatory research	dropped on purpose	its feature was removed and the test went with it
test_resolve_nous_runtime_credentials_prefers_invoke_jwt_and_mirrors	absent	feat: rebrand + institutional hardening + mandatory research	dropped on purpose	its feature was removed and the test went with it
test_resolve_nous_runtime_credentials_trusts_invoke_jwt_exp_over_stale_metadata	absent	feat: rebrand + institutional hardening + mandatory research	dropped on purpose	its feature was removed and the test went with it
test_resolve_returns_hermes_auth_store_source	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	its feature was removed and the test went with it
test_resolve_stdio_command_falls_back_to_hermes_node_bin	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	its feature was removed and the test went with it
test_returned_list_is_a_copy	absent	feat: rename upstream → xavani across entire codebase + fix	kept	verified present today at tests/agent/test_external_skills_dirs_cache.py:116
test_returns_configured_external_dir	absent	feat: rename upstream → xavani across entire codebase + fix	kept	verified present today at tests/agent/test_external_skills_dirs_cache.py:54
test_run_doctor_accepts_hermes_provider_ids_that_catalog_aliases	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	its feature was removed and the test went with it
test_run_job_no_agent_empty_output_is_silent	absent	feat: rename upstream → xavani across entire codebase + fix	kept	verified present today at tests/cron/test_cron_no_agent.py:218
test_run_job_no_agent_never_invokes_aiagent	absent	feat: rename upstream → xavani across entire codebase + fix	kept	verified present today at tests/cron/test_cron_no_agent.py:269
test_run_job_no_agent_script_failure_delivers_error	absent	feat: rename upstream → xavani across entire codebase + fix	kept	verified present today at tests/cron/test_cron_no_agent.py:251
test_run_job_no_agent_success_returns_script_stdout	absent	feat: rename upstream → xavani across entire codebase + fix	kept	verified present today at tests/cron/test_cron_no_agent.py:200
test_run_job_no_agent_wake_gate_is_silent	absent	feat: rename upstream → xavani across entire codebase + fix	kept	verified present today at tests/cron/test_cron_no_agent.py:235
test_run_job_script_bash_extension_also_runs_via_bash	absent	feat: rename upstream → xavani across entire codebase + fix	kept	verified present today at tests/cron/test_cron_no_agent.py:306
test_run_job_script_path_traversal_still_blocked	absent	feat: rename upstream → xavani across entire codebase + fix	kept	verified present today at tests/cron/test_cron_no_agent.py:329
test_run_job_script_python_still_runs_via_python	absent	feat: rename upstream → xavani across entire codebase + fix	kept	verified present today at tests/cron/test_cron_no_agent.py:317
test_run_job_script_shell_script_runs_via_bash	absent	feat: rename upstream → xavani across entire codebase + fix	kept	verified present today at tests/cron/test_cron_no_agent.py:293
test_runtime_refresh_uses_newer_shared_token_before_local_stale_token	absent	feat: rebrand + institutional hardening + mandatory research	dropped on purpose	its feature was removed and the test went with it
test_save_conversation_empty_history_does_nothing	absent	feat: rename upstream → xavani across entire codebase + fix	kept	verified present today at tests/cli/test_save_conversation_location.py:125
test_save_conversation_writes_under_hermes_home	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	its feature was removed and the test went with it
test_save_platform_tools_does_not_preserve_hermes_telegram	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	its feature was removed and the test went with it
test_scratch_workspace_created_under_hermes_home	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	its feature was removed and the test went with it
test_seed_from_singletons_respects_hermes_pkce_suppression	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	its feature was removed and the test went with it
test_send_uses_reply_fallback_for_hermes_dm_topics	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	its feature was removed and the test went with it
test_server_forwards_chat_completions	absent	feat: rebrand + institutional hardening + mandatory research	dropped on purpose	its feature was removed and the test went with it
test_server_health_endpoint	absent	feat: rebrand + institutional hardening + mandatory research	dropped on purpose	its feature was removed and the test went with it
test_server_rejects_disallowed_path	absent	feat: rebrand + institutional hardening + mandatory research	dropped on purpose	its feature was removed and the test went with it
test_server_retries_once_with_adapter_retry_credential_on_401	absent	feat: rebrand + institutional hardening + mandatory research	dropped on purpose	its feature was removed and the test went with it
test_server_returns_401_when_adapter_fails	absent	feat: rebrand + institutional hardening + mandatory research	dropped on purpose	its feature was removed and the test went with it
test_server_streams_sse	absent	feat: rebrand + institutional hardening + mandatory research	dropped on purpose	its feature was removed and the test went with it
test_server_strips_client_auth_header	absent	feat: rebrand + institutional hardening + mandatory research	dropped on purpose	its feature was removed and the test went with it
test_service_path_includes_hermes_home_node_modules	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	its feature was removed and the test went with it
test_setup_hermes_script_has_termux_path	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	its feature was removed and the test went with it
test_setup_hermes_script_is_valid_shell	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	its feature was removed and the test went with it
test_shared_store_honors_env_override	absent	feat: rebrand + institutional hardening + mandatory research	dropped on purpose	its feature was removed and the test went with it
test_shared_store_read_malformed_returns_none	absent	feat: rebrand + institutional hardening + mandatory research	dropped on purpose	its feature was removed and the test went with it
test_shared_store_read_missing_required_fields_returns_none	absent	feat: rebrand + institutional hardening + mandatory research	dropped on purpose	its feature was removed and the test went with it
test_shared_store_read_missing_returns_none	absent	feat: rebrand + institutional hardening + mandatory research	dropped on purpose	its feature was removed and the test went with it
test_shared_store_seat_belt_refuses_real_home_under_pytest	absent	feat: rebrand + institutional hardening + mandatory research	dropped on purpose	its feature was removed and the test went with it
test_shared_store_survives_across_profile_switch	absent	feat: rebrand + institutional hardening + mandatory research	dropped on purpose	its feature was removed and the test went with it
test_shared_store_write_and_read_roundtrip	absent	feat: rebrand + institutional hardening + mandatory research	dropped on purpose	its feature was removed and the test went with it
test_shared_store_write_skips_when_refresh_token_missing	absent	feat: rebrand + institutional hardening + mandatory research	dropped on purpose	its feature was removed and the test went with it
test_subprocess_killall_hermes_blocked	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	its feature was removed and the test went with it
test_subprocess_pkill_hermes_blocked	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	its feature was removed and the test went with it
test_subprocess_pkill_hermes_gateway_blocked	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	its feature was removed and the test went with it
test_terminal_refresh_failure_quarantines_tokens	absent	feat: rebrand + institutional hardening + mandatory research	dropped on purpose	its feature was removed and the test went with it
test_try_import_shared_persists_rotated_token_when_mint_fails	absent	feat: rebrand + institutional hardening + mandatory research	dropped on purpose	its feature was removed and the test went with it
test_try_import_shared_rehydrates_on_success	absent	feat: rebrand + institutional hardening + mandatory research	dropped on purpose	its feature was removed and the test went with it
test_try_import_shared_returns_none_on_refresh_failure	absent	feat: rebrand + institutional hardening + mandatory research	dropped on purpose	its feature was removed and the test went with it
test_try_import_shared_returns_none_when_store_missing	absent	feat: rebrand + institutional hardening + mandatory research	dropped on purpose	its feature was removed and the test went with it
test_update_job_roundtrips_no_agent_flag	absent	feat: rename upstream → xavani across entire codebase + fix	kept	verified present today at tests/cron/test_cron_no_agent.py:85
test_xai_adapter_authenticated_with_pool_entry	absent	feat: rebrand + institutional hardening + mandatory research	dropped on purpose	its feature was removed and the test went with it
test_xai_adapter_get_credential_defaults_base_url	absent	feat: rebrand + institutional hardening + mandatory research	dropped on purpose	its feature was removed and the test went with it
test_xai_adapter_get_credential_uses_oauth_pool	absent	feat: rebrand + institutional hardening + mandatory research	dropped on purpose	its feature was removed and the test went with it
test_xai_adapter_metadata	absent	feat: rebrand + institutional hardening + mandatory research	dropped on purpose	its feature was removed and the test went with it
test_xai_adapter_not_authenticated_when_no_pool_entry	absent	feat: rebrand + institutional hardening + mandatory research	dropped on purpose	its feature was removed and the test went with it
test_xai_adapter_retry_refreshes_current_pool_entry	absent	feat: rebrand + institutional hardening + mandatory research	dropped on purpose	its feature was removed and the test went with it
test_xai_oauth_authorize_url_includes_referrer_hermes_agent	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	its feature was removed and the test went with it
test_xavani_client_tag_format	absent	feat: rebrand + institutional hardening + mandatory research	dropped on purpose	its feature was removed and the test went with it
test_xavani_client_tag_includes_current_version	absent	feat: rebrand + institutional hardening + mandatory research	dropped on purpose	its feature was removed and the test went with it
unified_search	present	feat: security hardening, global CLI, subagent personas, res	kept	used today, defined at tools/skills_hub.py:811 (20 references in the tree)
uninstall_skill	present	feat: security hardening, global CLI, subagent personas, res	kept	used today, defined at tools/skills_hub.py:859 (7 references in the tree)
update_hermes	absent	feat: rename upstream → xavani across entire codebase + fix	dropped on purpose	legacy vendor identifier replaced at the de-brand sweep; renamed to update_xavani at xavani_cli/web_server.py:878
validate_path	present	feat: rebrand + institutional hardening + mandatory research	kept	used today, defined at gateway/security.py:103 (61 references in the tree)
worker_loop	absent	feat: rename upstream → xavani across entire codebase + fix	kept	verified present today at tests/stress/test_concurrency.py:41
worker_loop	absent	feat: rename upstream → xavani across entire codebase + fix	kept	verified present today at tests/stress/test_concurrency_mixed.py:37
worker_loop	absent	feat: rename upstream → xavani across entire codebase + fix	kept	verified present today at tests/stress/test_concurrency_reclaim_race.py:45
xavani_client_tag	absent	feat: rebrand + institutional hardening + mandatory research	dropped on purpose	the portal provider was removed deliberately; agent/portal_tags.py is now a no-op stub kept only for import compatibility
#			
# summary			
# rows: 513			
# kept: 146 (state=present in the input: 80; re-verified survivors of a false absent: 66)			
# dropped on purpose: 362			
# must-restore rows: 5			
#   SkillSource, XavaniIndexSource, TypingTicketCache, load_weixin_account,			
#   save_weixin_account			
# split of the dropped rows by reason:			
#   tests whose feature went: 179			
#   legacy vendor identifiers: 106			
#   docs and fixtures: 17			
#   local helpers: 59			
#   stated removals outside those rules: 1			
#			
