# Bridge 0.4 candidate — handoff to Claude Code

GitHub: https://github.com/mohammed-saray/codex-desktop-bridge
Branch: develop/bridge-v0.4
Base/rollback: dfefc64b4bf429d7b40eb5710d03e5d0116a9c3b / backup/bridge-before-v0.4-2026-12-26
Google Drive: Not used.

## Codex implementation
- Added explicit Claude Code and Antigravity Remote advisor routes, with official docs and route-specific verification dates. No automatic launch, cost/entitlement inference, or model call.
- Python inventory: bounded plain-file reads, skipped links/reparse points, complete coverage for missing roots, valid bool-only configuration metadata, malformed tables handled without content leakage. No network or global changes.
- Added Python 3.11/3.13 offline matrix to Windows/Linux CI; added seven Python scenarios plus three advisor PowerShell assertions. Existing duplicate and privacy behavior preserved.

## Actual Dec 26 local results
- Regression failures reproduced before fixes (missing routes, wrong source date, malformed config, arbitrary enabled value, oversized file, missing coverage).
- Python 3.13: 6 passed / 1 skipped (OS denied creating symlinks), not 7 passes. Windows PowerShell 7.7: 16 Bridge tests, 13 workflow tests, 30 advisor checks, starter journey and Node workflow UI tests passed. These use fixtures and mocked CLI, not premium model services or live account entitlements.
- git diff --check passed. No remote access/price or live launches were tested.
- Verified vendor docs: https://code.claude.com/docs/en/overview and https://antigravity.google/docs/remote-agents/

## Review request
Review exact branch changes; focus on privacy boundary and config-shape handling, link/path checks on Windows and Linux, date provenance, any regressions, and no automatic model invocations. Add targeted tests for any defect. Improve concise bilingual documentation and carry version metadata to 0.4.0 candidate if appropriate; do not alter the MIT license or vendor notices, or publish/merge/tag. Preserve original flowchart behavior and permission gates. ASNA will run the verification suite and commit to the isolated branch. Report Arabic findings with actual evidence and limitations.
