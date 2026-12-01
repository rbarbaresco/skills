# tutor

Ask questions about one set of docs and get short answers, each with a link to the page that backs it. When the docs say something can't be done, the tutor tells you it's a documented limitation; when the docs don't cover it, it says so instead of guessing.

**Type:** model-invoked. Claude uses it when you ask to be tutored on a tool's docs, or ask questions about docs you name. You can also run `/rbarbaresco-skills:tutor <docs URL or folder>` yourself.

## Usage

```
/rbarbaresco-skills:tutor https://docs.pytest.org/en/stable/
```

Then ask away: "how do I skip a test only on Windows?"

## The index

The first time you use a docs source, the tutor saves a list of its pages to `plugins/data/<plugin>/tutor/<slug>/index.md` under your Claude config folder (usually `~/.claude`), the plugin's own data folder. Every later session reuses it, from any project, and nothing is written to the folder you're working in. Because the data folder is outside your project, Claude Code asks permission the first time the tutor writes there. Uninstalling the plugin deletes the indexes; the tutor rebuilds them on the next use. In agents other than Claude Code, the indexes go to `~/.tutor/` instead.

- If the site publishes an [`llms.txt`](https://llmstxt.org/) that lists its pages, the tutor keeps that file unchanged under a source line.
- Otherwise it builds the list from the docs' table of contents or sitemap, in the same `- [title](url)` format, so every index reads the same.
- The first line records the source and date. The tutor rebuilds the index when you ask, or when it is more than 3 months old.

For a local folder, the index links each file by its absolute path.

The tutor searches the index and pages instead of reading them whole (each web page is downloaded to a temporary file, searched, then deleted), and prefers a page's Markdown version (`page.md`) when the site has one. That keeps each answer cheap enough for small context windows.

If you ask about a tool without giving a URL, the tutor uses its saved index for that tool, or asks you for the docs URL.
