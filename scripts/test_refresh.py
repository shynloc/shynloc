import json
import unittest
from datetime import date, timedelta
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import refresh


class ProfileTests(unittest.TestCase):
    def test_weekly_rotation(self):
        monday = date(2026, 12, 21)
        count = len(json.loads((refresh.ROOT / "showcase.json").read_text()))
        cycle = [refresh.showcase(monday + timedelta(weeks=i)) for i in range(count + 1)]
        self.assertEqual(cycle[0], refresh.showcase(monday + timedelta(days=6)))
        self.assertEqual(cycle[0], cycle[count])
        for lang in ("zh", "en"):
            self.assertEqual(len({row[lang] for row in cycle}), count)

    def test_latest_stable_per_project(self):
        def release(day, **flags):
            return dict({"isDraft": False, "isPrerelease": False, "tagName": f"v{day}",
                         "publishedAt": f"2026-03-0{day}T18:00:00Z"}, **flags)
        repo = {"name": "project", "isArchived": False, "releases": {"nodes": [
            release(1), release(3), release(4, isDraft=True), release(5, isPrerelease=True)]}}
        result = refresh.releases([repo, dict(repo, name="old", isArchived=True)])
        self.assertEqual(result, "- `2026-03-04`　[project v3](https://github.com/shynloc/project/releases/tag/v3)")

    def test_feed(self):
        item = """<item><title><![CDATA[<img> [test](url)]]></title>
            <link>https://jintaoblog.com/posts/99.html</link>
            <pubDate>Wed, 23 Dec 2026 11:37:31 +0000</pubDate></item>"""
        out = refresh.writing(("<rss><channel>" + item * 2 +
                               item.replace("jintaoblog.com", "example.org") + "</channel></rss>").encode())
        self.assertNotIn("example.org", out)
        self.assertIn(r"&lt;img&gt; \[test\]", out)
        self.assertEqual(out.count("99.html"), 1)
        with self.assertRaises(ValueError):
            refresh.writing(b"<rss/>")

    def test_failed_feed_keeps_old_section(self):
        with TemporaryDirectory() as folder:
            root = Path(folder)
            for file in ("README.md", "README.en.md"):
                (root / file).write_text((refresh.ROOT / file).read_text())
            before = (root / "README.md").read_text()
            with patch.object(refresh, "ROOT", root), patch.object(refresh, "github", return_value="new"), \
                    patch.object(refresh, "blog", side_effect=TimeoutError), \
                    patch.object(refresh, "showcase", return_value={"zh":"作品","en":"Work"}), \
                    patch("builtins.print"):
                self.assertEqual(refresh.main(), 2)
            after = (root / "README.md").read_text()
            self.assertEqual(before.split("<!-- writing:start -->")[1], after.split("<!-- writing:start -->")[1])
            self.assertIn("new", after)

    def test_markers(self):
        for name in ("README.md", "README.en.md"):
            doc = (refresh.ROOT / name).read_text()
            for key in ("showcase", "writing", "releases"):
                once = refresh.replace(doc, key, "test")
                self.assertEqual(once, refresh.replace(once, key, "test"))
                with self.assertRaises(ValueError):
                    refresh.replace(doc + doc, key, "test")
