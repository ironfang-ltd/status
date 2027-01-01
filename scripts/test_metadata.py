"""Check the static document without fetching services or changing status data."""
from html.parser import HTMLParser
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]


class Head(HTMLParser):
    def __init__(self):
        super().__init__()
        self.canonicals = []
        self.entities = []
        self.json_ld = False

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "link" and attrs.get("rel") == "canonical":
            self.canonicals.append(attrs["href"])
        if tag == "script":
            self.json_ld = attrs.get("type") == "application/ld+json"

    def handle_data(self, data):
        if self.json_ld:
            self.entities.append(json.loads(data))

    def handle_endtag(self, tag):
        if tag == "script":
            self.json_ld = False


class Metadata(unittest.TestCase):
    def test_canonical_status_page_uses_main_site_publisher(self):
        head = Head()
        head.feed((ROOT / "index.html").read_text(encoding="utf-8").split("</head>")[0])
        address = "https://" + (ROOT / "CNAME").read_text().strip() + "/"
        self.assertEqual(head.canonicals, [address])
        page, = head.entities
        self.assertEqual(page["@context"], "https://schema.org")
        self.assertEqual(page["@type"], "WebPage")
        self.assertEqual(page["url"], address)
        publisher = page["publisher"]
        self.assertEqual(publisher["@type"], "Organization")
        self.assertEqual(publisher["@id"], "https://ironfang.com/#organization")
        self.assertEqual(publisher["name"], "Ironfang")
        self.assertEqual(publisher["url"], "https://ironfang.com")
        self.assertTrue(publisher["logo"].startswith(publisher["url"] + "/"))
