"""pr-retro: count pull requests for a period and fill the table template. Standard library only.

  retro.py [--days N | --since DATE [--until DATE]] [--week 5|6|7]
           [--author LOGIN] [--org NAME ...] [--repo OWNER/NAME ...] [--template FILE]

Each `{{ query }}` cell in the template becomes the number of PRs matching `query` plus the scope
(`is:pr`, orgs, repos, and `author:<login>` unless the query has its own `author:`/`-author:`);
a `{{/day query }}` cell becomes that number divided by the working days, rounded half up.
`{since}`, `{until}`, `{days}`, `{basis}`, `{author}` and `{scope}` are filled everywhere, queries included.
Counts come from GitHub's search API (`total_count`, exact). Dates are inclusive UTC days.
"""
import argparse, datetime as dt, re, subprocess, sys
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

TEMPLATE = Path(__file__).resolve().parent.parent / 'assets' / 'table.md'
BASIS = {5: 'business days (Mon–Fri)', 6: 'working days (Mon–Sat)', 7: 'days (Mon–Sun)'}
CELL = re.compile(r'\{\{(/day)?\s*(.*?)\s*\}\}')


def parse_args(argv):
    p = argparse.ArgumentParser(description='Count PRs for a period and fill the pr-retro table.')
    p.add_argument('--days', type=int, help='the last N calendar days, ending --until or today (default 10)')
    p.add_argument('--since', type=dt.date.fromisoformat, help='first day, YYYY-MM-DD')
    p.add_argument('--until', type=dt.date.fromisoformat, help='last day, YYYY-MM-DD (default today)')
    p.add_argument('--week', type=int, choices=(5, 6, 7), default=5,
                   help='working days per week for the per-day rate: 5 = Mon-Fri (default), 6 = Mon-Sat, 7 = all')
    p.add_argument('--author', default='@me', help='GitHub login whose PRs are counted (default: you)')
    p.add_argument('--org', action='append', default=[], help='only PRs in repos owned by this org or user; repeatable')
    p.add_argument('--repo', action='append', default=[], help='only PRs in this OWNER/NAME repo; repeatable; not with --org')
    p.add_argument('--template', type=Path, default=TEMPLATE)
    a = p.parse_args(argv)
    if a.days is not None and a.since:
        p.error('use --days or --since, not both')
    if a.org and a.repo:  # GitHub search ORs user: and repo:, so together they widen instead of narrowing
        p.error('use --org or --repo, not both (to narrow an org to one repo, pass just --repo)')
    if a.days is not None and a.days < 1:
        p.error('--days must be at least 1')
    return a, p


def period(a, today):
    until = a.until or today
    since = a.since or until - dt.timedelta(days=(a.days or 10) - 1)
    if since > today:
        raise ValueError(f'the period starts {since}, after today ({today})')
    if until < since:
        raise ValueError(f'--until {until} is before --since {since}')
    return since, min(until, today)  # days still to come would dilute the per-day rate


def working_days(since, until, week):
    return sum((since + dt.timedelta(d)).weekday() < week for d in range((until - since).days + 1))


OWN_AUTHOR = re.compile(r'(^|\s)-?author:')


def scope_label(a, author):
    where = ', '.join([f'org {o}' for o in a.org] + [f'repo {r}' for r in a.repo]) or 'all repos'
    return f'{author}, {where}'


def gh(*args):
    r = subprocess.run(['gh', 'api', *args], capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError(f'gh api {" ".join(args)} failed:\n{r.stderr.strip()}')
    return r.stdout.strip()


def gh_count(query):
    out = gh('-X', 'GET', 'search/issues', '-f', f'q={query}', '-q', '"\\(.total_count) \\(.incomplete_results)"')
    count, incomplete = out.split() if len(out.split()) == 2 else (None, None)
    if not (count or '').isdigit() or incomplete != 'false':
        raise RuntimeError(f'GitHub search gave no exact count for {query!r} (got {out!r}); run it again')
    return int(count)


def gh_login():
    return gh('user', '-q', '.login')


def render(template, a, today, count=gh_count, login=gh_login):
    since, until = period(a, today)
    days = working_days(since, until, a.week)
    if days == 0:
        raise ValueError(f'{since}..{until} has no {BASIS[a.week]}; per-day rates would divide by zero')
    author = login() if a.author == '@me' else a.author  # a pasted table must say whose PRs these are
    fill = {'since': since, 'until': until, 'days': days, 'basis': BASIS[a.week], 'author': author,
            'scope': scope_label(a, author)}
    for k, v in fill.items():
        template = template.replace('{' + k + '}', str(v))
    where = ' '.join(['is:pr'] + [f'user:{o}' for o in a.org] + [f'repo:{r}' for r in a.repo])
    cache = {}

    def cell(m):
        q = m.group(2) if OWN_AUTHOR.search(m.group(2)) else f'author:{author} {m.group(2)}'
        q = f'{where} {q}'
        if q not in cache:
            cache[q] = count(q)
        if not m.group(1):
            return str(cache[q])
        return str((Decimal(cache[q]) / days).quantize(Decimal('0.01'), ROUND_HALF_UP))

    return CELL.sub(cell, template)


def main(argv=None):
    sys.stdout.reconfigure(encoding='utf-8')  # the template's → and ÷ crash a cp1252 console
    a, p = parse_args(argv)
    try:
        print(render(a.template.read_text(encoding='utf-8'), a, dt.datetime.now(dt.timezone.utc).date()), end='')
    except ValueError as e:
        p.error(str(e))
    except RuntimeError as e:
        sys.exit(str(e))


if __name__ == '__main__':
    main()
