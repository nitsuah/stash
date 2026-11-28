# DAILY-MODEL

The model-only part of [[DAILY]]. `agent/scripts/daily-run.mjs` already did everything deterministic (sync, logs, the note skeleton, indexes, commit, PR). You have Read, Write, Edit, Glob and Grep only: no shell, no git, no network. Do not run or reinvent any script.

Read `agent/reports/daily-handoff.json`. Do only what it lists, and edit only the files named here:

1. **Hub synthesis (DAILY step 2).** For each repo in `stale_hubs` first, then `changed_repos`: read that repo's changed files under `agent/repos/<repo>/` (see `mirror_diffs`; read the changed files, not the whole mirror) and refresh `agent/repos/<repo>.md` (`repos/`, plural). Update its `Reviewed:` date to the handoff `date`. **One hub at a time, write before you read the next:** read at most the 2 most relevant changed files per hub (the README or CHANGELOG diff first), write that hub, then move on. The first live run (2026-11-04) read files for 5 of 8 hubs, wrote none, and ran out of budget. Leave the `<!-- vault-links:start/end -->` block alone and add no wikilinks.
2. **Reflections** are templated by the script from counts; do nothing for them.
3. **Monday goals.** If `monday_goals.due`: read `monday_goals.last_week_file`'s `## Week Review` (Next week priorities, then Recurring issues). In `monday_goals.file`, replace the goals placeholder line with at most 3 `- [ ]` goals (keep any other Goals line), and add the review's top win to `## Last Week Review`.
4. **Saturday review.** If `saturday_review.due`: read only the `## Repo Activity` and `## Tasks` sections of `saturday_review.notes` plus `saturday_review.file`, then append (never rewrite earlier sections) a `## Week Review — Saturday <date>` section with the five bold lines: Coverage (N of 5 daily notes, missing dates), Wins (merged PRs or pushed commits with repo and PR number), Recurring issues (items on 2+ days), Goals check, Next week priorities (1-3).

**This repo is public.** Never write activity from a private repo (`agent/projects/scope.md`, Visibility column), or any local branch or worktree name, and do not read `agent/logs/` (it holds both). `daily-run.mjs` blocks the push only for private repo activity and for security branch or worktree names (`vuln/`, `secfix/`, and `worktree-*` names containing `codeql`, `vuln` or `secfix`); it does not catch other local names, so do not rely on it.

Skip any item that is false or absent. Never touch other files, logs or the handoff. Finish with one line listing the files you changed.
