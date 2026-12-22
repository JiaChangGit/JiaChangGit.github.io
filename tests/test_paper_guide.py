import re
import unittest

from scripts import build_paper_guide as guide
from scripts.validate_public_teaching import OfflineSafety, PRIVATE_PATH


class PaperGuideTests(unittest.TestCase):
    def test_the_pages_match_their_sources(self):
        for name in guide.GUIDES:
            for path, text in guide.pages(name).items():
                self.assertEqual(path.read_text(encoding='utf-8'), text, path.name)

    def test_the_pages_are_safe_and_credit_the_paper(self):
        for name, about in guide.GUIDES.items():
            for path, text in guide.pages(name).items():
                with self.subTest(path=path.name):
                    self.assertEqual(OfflineSafety(text).errors, [])
                    self.assertIsNone(PRIVATE_PATH.search(text))
                    self.assertIn(about['doi'], text)
                    self.assertIn('creativecommons.org/licenses/by/4.0', text)

    def test_no_words_of_the_specification_are_kept(self):
        for name in guide.GUIDES:
            for item in guide.questions(guide.ROOT / '.ai/paper-guides' / name):
                self.assertEqual({row[3] for row in item['figures'] if row[0].startswith('C ')} - {'-'}, set())

    def test_every_link_inside_the_page_leads_somewhere(self):
        for name in guide.GUIDES:
            text = next(iter(guide.pages(name).values()))
            self.assertEqual(set(re.findall(r'href="#([^"]+)"', text)) - set(re.findall(r'id="([^"]+)"', text)), set())


if __name__ == '__main__':
    unittest.main()
