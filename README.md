# pilafdob.github.io

Root portfolio hub for Filip's (`@pilafdob`) public open-source projects on GitHub Pages.

- Static HTML and plain CSS in `site/` (no build step, no cookies, no analytics, no third-party requests).
- Serves the host-root `robots.txt` (allows search and AI retrieval bots, disallows AI model training crawlers), the sitemap index (`sitemap.xml`), and `llms.txt`.
- Deployed from `site/` via `.github/workflows/pages.yml`, which runs `scripts/update_substack.py` to refresh the Ricewash Substack posts from RSS on deploy and every 6 hours. In repository settings, set **Settings → Pages → Source** to **GitHub Actions**.

See [DISCOVERY_CHECKLIST.md](DISCOVERY_CHECKLIST.md) for search console verification, GitHub metadata commands, and ecosystem directory submissions.
