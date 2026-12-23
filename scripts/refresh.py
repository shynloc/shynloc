"""Refresh only the marked blocks in both profile READMEs. Python 3.11+."""
import html
import json
import re
import subprocess
import sys
from datetime import date, datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
from pathlib import Path
from urllib.parse import quote
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
LOCAL = timezone(timedelta(hours=8))
NAMES = {"imagent-studio-public": "Imagent Studio", "hook-studio": "Hook Studio",
         "talking-head-studio": "Talking Head Studio", "acks-video-visionbuddy": "VisionBuddy",
         "ACKS-R2-SPACE": "ACKS R2 SPACE"}
QUERY = """
query($endCursor: String) {
  user(login: "shynloc") {
    repositories(first: 50, after: $endCursor, ownerAffiliations: [OWNER],
                 privacy: PUBLIC, isFork: false, orderBy: {field: NAME, direction: ASC}) {
      pageInfo {hasNextPage endCursor}
      nodes {name isArchived releases(first: 100, orderBy: {field: CREATED_AT, direction: DESC}) {
        nodes {tagName publishedAt isDraft isPrerelease}
      }}
    }
  }
}"""


def label(value):
    plain = " ".join(html.unescape(value).split())
    return re.sub(r"([\\\[\]*_`~|])", r"\\\1", html.escape(plain, quote=False))


def rows(items):
    newest = {}
    for moment, key, title, link in sorted(items, reverse=True):
        newest.setdefault(key, f"- `{moment.astimezone(LOCAL):%Y-%m-%d}`　[{label(title)}]({link})")
    if not newest:
        raise ValueError("No usable entries")
    return "\n".join(list(newest.values())[:3])


def releases(repos):
    items = []
    for repo in repos:
        name = repo["name"]
        if repo["isArchived"] or not re.fullmatch(r"[\w.-]+", name):
            continue
        for rel in repo["releases"]["nodes"]:
            if rel["isDraft"] or rel["isPrerelease"] or not rel["publishedAt"]:
                continue
            tag = rel["tagName"]
            url = f"https://github.com/shynloc/{name}/releases/tag/{quote(tag, safe='')}"
            title = f"{NAMES.get(name, name)} {tag}"
            items.append((datetime.fromisoformat(rel["publishedAt"]), name, title, url))
    return rows(items)


def github():
    data = subprocess.check_output(
        ["gh", "api", "graphql", "--paginate", "--slurp", "-f", "query=" + QUERY], timeout=90)
    pages = json.loads(data)
    if any(page.get("errors") for page in pages):
        raise ValueError("Incomplete GitHub response")
    return releases(repo for page in pages for repo in page["data"]["user"]["repositories"]["nodes"])


def writing(xml):
    if b'<!DOCTYPE' in xml.upper():
        raise ValueError("Unexpected document type")
    items = []
    for post in ET.fromstring(xml).findall("./channel/item"):
        title = post.findtext("title", "").strip()
        url = post.findtext("link", "").strip()
        if not title or not re.fullmatch(r"https://jintaoblog\.com/posts/[0-9]+\.html", url):
            continue
        published = parsedate_to_datetime(post.findtext("pubDate"))
        items.append((published, url, title, url))
    return rows(items)


def blog():
    return writing(subprocess.check_output([
        "curl", "-fsSL", "--proto", "=https", "--max-time", "20", "--retry", "2",
        "--max-filesize", "5242880", "https://jintaoblog.com/feed"], timeout=75))


def showcase(today):
    choices = json.loads((ROOT / "showcase.json").read_text(encoding="utf-8"))
    week = (today - date(2026, 12, 21)).days // 7
    entry = choices[week % len(choices)]
    for lang in ("zh", "en"):
        if not entry[lang].startswith("## ") or "<!--" in entry[lang]:
            raise ValueError("Invalid showcase")
        for src in re.findall('src="([^"]+)"', entry[lang]):
            if not (ROOT / src).is_file():
                raise ValueError("Missing artwork")
    return entry


def replace(doc, key, body):
    start, end = f"<!-- {key}:start -->", f"<!-- {key}:end -->"
    if doc.count(start) != 1 or doc.count(end) != 1 or doc.index(start) >= doc.index(end):
        raise ValueError(f"Broken markers for {key}")
    return doc[:doc.index(start)+len(start)] + "\n\n" + body + "\n\n" + doc[doc.index(end):]


def main():
    blocks = {"showcase": showcase(datetime.now(LOCAL).date())}
    failed = []
    for key, fetch in (("releases", github), ("writing", blog)):
        try:
            value = fetch()
            blocks[key] = {"zh": value, "en": value}
        except Exception as exc:
            failed.append(key)
            print(f"::warning::{key} unavailable ({type(exc).__name__}), preserving previous entries")
    files = {}
    for lang, name in (("zh", "README.md"), ("en", "README.en.md")):
        path = ROOT / name
        doc = path.read_text(encoding="utf-8")
        for key, data in blocks.items():
            doc = replace(doc, key, data[lang])
        files[path] = doc
    for path, doc in files.items():
        path.write_text(doc, encoding="utf-8")
    print("Refreshed " + ", ".join(blocks))
    return 2 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
