---
name: pr-retro
disable-model-invocation: true
description: Reports your pull-request numbers for a period in one fixed table — PRs opened, merged, closed without merging, still in draft, and reverts merged, with PRs per working day — so two periods can be compared side by side. Covers the last 10 days by default; takes a number of days, a start date, or a start and end date, a 5, 6 or 7-day working week, and optional org (company), repo and author filters. Use for "/pr-retro", "how many PRs did I open this month", "my PR stats since Nov 1", "PRs per day at acme over the last 30 days".
---

# pr-retro

The numbers come from a script, not from you, so the same period gives the same table on every run. Your job is to turn the request into the script's flags, run it, and show its output unchanged.

## Run

```
python3 -I ${CLAUDE_PLUGIN_ROOT}/skills/engineering/pr-retro/scripts/retro.py [flags]
```

| The user says | Flags |
|---|---|
| nothing (bare `/pr-retro`) | none: the last 10 days, today included |
| "last 30 days", `--days 30` | `--days 30` |
| "since Nov 1", `--since 2026-11-01` | `--since 2026-11-01` (until today) |
| "last month" (in December), "November", "from Nov 1 to Nov 30" | `--since 2026-11-01 --until 2026-11-30` |
| "30 days ending Nov 30" | `--days 30 --until 2026-11-30` |
| "count Saturdays too", "6-day week" | `--week 6` (`--week 7` for every day; default 5 = Mon–Fri) |
| "at acme", "for my company acme" | `--org acme` (repeatable) |
| "in owner/repo" | `--repo owner/repo` (repeatable; not with `--org`: GitHub search would OR them, so pass just `--repo`) |
| "for octocat" | `--author octocat` (default: the `gh` user) |

Turn relative dates ("last month", "this quarter") into explicit `--since`/`--until` dates, and say which dates you used. An end date after today is cut to today, so a period still running ("this month") is rated over the days so far. If a company name isn't obviously its GitHub org, ask for the org rather than guessing.

## Output

Paste the script's stdout as it is: header, table and footer. Don't recompute, round, reorder or add rows, and don't add notes the user didn't ask for, because the point is that two runs read the same way. The only line you add is the dates you chose, when you turned a relative period into dates.

If the script exits with an error (`gh` not logged in, unknown org or repo, a bad date, a period with no working days), show the error and stop. Don't fill a table by hand. The one exception is GitHub's rate limit (`HTTP 403` mentioning a rate limit, more likely when other searches run at the same time): wait a minute and run it once more.

## Adding a row

Rows live in `${CLAUDE_PLUGIN_ROOT}/skills/engineering/pr-retro/assets/table.md`, not in this file. `{{ <GitHub search qualifiers> }}` is a count and `{{/day <qualifiers> }}` is that count per working day; `{since}`, `{until}` and `{author}` (the resolved login) work inside them. The script adds `is:pr` and the org/repo filters to every query, and `author:<login>` unless the query sets its own `author:` or `-author:`. So a row for PRs you reviewed but didn't write is `{{ reviewed-by:{author} -author:{author} updated:{since}..{until} }}`. When the user asks for a new row, edit the template there.

GitHub search has no date for reviews, comments or approvals, so a row like that one counts PRs *active* in the period, not reviews *done* in it. Put that in the row's label.

An installed plugin's copy is replaced on every plugin update, so for a row that should last, say so and offer either a copy of the template passed with `--template <file>` or the change in the plugin's source repo. A row that needs the script itself changed can only go in the source repo.
