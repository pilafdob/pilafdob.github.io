#!/usr/bin/env python3
"""Update the Ricewash Substack posts block in site/index.html from RSS."""

from __future__ import annotations

import argparse
from email.utils import parsedate_to_datetime
import html
from pathlib import Path
import re
import sys
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET

START_MARKER = "<!-- SUBSTACK_POSTS_START -->"
END_MARKER = "<!-- SUBSTACK_POSTS_END -->"
DEFAULT_FEED_URL = "https://ricewash.substack.com/feed"
DEFAULT_HTML_PATH = Path("site/index.html")
USER_AGENT = "pilafdob.github.io-feed-sync/1.0 (+https://pilafdob.github.io/)"
TAG_RE = re.compile(r"<[^>]+>")
WS_RE = re.compile(r"\s+")


def collapse_ws(text: str) -> str:
    return WS_RE.sub(" ", text).strip()


def clean_description(raw: str, max_len: int = 200) -> str:
    unescaped = html.unescape(raw)
    stripped = TAG_RE.sub(" ", unescaped)
    text = collapse_ws(stripped)
    if len(text) <= max_len:
        return text
    truncated = text[: max_len - 1].rsplit(" ", 1)[0].rstrip(" ,;:-")
    if not truncated:
        truncated = text[: max_len - 1]
    return f"{truncated}\u2026"


def format_date(raw: str | None) -> tuple[str, str] | None:
    if not raw:
        return None
    try:
        dt = parsedate_to_datetime(raw.strip())
    except (TypeError, ValueError, IndexError):
        return None
    return dt.strftime("%Y-%m-%d"), f"{dt.day} {dt.strftime('%b %Y')}"


def parse_feed(xml_bytes: bytes, limit: int) -> list[dict[str, str | None]]:
    root = ET.fromstring(xml_bytes)
    channel = root.find("channel")
    if channel is None:
        raise ValueError("RSS feed is missing <channel>")

    posts: list[dict[str, str | None]] = []
    for item in channel.findall("item"):
        title = collapse_ws(item.findtext("title") or "")
        link = (item.findtext("link") or "").strip()
        if not title or not link.startswith(("http://", "https://")):
            continue

        date_info = format_date(item.findtext("pubDate"))
        description = clean_description(item.findtext("description") or "")

        posts.append(
            {
                "title": title,
                "link": link,
                "iso_date": date_info[0] if date_info else None,
                "display_date": date_info[1] if date_info else None,
                "description": description or None,
            }
        )
        if len(posts) >= limit:
            break

    return posts


def render_posts(posts: list[dict[str, str | None]]) -> str:
    blocks: list[str] = []
    for post in posts:
        title = html.escape(post["title"] or "", quote=True)
        link = html.escape(post["link"] or "", quote=True)
        lines = ['      <li class="post">']
        if post["iso_date"] and post["display_date"]:
            iso_date = html.escape(post["iso_date"], quote=True)
            display_date = html.escape(post["display_date"], quote=True)
            lines.append(f'        <time class="post-date" datetime="{iso_date}">{display_date}</time>')
        lines.append('        <div class="post-body">')
        lines.append(f'          <h3 class="post-title"><a href="{link}">{title}</a></h3>')
        if post["description"]:
            desc = html.escape(post["description"], quote=True)
            lines.append(f"          <p>{desc}</p>")
        lines.append("        </div>")
        lines.append("      </li>")
        blocks.append("\n".join(lines))
    return "\n".join(blocks)


def load_feed(feed_url: str, input_path: Path | None) -> bytes:
    if input_path is not None:
        return input_path.read_bytes()
    req = urllib.request.Request(feed_url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=15) as resp:
        return resp.read()


def update_html(html_path: Path, rendered_posts: str) -> bool:
    content = html_path.read_text(encoding="utf-8")
    start_idx = content.find(START_MARKER)
    end_idx = content.find(END_MARKER)
    if start_idx == -1 or end_idx == -1 or end_idx < start_idx:
        raise ValueError(f"Could not find {START_MARKER} ... {END_MARKER} in {html_path}")

    line_end = start_idx + len(START_MARKER)
    indent_start = content.rfind("\n", 0, end_idx) + 1
    end_indent = content[indent_start:end_idx]

    updated = f"{content[:line_end]}\n{rendered_posts}\n{end_indent}{content[end_idx:]}"
    if updated == content:
        return False
    html_path.write_text(updated, encoding="utf-8")
    return True


def main() -> int:
    parser = argparse.ArgumentParser(description="Sync Ricewash Substack RSS posts into site/index.html.")
    parser.add_argument("--feed-url", default=DEFAULT_FEED_URL, help="Substack RSS feed URL")
    parser.add_argument("--input", type=Path, default=None, help="Read RSS XML from a local file instead of fetching")
    parser.add_argument("--html", type=Path, default=DEFAULT_HTML_PATH, help="HTML file containing markers")
    parser.add_argument("--limit", type=int, default=5, help="Maximum number of posts to render")
    parser.add_argument(
        "--allow-fetch-failure",
        action="store_true",
        help="Warn and exit 0 without modifying HTML if fetching or parsing the feed fails",
    )
    args = parser.parse_args()

    try:
        xml_bytes = load_feed(args.feed_url, args.input)
        posts = parse_feed(xml_bytes, args.limit)
    except (OSError, urllib.error.URLError, ET.ParseError, ValueError) as exc:
        if args.allow_fetch_failure:
            print(f"warning: failed to refresh Substack posts: {exc}", file=sys.stderr)
            return 0
        print(f"error: failed to refresh Substack posts: {exc}", file=sys.stderr)
        return 1

    if not posts:
        print("warning: no valid posts found in feed; leaving HTML unchanged", file=sys.stderr)
        return 0

    rendered = render_posts(posts)
    changed = update_html(args.html, rendered)
    status = "updated" if changed else "unchanged"
    print(f"{args.html}: {status} ({len(posts)} post(s))")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
