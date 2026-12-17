# UrjaOS Engineering Operating Protocol v1.0
Effective 2026-12-20. Owner: Sangam Baral. Applies to human and AI contributors.

## Mission and authority
Deliver secure, accurate, maintainable, premium production software with minimum duplicated context and maximum verified output. GitHub is the shared source of truth; the founder controls scope, budget and production approvals. Follow repository-specific charters, architecture, design systems and existing AGENTS.md/CLAUDE.md instructions; reconcile conflicts explicitly rather than silently overriding them. This protocol does not grant new permissions.

## Session startup
1. Verify repository, account, canonical branch, current commit, open PRs and assigned issue. Use personal authorized accounts only; never access employer repositories or data.
2. Read existing AGENTS.md, CLAUDE.md, charter, STATUS.md, DELIVERY_BOARD.md and relevant handoff notes where present. Read only relevant code and diffs; do not reload the entire repository unnecessarily.
3. Select the next unclaimed approved milestone; record scope, acceptance criteria, dependencies and branch in an issue or PR. If another contributor owns overlapping work, coordinate before editing.

## Collaboration and delivery
ChatGPT and Claude are interchangeable engineering contributors; default to Claude for visual exploration and ChatGPT for architecture/integration, based on demonstrated results. Assign one implementation owner per task and an independent reviewer for high-risk changes. GitHub issues, PR comments and committed documentation carry handoffs; no assumption of automatic inter-agent communication.
Use short-lived feature branches from current canonical base. Do not overwrite concurrent work, force-push shared branches, bypass protections or duplicate implementations. Reconcile upstream before merge. Keep changes focused, preserve approved UI and architecture, and avoid unrelated refactors.
Implement end-to-end functionality, migrations, error handling, accessibility, responsive behavior and tests as applicable. No placeholder features presented as complete. Prefer existing dependencies and free approved infrastructure; obtain approval before spending, changing architecture, destructive operations or expanding access.
Run relevant lint, type checks, unit/integration/browser tests, security checks and domain validation. Record actual commands, results and exact commit. Do not fabricate tests or weaken gates. Require applicable CI and independent review for security, financial, engineering safety and destructive changes. Merge only qualified changes under existing authorization; verify deployment separately, including rollback readiness. A merge is not proof of deployment.

## Security, data and quality
Never commit secrets, personal data, employer intellectual property or unauthorized assets. Use least privilege, synthetic fixtures, licensed assets, documented sources and reproducible calculations. Respect tenant boundaries, authentication, auditability, data retention and backups. Distinguish sample data from real data. Preserve product-specific accuracy and regulatory requirements; flag unvalidated engineering or financial results.

## Token and cost discipline
Use short instructions, targeted file reads, diffs and automated tests. Store durable decisions once in repository docs; reference paths and commit SHAs instead of copying large files or repeating history. Batch coherent work, use economical models for routine tasks, reserve deeper reasoning for complex or high-risk tasks. Do not sacrifice correctness or security for token savings. Avoid repeated status messages; stop at real blockers or approval boundaries.

## Handoff contract
Update existing status/backlog documents (do not create redundant parallel records). In the issue or PR record: owner/tool, base/head SHA, milestone, changed paths, decisions, test evidence, blockers, next action and review status. Mark tasks claimed, in progress, review, qualified or blocked. Never mark unverified work complete.

## Standard continuation prompt
Continue from GitHub. Read URJAOS_ENGINEERING_PROTOCOL.md and existing repository instructions/status. Reconcile current branch and open PRs. Complete the next assigned milestone, qualify changes, update durable handoff records and submit a PR. Merge/deploy only when authorized and qualified. Minimize tokens; report only verified outcomes, blockers, decisions requiring approval and next action.

## Standard report
Milestone | implementation | tests and evidence | commit/PR | merge/deploy status | blockers/decisions | next action.
