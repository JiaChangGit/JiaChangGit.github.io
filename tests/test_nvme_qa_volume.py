"""The question bank: coverage of the original numbers, length of the key edition, links, figures and the index."""
from html.parser import HTMLParser
import re
import unittest

from scripts import nvme_qa_volume as volumes
from scripts.build_nvme_question_bank import DISSOLVED, HOME, MERGED, ORIGINAL, QUESTIONS, ROOT, VOLUMES, artifacts, local_numbers, situations


class Page(HTMLParser):
    def __init__(self, text):
        super().__init__()
        self.ids, self.links, self.words, self.skip = [], [], [], 0
        self.feed(re.sub(r'\A---\n.*?\n---\n', '', text, flags=re.S))

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        self.ids += [attrs['id']] if 'id' in attrs else []
        self.links += [attrs['href']] if tag == 'a' and 'href' in attrs else []
        self.skip += tag in ('style', 'script', 'svg')

    def handle_endtag(self, tag):
        self.skip -= tag in ('style', 'script', 'svg')

    def handle_data(self, data):
        if not self.skip:
            self.words.append(data)


class VolumeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pages = {}
        for path, text in artifacts().items():
            for slug in VOLUMES:
                if path.stem == slug:
                    cls.pages[slug, 'detail'] = text
                for lang in ('zh-tw', 'en'):
                    if path.name.endswith(f'question-bank-{slug}-{lang}.md'):
                        cls.pages[slug, lang] = text

    def test_every_number_has_one_home(self):
        self.assertEqual(sorted(VOLUMES), volumes.slugs())
        seen = [number for volume in VOLUMES.values() for q in volume['questions'] for number in (q['id'], *q['merged'])]
        self.assertEqual(len(seen), len(set(seen)), 'a number is answered or merged twice')
        self.assertEqual([n for n in range(1, 329) if n not in seen], [], 'an original number has no answer')
        for slug in VOLUMES:
            for edition in ('detail', 'zh-tw', 'en'):
                ids = Page(self.pages[slug, edition]).ids
                self.assertEqual([n for n in local_numbers(slug) if ids.count(f'q-{n:03d}') != 1], [], (slug, edition))

    def test_anchors_are_unique_and_links_resolve(self):
        for (slug, edition), text in self.pages.items():
            page = Page(text)
            self.assertEqual(len(page.ids), len(set(page.ids)), (slug, edition))
            for link in page.links:
                target, _, anchor = link.partition('#')
                if not target:
                    self.assertIn(anchor, page.ids, (slug, edition, link))
                elif edition == 'detail' and not target.startswith('/'):
                    path = (ROOT / 'DOCS/nvme-question-bank' / target).resolve()
                    self.assertTrue(path.is_file(), link)
                    if anchor:
                        self.assertIn(f'id="{anchor}"', path.read_text(encoding='utf-8'), link)

    def test_a_dissolved_volume_leads_every_old_number_to_its_new_question(self):
        pages = artifacts()
        for slug in DISSOLVED:
            page = pages[ROOT / 'DOCS/nvme-question-bank' / f'{slug}.html']
            for number in range(ORIGINAL[slug][0], ORIGINAL[slug][1] + 1):
                target = MERGED[number]
                self.assertIn(f'<li id="q-{number:03d}">', page)
                self.assertIn(f'href="{HOME[target]}.html#q-{target:03d}"', page)
                self.assertIn(f'id="q-{target:03d}"', pages[ROOT / 'DOCS/nvme-question-bank' / f'{HOME[target]}.html'])

    def test_the_index_leads_to_every_question(self):
        situations()  # raises when a question is unknown or left out
        for path, text in artifacts().items():
            if path.stem == 'index' or '-question-bank-index-' in path.name:
                page = Page(text)
                found = {int(link[-3:]) for link in page.links if re.search(r'#q-\d{3}$', link)}
                self.assertEqual(found, set(QUESTIONS), path.name)
                self.assertEqual([link for link in page.links if link.startswith('#') and link[1:] not in page.ids], [], path.name)

    def test_every_question_has_the_same_parts_in_order(self):
        for (slug, edition), text in self.pages.items():
            wanted = volumes.DETAIL_PARTS if edition == 'detail' else volumes.KEY_PARTS['en' if edition == 'en' else 'zh']
            for article in re.findall(r'<article class="qv-question".*?</article>', text, re.S):
                self.assertEqual(tuple(re.findall(r'<h3>(.*?)</h3>', article)), wanted, (slug, edition))

    def test_the_key_edition_stays_short(self):
        for slug, volume in VOLUMES.items():
            for q in volume['questions']:
                zh = ''.join(q['key']['zh'])
                words = len(re.findall('[\u4e00-\u9fff]', zh)) + len(re.findall(r'[A-Za-z0-9][\w.+=]*', re.sub('[\u4e00-\u9fff]', ' ', zh)))
                self.assertLessEqual(words, 200, (slug, q['id']))
                self.assertNotRegex(q['title'][1] + ''.join(q['key']['en']), '[\u4e00-\u9fff]')

    def test_both_key_editions_name_the_same_fields(self):
        names = lambda text: set(re.findall(r'\b(?:CAP|CC|CSTS|CRTO|CRWMT|CRIMT|AQA|ASQ|ACQ|CFS|CQE|EN|RDY|VS)\b', re.sub('[\u4e00-\u9fff]', ' ', text)))
        for slug, volume in VOLUMES.items():
            for q in volume['questions']:
                self.assertEqual(names(''.join(q['key']['zh'])), names(''.join(q['key']['en'])), (slug, q['id']))

    def test_figures_keep_their_text_inside(self):
        for (slug, edition), text in self.pages.items():
            for figure in re.findall(r'<svg .*?</svg>', text, re.S):
                width, height = map(int, re.search(r'viewBox="0 0 (\d+) (\d+)"', figure).groups())
                self.assertIn('<title', figure)
                for x, y, anchor, size, body in re.findall(r'<text x="([\d.]+)" y="([\d.]+)" text-anchor="(\w+)" class="([^"]*)">(.*?)</text>', figure):
                    for line in re.findall(r'<tspan[^>]*>(.*?)</tspan>', body):
                        room = sum(14 if ord(c) > 0x2E80 else 8 for c in line) * (.86 if 'small' in size else 1)
                        left = float(x) - {'start': 0, 'middle': room / 2, 'end': room}[anchor]
                        self.assertGreaterEqual(left, -2, (slug, edition, line))
                        self.assertLessEqual(left + room, width + 2, (slug, edition, line))

    def test_sources_are_registered(self):
        self.assertGreater(volumes.check_evidence(), 0)


if __name__ == '__main__':
    unittest.main()
