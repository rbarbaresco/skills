# pr-retro

See how many pull requests you opened and merged over a period, and how many per working day, in a table that has the same rows every time, so this month sits next to last month without re-checking what each number means.

**Type:** user-invoked. Run `/rbarbaresco-skills:pr-retro` yourself; Claude never starts it on its own.

## Usage

```
/rbarbaresco-skills:pr-retro
/rbarbaresco-skills:pr-retro --days 30
/rbarbaresco-skills:pr-retro last month at acme, count Saturdays too
```

| You want | Say or pass |
|---|---|
| The last 10 days, today included | nothing |
| Another length | `--days 30` |
| From a date to today | `--since 2026-11-01` |
| A fixed range | `--since 2026-11-01 --until 2026-11-30`, or "last month" |
| Per day over Mon–Sat, or every day | `--week 6`, `--week 7` (default `5`, Mon–Fri) |
| One company's repos | `--org acme` (the GitHub org; repeatable) |
| One repo | `--repo owner/name` (repeatable; not together with `--org`) |
| Someone else's PRs | `--author octocat` (default: you, the `gh` user) |

Without `--org` or `--repo` it counts your PRs in every repo GitHub search can see. An end date after today is cut to today, so "this month" is rated over the days so far, and the header shows the dates used.

## What you get

```
**PRs by octocat, all repos, 2026-11-11 → 2026-12-10: 22 business days (Mon–Fri)**

| Metric | Count | Per day |
|---|---|---|
| Opened | 116 | 5.27 |
| Merged | 110 | 5.00 |
| Closed without merging | 7 | |
| Still in draft (opened in period, draft today) | 3 | |
| Reverts merged ("revert" in title) | 0 | |

Per day = count ÷ 22 business days (Mon–Fri); holidays count as working days. Dates are UTC.
```

Each row counts PRs whose event falls in the period: *Opened* by creation date, *Merged* by merge date (a PR opened earlier still counts), *Closed without merging* by close date.

## Adding a row

Rows live in [`assets/table.md`](assets/table.md). A cell `{{ <GitHub search qualifiers> }}` is a count, and `{{/day <qualifiers> }}` is that count per working day. `{since}`, `{until}` and `{author}` are filled in, also inside a query. The script adds `is:pr`, your `--org`/`--repo` filters and `author:<you>` to every query; a query with its own `author:` or `-author:` keeps it. For example, PRs you reviewed but didn't write:

```
| Reviewed, not authored (active in period) | {{ reviewed-by:{author} -author:{author} updated:{since}..{until} }} | |
```

The installed plugin's copy of the template is replaced on every update. To keep your own rows, copy the template and ask for `--template <your copy>`.

## Limitations

- **Holidays count as working days,** so PRs per day reads a little low in a holiday week.
- **"Reverts merged"** counts merged PRs with the word "revert" in the title: PRs that roll something back, not your PRs that someone else reverted. A title like "Revert-proof caching" counts too.
- **The draft row is as of today,** not as of the end of the period. GitHub search can't see a PR's past state.
- **GitHub search has no date for reviews or comments,** so a "reviewed" row counts PRs *active* in the period.
- **Needs `gh`, logged in.** Each distinct query is one search API call (30 a minute allowed); the default table makes 5, plus one call to look up your login.

## Files

| File | Purpose |
|---|---|
| [`SKILL.md`](SKILL.md) | How Claude turns your request into flags and shows the table |
| [`assets/table.md`](assets/table.md) | The rows: edit this to add one |
| [`scripts/retro.py`](scripts/retro.py) | Runs the searches and fills the template (Python standard library) |
| [`scripts/test_retro.py`](scripts/test_retro.py) | Unit tests: `python3 -I -m unittest discover -s scripts` |
