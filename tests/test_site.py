"""Checks every page of the site. Run: python -m unittest discover -s tests -v

Standard library only, so CI needs nothing installed.
"""

import re
import unittest
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit

SITE = Path(__file__).resolve().parent.parent
PAGES = sorted(SITE.glob("*.html"))

# A menu item's fields: elements with these classes inside a .menu-item.
MENU_FIELDS = ("name", "price", "allergens")
PRICE = re.compile(r"\$\d+\.\d{2}")
ALLERGENS = re.compile(r"Contains: [a-z(), ]+\.")


class Page(HTMLParser):
    """What the checks need from one page."""

    def __init__(self, path: Path) -> None:
        super().__init__()
        self.lang: str | None = None
        self.title = ""
        self.main_headings = 0
        self.local_links: list[str] = []
        self.images_without_alt = 0
        self.menu_items: list[dict[str, str]] = []
        self._in_title = False
        self._field: str | None = None
        self.feed(path.read_text(encoding="utf-8"))

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attributes = dict(attrs)
        classes = (attributes.get("class") or "").split()
        if tag == "html":
            self.lang = attributes.get("lang")
        elif tag == "title":
            self._in_title = True
        elif tag == "h1":
            self.main_headings += 1
        elif tag == "img" and "alt" not in attributes:
            self.images_without_alt += 1

        for name in ("href", "src"):
            target = attributes.get(name)
            if target and not urlsplit(target).scheme and not target.startswith("#"):
                self.local_links.append(target)

        if "menu-item" in classes:
            self.menu_items.append({})
        for field in MENU_FIELDS:
            if field in classes and self.menu_items:
                self._field = field
                self.menu_items[-1][field] = ""

    def handle_endtag(self, tag: str) -> None:
        if tag == "title":
            self._in_title = False
        self._field = None  # a field holds text only

    def handle_data(self, data: str) -> None:
        if self._in_title:
            self.title += data
        if self._field:
            self.menu_items[-1][self._field] += data


class EveryPage(unittest.TestCase):
    def test_there_are_pages(self) -> None:
        self.assertTrue(PAGES, "no .html files found")

    def test_each_page_declares_its_language(self) -> None:
        for path in PAGES:
            with self.subTest(page=path.name):
                self.assertEqual(Page(path).lang, "en")

    def test_each_page_has_a_title_and_one_main_heading(self) -> None:
        for path in PAGES:
            with self.subTest(page=path.name):
                page = Page(path)
                self.assertTrue(page.title.strip(), "no <title>")
                self.assertEqual(page.main_headings, 1, "expected exactly one <h1>")

    def test_local_links_lead_somewhere(self) -> None:
        for path in PAGES:
            for target in Page(path).local_links:
                with self.subTest(page=path.name, link=target):
                    self.assertTrue((SITE / urlsplit(target).path).is_file(), f"{target} doesn't exist")

    def test_images_have_alt_text(self) -> None:
        for path in PAGES:
            with self.subTest(page=path.name):
                self.assertEqual(Page(path).images_without_alt, 0)

    def test_the_menu_lists_breads_pastries_and_cakes(self) -> None:
        self.assertGreaterEqual(len(Page(SITE / "menu.html").menu_items), 12)

    def test_menu_items_have_a_name_a_price_and_their_allergens(self) -> None:
        for path in PAGES:
            for item in Page(path).menu_items:
                with self.subTest(page=path.name, item=item.get("name")):
                    self.assertTrue(item.get("name", "").strip(), "a menu item without a name")
                    self.assertRegex(item.get("price", "").strip(), f"^{PRICE.pattern}$")
                    self.assertRegex(item.get("allergens", "").strip(), f"^{ALLERGENS.pattern}$")


if __name__ == "__main__":
    unittest.main()
