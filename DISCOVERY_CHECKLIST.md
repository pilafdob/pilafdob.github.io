# Search Indexing & AI Discovery Checklist

Run through these owner steps after reviewing and committing the local changes.

## 1. Push repositories & enable GitHub Pages

1. **Create and push the root hub repo** `pilafdob/pilafdob.github.io`:
   ```sh
   cd ~/coding/pilafdob.github.io
   git add .
   git commit -m "Add pilafdob.github.io root hub, robots.txt and sitemap index"
   gh repo create pilafdob/pilafdob.github.io --public --source=. --remote=origin --push
   ```
   Then set **Settings → Pages → Source** to **GitHub Actions**.

2. **Push the updated project repos**:
   - `~/coding/OWLA Butler` (branch `main` — auto-deploys Pages)
   - `~/coding/kurbel` (branch `main` — set **Settings → Pages → Source** to **GitHub Actions** if not already set)
   - `~/coding/Safari for Claude Bridge` (`pilafdob/cablespan`, branch `main` — set **Settings → Pages → Source** to **GitHub Actions** if not already set)
   - `~/coding/Pinup` — currently on branch `docs/privacy-notice`; merge into `main` when ready
   - `~/coding/apple-calendar-reminders` (branch `main`)

## 2. Google Search Console

1. Open [Google Search Console](https://search.google.com/search-console).
2. Add a **URL prefix** property for `https://pilafdob.github.io/` (this covers the hub and all `/repo/` subpaths under one property).
3. Verify using either the HTML verification file (put it inside `site/` in `pilafdob.github.io` and push) or the `<meta name="google-site-verification" ...>` tag in `site/index.html`.
4. Go to **Sitemaps** and submit:
   - `https://pilafdob.github.io/sitemap.xml`
5. Go to **URL Inspection** and click **Request Indexing** for each canonical page:
   - `https://pilafdob.github.io/`
   - `https://pilafdob.github.io/owla-butler/`
   - `https://pilafdob.github.io/kurbel/`
   - `https://pilafdob.github.io/cablespan/`

## 3. Bing Webmaster Tools & IndexNow (feeds ChatGPT Search & Copilot)

1. Open [Bing Webmaster Tools](https://www.bing.com/webmasters) and click **Import from Google Search Console** to verify `https://pilafdob.github.io/` and import the sitemap.
2. Generate an IndexNow key in Bing Webmaster Tools, save it as `site/<KEY>.txt` in `pilafdob.github.io` (containing only `<KEY>`), commit and push.
3. Optionally submit updated URLs via IndexNow whenever a site changes (either manually with `curl` or via a GitHub Action using `bojieyang/indexnow-action` and an `INDEXNOW_KEY` repo secret).

## 4. GitHub repository metadata & profile README

Set concise descriptions, homepage URLs, and discoverable topics on every public repository:

```sh
gh repo edit pilafdob/owla-butler \
  --homepage "https://pilafdob.github.io/owla-butler/" \
  --add-topic obsidian,obsidian-plugin,ai-assistant,claude-code,codex,gemini,opencode,hermes,mcp

gh repo edit pilafdob/kurbel \
  --homepage "https://pilafdob.github.io/kurbel/" \
  --add-topic macos,swift,mcp,model-context-protocol,claude-code,final-cut-pro,motion,pixelmator-pro,logic-pro,blender

gh repo edit pilafdob/cablespan \
  --homepage "https://pilafdob.github.io/cablespan/" \
  --add-topic macos,swift,safari-extension,mcp,model-context-protocol,claude-code,codex,chatgpt,browser-automation

gh repo edit pilafdob/apple-calendar-reminders \
  --homepage "https://pilafdob.github.io/" \
  --add-topic macos,swift,eventkit,apple-calendar,apple-reminders,mcp,model-context-protocol,claude-code,claude-code-plugin

gh repo edit pilafdob/Pinup \
  --homepage "https://pilafdob.github.io/" \
  --add-topic obsidian,obsidian-plugin,file-explorer,productivity,typescript

gh repo edit pilafdob/Nicons \
  --homepage "https://pilafdob.github.io/" \
  --add-topic obsidian,obsidian-plugin,icons,phosphor-icons

gh repo edit pilafdob/folderandgraphs-plus \
  --homepage "https://pilafdob.github.io/" \
  --add-topic obsidian,obsidian-plugin,graph-view,folder2graph
```

Create a `pilafdob/pilafdob` profile repo with a `README.md` listing all 7 projects and linking to `https://pilafdob.github.io/` and each project site/repo.

## 5. High-authority ecosystem directories (strongest signal for AI answers)

### MCP servers (`kurbel`, `cablespan`, `apple-calendar-reminders`)
- **Official MCP Registry** (`registry.modelcontextprotocol.io`): add a `server.json` manifest, install `brew install modelcontextprotocol/tap/mcp-publisher`, run `mcp-publisher login`, `mcp-publisher validate`, and `mcp-publisher publish`. Downstream directories sync from here.
- **Glama** (`glama.ai`): claim each server via GitHub and verify the README configuration snippet renders cleanly.
- **Smithery** (`smithery.ai`): claim/publish listings so they are not unverified stubs.
- **PulseMCP** (`pulsemcp.com`): ensure READMEs include clear `mcpServers` JSON configs and the `model-context-protocol` topic.

### Claude Code plugins (`apple-calendar-reminders`, `kurbel`, `cablespan`)
- Validate locally with `claude plugin validate ./<plugin-folder>`.
- Submit to Anthropic's official directory at `https://claude.ai/directory/manage`.
- Submit pull requests to curated lists such as `hesreallyhim/awesome-claude-code` and `ccplugins/awesome-claude-code-plugins`.

### Obsidian plugins (`OWLA Butler`, `Pinup`, `Nicons`, `folderandgraphs-plus`)
- Verify each plugin's Obsidian Community Plugins entry links to its canonical repository/website.

## 6. Post-deploy live verification

```sh
for url in \
  https://pilafdob.github.io/ \
  https://pilafdob.github.io/robots.txt \
  https://pilafdob.github.io/sitemap.xml \
  https://pilafdob.github.io/sitemap-hub.xml \
  https://pilafdob.github.io/llms.txt \
  https://pilafdob.github.io/owla-butler/ \
  https://pilafdob.github.io/owla-butler/sitemap.xml \
  https://pilafdob.github.io/kurbel/ \
  https://pilafdob.github.io/kurbel/sitemap.xml \
  https://pilafdob.github.io/cablespan/ \
  https://pilafdob.github.io/cablespan/sitemap.xml; do
  echo "=== $url ==="
  curl -sSI "$url" | grep -iE '^(HTTP/|content-type:)'
done
```

- Test each landing page in [Google Rich Results Test](https://search.google.com/test/rich-results) and [Schema Markup Validator](https://validator.schema.org/).
- After 3–14 days, re-check `site:pilafdob.github.io` in Google and test problem-oriented queries in Google Search and Gemini (note: `Google-Extended` is disallowed on `pilafdob.github.io` by design, while `Googlebot` keeps all sites eligible for Google Search, AI Overviews and AI Mode).
