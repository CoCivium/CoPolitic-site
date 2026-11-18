#!/usr/bin/env python3
"""W03: research pages are reachable, labelled, script-free and honest about citations."""
import json, re, unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PAGES = sorted((ROOT / "research").glob("*/index.html"))
CIT = json.loads((ROOT / "research" / "citations.json").read_text(encoding="utf-8"))


def read(p): return p.read_text(encoding="utf-8")


class W03(unittest.TestCase):
    def test_three_pages(self):
        self.assertEqual([p.parent.name for p in PAGES],
                         ["beyond-legacy-ai-governance", "coscendence-synthetic-motives", "reading-room"])

    def test_home_links_to_reading_room(self):
        self.assertIn('href="research/reading-room/"', read(ROOT / "index.html"))

    def test_every_page_links_home(self):
        for p in PAGES:
            with self.subTest(page=p.parent.name):
                self.assertIn('href="../../"', read(p))

    def test_home_link_inside_main(self):
        # Found in 320px render: a nav placed before <main> escaped the page padding.
        for p in PAGES:
            s = read(p)
            with self.subTest(page=p.parent.name):
                i = s.index('href="../../"')
                self.assertGreater(i, s.index("<main"))
                self.assertLess(i, s.index("</main>"))

    def test_relative_links_resolve(self):
        for p in PAGES:
            for h in re.findall(r'href="(\.\./[^"#]*)"', read(p)):
                with self.subTest(page=p.parent.name, href=h):
                    target = (p.parent / h).resolve()
                    self.assertTrue((target / "index.html").exists() or target.is_file(), h)

    def test_no_script_form_or_handlers(self):
        for p in PAGES:
            s = read(p).lower()
            with self.subTest(page=p.parent.name):
                for bad in ("<script", "<form", "<iframe", " onclick=", " onload="):
                    self.assertNotIn(bad, s)

    def test_noindex_kept(self):
        for p in PAGES:
            self.assertIn('content="noindex,nofollow"', read(p))

    def test_mythos_page_carries_status_label(self):
        s = read(ROOT / "research" / "coscendence-synthetic-motives" / "index.html")
        self.assertIn('class="status-label"', s)
        self.assertIn("not established phenomena", s)

    def test_every_external_citation_is_in_manifest_with_status(self):
        listed = {c["href"]: c["status"] for c in CIT["citations"]}
        s = read(ROOT / "research" / "coscendence-synthetic-motives" / "index.html")
        for h in re.findall(r'href="(https?://[^"]+)"', s):
            with self.subTest(href=h):
                self.assertIn(h, listed)
                self.assertIn(listed[h], ("VERIFIED", "UNVERIFIED"))

    def test_unverified_citations_are_visibly_marked(self):
        s = read(ROOT / "research" / "coscendence-synthetic-motives" / "index.html")
        for c in CIT["citations"]:
            if c["status"] == "UNVERIFIED":
                with self.subTest(href=c["href"]):
                    i = s.index('href="%s"' % c["href"])
                    end = s.index("</a>", i) + len("</a>")
                    # The marker must follow this citation's own anchor directly.
                    self.assertTrue(s[end:end + 40].lstrip().startswith('<small class="cite-unverified">'))


if __name__ == "__main__":
    unittest.main()
