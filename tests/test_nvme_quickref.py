"""The figure-reading series: situations, figure anchors, links in both directions, length and plain notation."""
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import unittest
from urllib.parse import urlsplit

from scripts import build_nvme_question_bank as bank
from scripts import build_nvme_quickref as series
from scripts import nvme_figure_volume as figures

EDITIONS = (('zh', True), ('zh', False), ('en', False))


class Page(HTMLParser):
    def __init__(self, text):
        super().__init__()
        self.ids, self.links = [], []
        self.feed(re.sub(r'\A---\n.*?\n---\n', '', text, flags=re.S))

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        self.ids += [attrs['id']] if 'id' in attrs else []
        self.links += [attrs['href']] if tag == 'a' and 'href' in attrs else []


class FigureSeriesTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pages = {(slug, lang, detailed): series.page(slug, lang, detailed) for slug in ('index', *series.VOLUMES) for lang, detailed in EDITIONS}
        cls.parsed = {key: Page(text) for key, text in cls.pages.items()}

    def test_scope_is_kept(self):
        scope = json.loads((figures.CONTROL / 'scope.json').read_text(encoding='utf-8'))
        self.assertEqual({key for topic in scope['topics'] for key in topic['figures']}, set(figures.FIGURES))
        self.assertEqual((len(series.SITUATIONS), len(figures.FIGURES), len(series.VOLUMES)), (45, 117, 7))
        self.assertEqual(len(series.artifacts()), 24)

    def test_every_situation_and_figure_has_one_place_in_every_edition(self):
        for (slug, lang, detailed), page in self.parsed.items():
            self.assertEqual(len(page.ids), len(set(page.ids)), (slug, lang))
            if slug == 'index':
                continue
            wanted = {f'figure-{key.lower()}' for key, row in figures.FIGURES.items() if row['group'] == slug}
            wanted |= {f'exercise-{situation["id"]}' for situation in series.VOLUMES[slug]['situations']} | {'figure-index', 'exercises'}
            self.assertEqual(wanted - set(page.ids), set(), (slug, lang, detailed))

    def target(self, link, here):
        """The page a link opens, as parsed text, for both series and all three editions."""
        slug, lang, detailed = here
        path = urlsplit(link).path
        if not path:
            return self.parsed[here]
        if path.startswith('/DOCS/') or not path.startswith('/'):
            base = figures.ROOT / 'DOCS/nvme-quick-reference'
            file = (figures.ROOT / path.lstrip('/')) if path.startswith('/') else (base / path).resolve()
            if file.parent == base:
                return self.parsed[file.stem, 'zh', True]
            return Page(bank.artifacts()[file])
        kind, *name, edition = [part for part in path.split('/') if part][1:]
        lang = 'zh' if edition == 'zh-tw' else 'en'
        name = name[0] if name else 'index'
        return self.parsed[name, lang, False] if kind == 'figure-reference' else Page(bank.page(name, lang, False))

    def test_links_resolve(self):
        known: dict = {}
        for here, page in self.parsed.items():
            for link in set(page.links):
                key = (urlsplit(link).path, here if not urlsplit(link).path else here[2])
                if key not in known:
                    known[key] = set(self.target(link, here).ids)
                anchor = urlsplit(link).fragment
                if anchor:
                    self.assertIn(anchor, known[key], (here, link))

    def test_the_question_bank_finds_every_figure_it_links(self):
        for path, text in bank.artifacts().items():
            for group, anchor in re.findall(r'(?:nvme-quick-reference/|/nvme/figure-reference/)(\w+)(?:\.html|/(?:zh-tw|en)/)#(figure-\w+)', text):
                edition = ('zh', True) if path.suffix == '.html' else ('en' if path.stem.endswith('-en') else 'zh', False)
                self.assertIn(anchor, self.parsed[(group, *edition)].ids, path.name)

    def test_every_situation_has_the_same_parts_in_order(self):
        for (slug, lang, detailed), text in self.pages.items():
            wanted = figures.DETAIL_PARTS if detailed else figures.KEY_PARTS[lang]
            for article in re.findall(r'<article class="qv-question".*?</article>', text, re.S):
                self.assertEqual(tuple(re.findall(r'<h3>(.*?)</h3>', article)), wanted, (slug, lang))
                self.assertEqual(article.count('<figure'), 1 if detailed else 0, (slug, lang))

    def test_the_key_edition_stays_short_and_english_stays_english(self):
        for name, situation in series.SITUATIONS.items():
            zh = ''.join(situation['key']['zh'])
            words = len(re.findall('[\u4e00-\u9fff]', zh)) + len(re.findall(r'[A-Za-z0-9][\w.+=]*', re.sub('[\u4e00-\u9fff]', ' ', zh)))
            self.assertLessEqual(words, 200, name)
            self.assertNotRegex(situation['title'][1] + ''.join(situation['key']['en']), '[\u4e00-\u9fff]', name)

    def test_concepts_only(self):
        """No hexadecimal values, no converted sizes and no answers hidden behind a click (user decision, 2026-12-20)."""
        for slug in series.VOLUMES:
            text = (figures.CONTENT / f'{slug}.md').read_text(encoding='utf-8')
            self.assertEqual(re.findall(r'\b[0-9A-F]+h\b|\b0x[0-9a-f]+|\b\d+ ?(?:bytes|KiB|MiB|GiB|ms)\b', text), [], slug)
            self.assertNotIn('<details', self.pages[slug, 'zh', True])

    def test_drawings_keep_their_text_inside(self):
        for (slug, lang, detailed), text in self.pages.items():
            for figure in re.findall(r'<svg .*?</svg>', text, re.S):
                width = int(re.search(r'viewBox="0 0 (\d+) ', figure)[1])
                for x, anchor, body in re.findall(r'<text x="([\d.]+)" y="[\d.]+" text-anchor="(\w+)" class="[^"]*">(.*?)</text>', figure):
                    for line in re.findall(r'<tspan[^>]*>(.*?)</tspan>', body):
                        room = sum(14 if ord(c) > 0x2E80 else 8 for c in line)
                        left = float(x) - {'start': 0, 'middle': room / 2, 'end': room}[anchor]
                        self.assertGreaterEqual(left, -2, (slug, line))
                        self.assertLessEqual(left + room, width + 2, (slug, line))

    def test_sources_and_pages_are_current(self):
        self.assertGreater(figures.check_evidence(), 0)
        for path, text in series.artifacts().items():
            self.assertEqual(Path(path).read_text(encoding='utf-8'), text, path.name)
            self.assertNotRegex(text, r'(?i)(?:href|src)="[^"]+\.pdf')


if __name__ == '__main__':
    unittest.main()
