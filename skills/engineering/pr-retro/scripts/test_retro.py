"""Run: python3 -I -m unittest discover -s skills/engineering/pr-retro/scripts"""
import datetime as dt, subprocess, sys, unittest
from unittest import mock
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import retro

TODAY = dt.date(2026, 12, 10)  # a Thursday


def args(*argv):
    return retro.parse_args(list(argv))[0]


class Period(unittest.TestCase):
    def test_default_is_last_10_days_today_included(self):
        self.assertEqual(retro.period(args(), TODAY), (dt.date(2026, 12, 1), TODAY))

    def test_days(self):
        self.assertEqual(retro.period(args('--days', '30'), TODAY), (dt.date(2026, 11, 11), TODAY))

    def test_since_until(self):
        a = args('--since', '2026-11-01', '--until', '2026-11-30')
        self.assertEqual(retro.period(a, TODAY), (dt.date(2026, 11, 1), dt.date(2026, 11, 30)))
        self.assertEqual(retro.period(args('--since', '2026-11-01'), TODAY), (dt.date(2026, 11, 1), TODAY))
        a = args('--days', '30', '--until', '2026-11-30')
        self.assertEqual(retro.period(a, TODAY), (dt.date(2026, 11, 1), dt.date(2026, 11, 30)))

    def test_future_until_is_clamped_to_today(self):
        a = args('--since', '2026-12-01', '--until', '2026-12-31')
        self.assertEqual(retro.period(a, TODAY), (dt.date(2026, 12, 1), TODAY))

    def test_future_until_with_days_counts_back_from_until(self):
        a = args('--days', '30', '--until', '2026-12-31')
        self.assertEqual(retro.period(a, TODAY), (dt.date(2026, 12, 2), TODAY))

    def test_future_since(self):
        with self.assertRaisesRegex(ValueError, 'after today'):
            retro.period(args('--since', '2026-12-11'), TODAY)
        with self.assertRaisesRegex(ValueError, 'after today'):
            retro.period(args('--days', '5', '--until', '2027-01-01'), TODAY)

    def test_until_before_since(self):
        with self.assertRaises(ValueError):
            retro.period(args('--since', '2026-11-10', '--until', '2026-11-01'), TODAY)

    def test_bad_combinations_exit(self):
        for argv in (['--days', '5', '--since', '2026-11-01'], ['--days', '0'], ['--since', '11/01'], ['--week', '4'],
                     ['--org', 'a', '--repo', 'a/b']):
            with self.subTest(argv=argv), self.assertRaises(SystemExit):
                retro.parse_args(argv)


class WorkingDays(unittest.TestCase):
    # 2026-11-28 is a Saturday; the range Sat..Fri covers one full week.
    def test_week_lengths(self):
        sat, fri = dt.date(2026, 11, 28), dt.date(2026, 12, 4)
        self.assertEqual([retro.working_days(sat, fri, w) for w in (5, 6, 7)], [5, 6, 7])

    def test_weekend_only(self):
        sat, sun = dt.date(2026, 11, 28), dt.date(2026, 11, 29)
        self.assertEqual(retro.working_days(sat, sun, 5), 0)
        self.assertEqual(retro.working_days(sat, sun, 6), 1)


class Render(unittest.TestCase):
    T = '{scope} {since}..{until} {days} {basis}\n| {{ created:{since}..{until} }} | {{/day created:{since}..{until} }} |'

    def run_render(self, *argv, counts=7):
        seen = []

        def fake(q):
            seen.append(q)
            return counts
        return retro.render(self.T, args(*argv), TODAY, fake, lambda: 'me'), seen

    def test_fills_header_counts_and_rate_with_one_call(self):
        out, seen = self.run_render('--since', '2026-11-30', '--until', '2026-12-04')
        self.assertEqual(seen, ['is:pr author:me created:2026-11-30..2026-12-04'])
        self.assertEqual(out, 'me, all repos 2026-11-30..2026-12-04 5 business days (Mon–Fri)\n| 7 | 1.40 |')

    def test_rate_rounds_half_up(self):
        out, _ = self.run_render('--days', '8', '--week', '7', counts=45)  # 45 / 8 = 5.625
        self.assertTrue(out.endswith('| 45 | 5.63 |'))

    def test_row_with_its_own_author_keeps_it(self):
        seen = []
        t = '{{ reviewed-by:{author} -author:{author} }} {{ created:{since}..{until} }}'
        retro.render(t, args('--org', 'a'), TODAY, lambda q: seen.append(q) or 1, lambda: 'me')
        self.assertEqual(seen, ['is:pr user:a reviewed-by:me -author:me', 'is:pr user:a author:me created:2026-12-01..2026-12-10'])

    def test_scope_qualifiers(self):
        out, seen = self.run_render('--author', 'octocat', '--org', 'a', '--org', 'b')
        self.assertTrue(seen[0].startswith('is:pr user:a user:b author:octocat '))
        self.assertTrue(out.startswith('octocat, org a, org b '))
        out, seen = self.run_render('--repo', 'c/d', '--repo', 'e/f')
        self.assertTrue(seen[0].startswith('is:pr repo:c/d repo:e/f author:me '))
        self.assertTrue(out.startswith('me, repo c/d, repo e/f '))

    def test_no_working_days(self):
        with self.assertRaises(ValueError):
            self.run_render('--since', '2026-11-28', '--until', '2026-11-29')

    def test_gh_failure_propagates(self):
        def boom(q):
            raise RuntimeError('gh failed')
        with self.assertRaises(RuntimeError):
            retro.render(self.T, args(), TODAY, boom, lambda: 'me')

    def test_shipped_template_renders_fully(self):
        out = retro.render(retro.TEMPLATE.read_text(encoding='utf-8'), args(), TODAY, lambda q: 3, lambda: 'me')
        self.assertNotIn('{', out)
        self.assertIn('me, all repos, 2026-12-01 → 2026-12-10: 8 business days (Mon–Fri)', out)
        self.assertIn('| Opened | 3 | 0.38 |', out)


class Main(unittest.TestCase):
    def exit_code(self, argv, error=None):
        with mock.patch.object(retro, 'render', side_effect=error), mock.patch('sys.stderr'), mock.patch('sys.stdout'):
            with self.assertRaises(SystemExit) as cm:
                retro.main(argv)
        return cm.exception.code

    def test_exit_codes(self):
        self.assertEqual(self.exit_code(['--org', 'a', '--repo', 'a/b']), 2)  # bad flags
        self.assertEqual(self.exit_code([], ValueError('no working days')), 2)  # bad period
        self.assertEqual(self.exit_code([], RuntimeError('gh failed')), 'gh failed')  # gh error: message, exit 1


class Gh(unittest.TestCase):
    def fake_run(self, stdout, code=0):
        return mock.patch.object(retro.subprocess, 'run', return_value=subprocess.CompletedProcess([], code, stdout, 'boom'))

    def test_count_calls_search_with_get(self):
        with self.fake_run('50 false\n') as run:
            self.assertEqual(retro.gh_count('is:pr author:me'), 50)
        argv = run.call_args.args[0]
        self.assertEqual(argv[:5], ['gh', 'api', '-X', 'GET', 'search/issues'])
        self.assertIn('q=is:pr author:me', argv)

    def test_incomplete_or_garbled_results_fail(self):
        for out in ('50 true', '', 'null false'):
            with self.subTest(out=out), self.fake_run(out), self.assertRaises(RuntimeError):
                retro.gh_count('q')

    def test_gh_error_fails(self):
        with self.fake_run('', code=1), self.assertRaisesRegex(RuntimeError, 'boom'):
            retro.gh_count('q')


if __name__ == '__main__':
    unittest.main()
