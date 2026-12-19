"""Volumes written as one content file each: coverage, length of the key edition, links, figures and worked numbers."""
from html.parser import HTMLParser
import re
import unittest

from scripts import nvme_qa_volume as volumes
from scripts.build_nvme_question_bank import MERGED, REWRITTEN, ROOT, artifacts
from scripts.nvme_qa_teaching import VOLUMES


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
            for slug in REWRITTEN:
                if path.stem == slug:
                    cls.pages[slug, 'detail'] = text
                for lang in ('zh-tw', 'en'):
                    if path.name.endswith(f'question-bank-{slug}-{lang}.md'):
                        cls.pages[slug, lang] = text

    def test_every_original_number_has_one_home(self):
        ranges = {row[0]: range(row[1], row[2] + 1) for row in VOLUMES}
        seen = [number for volume in REWRITTEN.values() for q in volume['questions'] for number in (q['id'], *q['merged'])]
        self.assertEqual(len(seen), len(set(seen)), 'a number is answered or merged twice')
        for slug, volume in REWRITTEN.items():
            here = {number for q in volume['questions'] for number in (q['id'], *q['merged'])}
            lost = [n for n in ranges[slug] if n not in here and n not in MERGED]
            self.assertEqual(lost, [], slug)
            for edition in ('detail', 'zh-tw', 'en'):
                ids = Page(self.pages[slug, edition]).ids
                self.assertEqual([n for n in ranges[slug] if ids.count(f'q-{n:03d}') != 1], [], (slug, edition))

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

    def test_the_key_edition_stays_short(self):
        for slug, volume in REWRITTEN.items():
            for q in volume['questions']:
                prose = re.sub(r'```.*?```|^\|.*$', '', q['body']['zh'], flags=re.S | re.M)
                self.assertLessEqual(len(re.sub(r'\s', '', prose)), 300, (slug, q['id']))
                self.assertLess(len(q['body']['zh']), len(q['body']['detail']), (slug, q['id']))
            detail, key = (len(''.join(Page(self.pages[slug, e]).words)) for e in ('detail', 'zh-tw'))
            self.assertLess(key, detail * .5, slug)

    def test_editions_say_the_same_numbers(self):
        # Every hexadecimal or binary value and every N s / N ms in the Chinese key answer is in the English one.
        pattern = r'\b[0-9A-F]+h\b|\b[01]+b\b|\b\d[\d.]* ?m?s\b|§[\d.]+'
        for slug, volume in REWRITTEN.items():
            for q in volume['questions']:
                zh, en = (set(re.findall(pattern, q['body'][lang])) for lang in ('zh', 'en'))
                self.assertEqual(zh, en, (slug, q['id']))
                self.assertNotRegex(q['title'][1] + q['body']['en'], '[\u4e00-\u9fff]')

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


class InitializationNumbers(unittest.TestCase):
    """The worked values of the first volume, computed from the field positions in Base 2.4 Figures 36, 41, 44 and 57."""

    def setUp(self):
        self.text = (volumes.CONTENT / 'initialization.md').read_text(encoding='utf-8')

    def test_cap(self):
        value = int('18400030' + '1E0303FF', 16)
        field = lambda high, low: value >> low & (1 << high - low + 1) - 1
        self.assertEqual({'MQES': field(15, 0), 'CQR': field(16, 16), 'AMS': field(18, 17), 'TO': field(31, 24), 'DSTRD': field(35, 32), 'NSSRS': field(36, 36),
                          'CSS': field(44, 37), 'MPSMIN': field(51, 48), 'MPSMAX': field(55, 52), 'CRMS': field(60, 59)},
                         {'MQES': 1023, 'CQR': 1, 'AMS': 1, 'TO': 30, 'DSTRD': 0, 'NSSRS': 1, 'CSS': 1, 'MPSMIN': 0, 'MPSMAX': 4, 'CRMS': 3})
        self.assertEqual([field(63, 61), field(58, 56), field(47, 45), field(23, 19)], [0, 0, 0, 0])
        self.assertIn('CAP = 18400030_1E0303FFh', self.text)

    def test_admin_queue_and_cc(self):
        self.assertEqual(f'{31 << 16 | 31:08X}h', '001F001Fh')
        self.assertEqual([f'{4 << 20 | 6 << 16 | en:08X}h' for en in (0, 1)], ['00460000h', '00460001h'])
        self.assertEqual((32 * 64, 32 * 16, 1 << 6, 1 << 4), (2048, 512, 64, 16))
        for value in ('001F001Fh', '00460000h', '00460001h', '2048 bytes', '512 bytes'):
            self.assertIn(value, self.text)

    def test_deadlines(self):
        self.assertEqual((4 * .5, 20 * .5, 0xFF * .5, 0x12C * .5, 0x1E * .5), (2, 10, 127.5, 150, 15))
        for value in ('2 s', '10 s', '127.5 s', '150 s', '15 s'):
            self.assertIn(value, self.text)

    def test_reset_key(self):
        self.assertEqual(bytes.fromhex('4E564D65').decode(), 'NVMe')


if __name__ == '__main__':
    unittest.main()
