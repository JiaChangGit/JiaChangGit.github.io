"""What is written for a plain lesson must reach the reader."""
import html
import re
import unittest
from pathlib import Path

from scripts.nvme_plain import PLAIN, load

ROOT = Path(__file__).resolve().parents[1]


def visible(text):
    return re.sub(r'\s+', '', html.unescape(re.sub(r'<[^>]+>', '', text)))


class PlainReportTests(unittest.TestCase):
    def test_every_opening_line_and_example_is_on_the_page(self):
        if not PLAIN:
            load()
        self.assertEqual(len(PLAIN), 21)
        for report_id, report in PLAIN.items():
            page = visible((ROOT / 'DOCS/nvme-spec-report' / report_id / 'tutorial-zh-tw.html').read_text(encoding='utf-8'))
            for module_id, module in report['modules'].items():
                for part in ('lead', 'example'):
                    if part in module:
                        with self.subTest(report=report_id, module=module_id, part=part):
                            self.assertIn(visible(module[part][0]), page)


if __name__ == '__main__':
    unittest.main()
