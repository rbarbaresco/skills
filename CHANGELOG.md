# Changelog

## 0.10.0

- Add `pr-retro` (user-invoked): reports your PRs for a period (the last 10 days by default; `--days`, `--since`/`--until`) as one fixed table: opened, merged, closed without merging, still in draft and reverts merged, with opened and merged per working day. The per-day rate uses Mon–Fri by default (`--week 6` or `7` to change it) and the table says which. `--org` or `--repo` (not both: GitHub search would OR them) and `--author` narrow it; an end date after today is cut to today. A bundled stdlib Python script fills `assets/table.md` from GitHub search counts through `gh`, so the same period gives the same numbers; add a row by editing the template.

## 0.9.0

- Add `tutor` (model-invoked): answers questions about one set of docs (a URL or a local folder) in a few sentences, linking the page behind each answer, and says when something is a documented limitation or not in the docs instead of guessing. Keeps a page index per docs source in the plugin's data folder (`${CLAUDE_PLUGIN_DATA}/tutor/<slug>/index.md`; `~/.tutor/` outside Claude Code), never in the working folder: the site's `llms.txt` (under a source line) when it lists pages, otherwise one built from the table of contents or sitemap in the same `- [title](url)` format. It downloads web pages to a temporary file (local files are grepped in place) and greps them rather than reading them whole, so it fits small context windows.

## 0.8.0

- `stations` now does three things and never touches `~/.claude` or any other station: **create** a station from one question (its name; the root defaults to `~/<name>`), **edit** one (add or remove a root; rename one that has no plugins or hooks installed), or **delete** one (after showing what's in it). `claude-stations.sh` and the rc file get a `.bak` copy before each edit. **Removed:** the survey, adopting existing setups, the plan table, the re-check, the list of repos still on `CLAUDE.md`, and the per-run backup with `restore.sh`. Backup folders from earlier runs still restore with the `restore.sh` inside them. The `claude()` switch now accepts a root written with a trailing `/`; to get that in an existing `~/.config/claude-stations.sh`, add `root=${root%/}` after `[ -n "$root" ] || continue` in its `claude()` function (don't copy the template over it: the file also holds your station map).

## 0.7.0

- `stations`: the first prompt adds a third choice, **new station**, next to scratch and existing/re-check. It asks for a name, root folder and purpose, then creates `~/.claude-<name>` with a `settings.json` holding only the `instructionFiles` setting, the root `AGENTS.md` when missing, and the station's line in `~/.config/claude-stations.sh`. No survey, nothing else moved, backed up like every run.

## 0.6.0

- Add `uncomplicate` (user-invoked): rewrites a hard-to-follow document for its reader and delivers it as a standalone HTML page whose editing notes stay on screen and are left out of print. Reorganizes before polishing, writes for readers whose first language isn't the document's, keeps every fact and qualification, flags missing information in place instead of inventing it, and leaves already-clear documents mostly alone. A bundled stdlib Python checker allows only the tags the template uses, so it catches most unescaped markup (not ordinary element names like `<p>`), scripts and anything loaded from the network, plus broken internal links and skipped headings; print never cuts off code or tables.

## 0.5.0

- `warm-context`: packs always go to `./.warm-context/` in the working folder, never a parent folder's library (the skill now says so). **Removed:** `$WARM_CONTEXT_HOME` and the shared library; if you set it, packs now go to `./.warm-context/` instead.

## 0.4.0

- Add `job-scout` (user-invoked): ad-hoc engineering job search. Asks for the role and how strictly to match it, the region and work mode, and the kind of company instead of assuming them (as multiple-choice questions when the agent has a question tool, numbered options otherwise); collects postings from ATS boards, free board APIs and web search (a bundled stdlib Python script queries the APIs in parallel), checks each link is open, and reports in chat a ranked top 5 with the reasons for each, and the rest as one-line entries; search details and next steps on request. Links are written as bare URLs so the list can be pasted into other chats.

## 0.3.0

- Add `be-frank` (user-invoked): compares an idea against alternatives you name, with a sourced feature table, similarity percentages, risks and what to focus on. Asks for what and against instead of assuming them, and stops when the idea is too vague.

## 0.2.1

- `courtroom`: role prompts and detective briefs no longer assume a specific tool stack (Datadog, Sentry, Jira, Confluence, Slack) or company; examples made generic.

## 0.2.0

- Add `stations` (user-invoked): one Claude Code config folder per context (work, personal, ...), picked from the current folder by a `claude()` shell function, with its own tools and login. Backed up per run with a `restore.sh`.

## 0.1.0

- First release: `courtroom` (user-invoked) and `warm-context` (model-invoked). Warm-context packs live in `.warm-context/` in the project folder, wired up through `AGENTS.md`; `$WARM_CONTEXT_HOME` keeps a shared library.
