# Changes

## 0.4.0-rc1 — candidate, unreleased

- Advisor catalog: explicit Claude Code and Antigravity (remote) routes with
  official-doc sources and per-route review dates (2026-12-26); older routes keep
  2026-11-13. Dates are read as literal text on every PowerShell version.
  Antigravity opens `https://antigravity.google/` (host of the reviewed docs).
  Routes only open a website on an explicit `Open`; no entitlement or quota claims.
- Python inventory: bounded reads, name/description/entry limits, boolean-only
  `enabled`, malformed TOML reports only an error type, `..` and linked paths
  (including ancestors) rejected, empty frontmatter keys no longer capture the
  next line, and reports are created exclusively (no overwrite through links).
- Python 3.11/3.13 offline tests in CI on Windows and Linux.
- No change to permissions, flowchart behavior, MIT license or vendor notices.

## 0.3.0 — 2026-11-13

- Bundled Plugin and Skill Advisor: task guidance, feature-level prerequisites,
  processing location, uncertain costs, user-confirmed access, and evidence dates.
- PowerShell-only Tools.ps1 entry point for metadata inventory, literal search,
  offline route suggestions, expiring confirmations, and private report export.
- Separately invoked allowlisted application/site opening with WhatIf support;
  no task execution, model calls, downloads, or private-file handoff.
- Project installer for both skills, preflight checks and preserved local backups.
- Existing planner/menu integration, Arabic/English guides and advisor regression
  coverage on Windows PowerShell 5.1 and PowerShell 7 in CI.
- Preserved legacy helpers, workflow planner, account allocation checks and vendors.

## 0.2.0 — 2026-11-13

The AI workflow planner becomes the primary project in the existing repository.

- One local starting menu and Windows launcher for discovery, manual account
  confirmation, goal-specific AI briefing, reviewed task planning and a demo.
- Offline numbered flowcharts with tool advice, dependencies, progress and PDF printing.
- Read-only discovery and manual capabilities, model, cost and allowance declarations.
- Unique local outputs and account-setting backups, with no automatic application
  execution, data transfer, model call, new payment or policy changes.
- Pinned Graphlib/Google assets, retained licenses and integrity checks.
- Original helpers and guides preserved; complete starter-journey tests added.

## 0.1.0

Original Codex workspace/session helpers, diagnostics and MCP registration support.
