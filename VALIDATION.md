# Preview validation

## 0.4.0-rc1 (candidate)

Static Claude Code review on 2026-12-26 of `inventory.py`, `Advisor.Common.ps1`,
`catalog/advisor.json`, their tests and docs; shell, Git and network were not used.
Follow-up fixes and new tests (frontmatter, bounds, `..`/ancestor links, exclusive
report creation, date literals) are **not yet executed**. Run before committing:
`python -B -m unittest discover -s tests -p test_inventory.py -v` (3.11 and 3.13),
`.\tests\Test-ToolAdvisor.ps1` on PowerShell 5.1 and 7, and `.\tests\Run-Tests.ps1`.

## Tool advisor 0.3.0

Local PowerShell 7.6.9: 27 advisor checks passed, including privacy-safe config
headers, exact-content duplicates, overlapping roots, unknown cost, budget,
expiration, private-processing restrictions, WhatIf, mocked launch destinations,
unique export files, and installer preservation/backups. No live programs or
model services were invoked. The standard Python skill validator was unavailable
because PyYAML was not installed; structural checks were used without installing it.

Legacy tests: 15 passed and one junction test skipped by the local environment;
13 workflow groups, the starter journey, and Node UI checks passed. CI runs the
new suite on both Windows PowerShell 5.1 and PowerShell 7; see the repository's
Actions for the final commit's result. Simulated skill scenarios are not model
evaluations or live entitlement checks. Local catalog and launch paths are limited
to documented routes and do not claim exhaustive plugin coverage.

## Primary project 0.2.0

The unified starter was tested locally on PowerShell 7.6.9 through its demo,
goal-brief/template preparation and plan generation. Tests confirm unique output
names, literal UTF-8 goals, private default tasks, unknown-account blocking,
corrupt-state preservation, explicit manual account save/decline/disable, and
backup of previous account settings. No real account is enabled by these tests.

The earlier workflow extension passed GitHub Windows checks on both PowerShell
7 and 5.1, including 16 legacy cases and 13 workflow groups plus the Node UI state
harness: [run 43342921118](https://github.com/mohammed-saray/codex-desktop-bridge/actions/runs/43342921118),
commit `de28a1e86c650476a27d0c6548768012b35fe371`.
The updated workflow additionally runs the complete starter journey on both
PowerShell versions. A passing run must be verified for the final published
commit; prior passing runs are not proof for later changes.

## AI workflow extension — 2026-11-13

Local Windows PowerShell 7.6.9: original regression suite passed 15 cases; one
junction test skipped because junction creation is not permitted. The 13 new
workflow test groups passed: unconfirmed and expired account rejection, manual
web access, private/local-only constraints, total budget and task allowances,
capability matching, balancing, blocked dependencies, malformed requests,
inert/UTF-8 HTML payloads, non-executing discovery, disabled examples and vendor
SHA-256 integrity. Node's dependency-free UI harness passed branch/join progress
transitions, undo descendants, blocked-step gating, cycle detection and rejection
of invalid or cross-plan progress imports. This is not a rendered-browser test.

A real read-only discovery returned three filename/display-name matches among
seven catalog tools. Some uninstall registry views/entries were unreadable;
discovery correctly reported a partial result. No real account was confirmed.
The demo is synthetic and did not invoke any application or AI. The new command
returns HTML/JSON; output files were explicitly saved for review.

Windows PowerShell 5.1 execution was rejected by local script execution policy;
no policy bypass or change was attempted. Both PowerShell versions are covered by
the updated GitHub workflow; report its run separately rather than inferring CI
success from these local results. Print/PDF, real model quality, account quotas,
screen capture and live third-party tool handoff are not validated by this suite.
The optional free local worker could not start (timeout); no cloud fallback was
used. All implementation review, integration and verification remained here.

Local environment: Windows, Codex CLI 0.154.0, PowerShell 7.6.9.

GitHub Windows CI passed all 16 tests with no skips on both PowerShell 7.6.9 and Windows PowerShell 5.1. Evidence: [run 43324915507](https://github.com/mohammed-saray/codex-desktop-bridge/actions/runs/43324915507), testing commit `0b5439940ead4a7a804d3a68cb95ea1e317955b1`.

The automated suite covers setup, idempotence, WhatIf, changed-file preservation, argument handling, launch modes, MCP registration boundaries, and missing CLI diagnostics. The junction integration test was skipped because the execution environment denied junction creation; the script contains a path check but that case is not locally verified. Launcher and MCP mutation tests use a mock CLI; a real Codex version probe and a dry launch plan were also run. No real MCP server registration or model task was started.

Windows PowerShell 5.1 execution was blocked by the machine's script execution policy. Compatibility is intended and separate Windows CI jobs are supplied, but 5.1 is not locally verified. Global ChatGPT skill installation and GitHub publication are not implied by project setup.

The skill creator's optional Python frontmatter validator could not run because PyYAML was unavailable in this environment. PowerShell runtime tests do not replace that validator.

Live Desktop Commander and computer-use operations need separate testing after the user selects and connects the tools. Keyboard approval currently uses Codex's own focused prompt; global keyboard shortcuts remain planned.

## Final candidate recheck (2026-12-26)
Claude Code reviewed and updated the inventory, docs and candidate version. ASNA then reproduced and fixed a partial-report edge case and kept the verified Antigravity dashboard URL. Windows Python 3.13: 18 scenarios, 14 passed and 4 skipped due to OS symlink creation permission. PowerShell 7.7: 16 system tests, 13 planner tests, 31 advisor checks, starter journey and Node UI test all passed. git diff --check passed. First-pass CI run 51848316902 succeeded on Windows PowerShell 5.1/7 and Python 3.11/3.13 for Windows and Ubuntu; final candidate CI must be checked independently. No live accounts, service quota, app launches or model invocation were tested. No policy bypass.
