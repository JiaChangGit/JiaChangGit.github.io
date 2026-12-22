"""The 20 PCIe chapters: their format, their drawings, and that every address and link leads somewhere."""
import re
import unittest

from scripts import build_pcie_course as course, nvme_qa_volume as base, pcie_chapter, pcie_sources

SMALL = '''slug: small
number: 1
old: 0
title: 標題
title-en: Title

--- before
前面。

--- story
情境。

=== 一節
內容，見第 1 章和第 2、3 章。

@ B §1.2 100 | 看哪裡

--- confuse
以為 | 其實

--- check
問題？ | 答案。

--- next
下一章。

--- zh
重點。

--- en
Key point.
'''


class ChapterFormat(unittest.TestCase):
    def test_a_chapter_loads_and_every_section_needs_a_source(self):
        self.assertEqual(pcie_chapter.load(SMALL)['steps'][0]['sources'][0]['pages'], [100, 100])
        with self.assertRaisesRegex(ValueError, 'needs a source'):
            pcie_chapter.load(SMALL.replace('@ B §1.2 100 | 看哪裡\n', ''))
        with self.assertRaisesRegex(ValueError, 'Unreadable source'):
            pcie_chapter.load(SMALL.replace('§1.2 100', '1.2, page 100'))

    def test_chapter_names_become_links_but_not_inside_links_or_drawings(self):
        chapters = {1: {'slug': 'one'}, 2: {'slug': 'two'}, 3: {'slug': 'three'}}
        text = '<p>第 1 章、第 2 章和第 2、3 章，還有第 9 章</p><a href="x">第 2 章</a><svg><text>第 3 章</text></svg>'
        self.assertEqual(course.chapter_links(text, chapters, 1, lambda chapter: chapter['slug']),
                         '<p>第 1 章、<a href="two">第 2 章</a>和第 <a href="two">2</a>、<a href="three">3</a> 章，還有第 9 章</p>'
                         '<a href="x">第 2 章</a><svg><text>第 3 章</text></svg>')


class Drawings(unittest.TestCase):
    def test_a_line_keeps_all_its_points_and_both_ends(self):
        bent = base.draw('100 100 | 說明', ['line 10 10 50 10 50 90 arrow dash'], 'k')
        self.assertIn('d="M10 10 L50 10 L50 90"', bent)
        self.assertNotIn('marker-start', bent)
        both = base.draw('100 100 | 說明', ['line 10 10 90 10 both accent'], 'k')
        self.assertIn('marker-start="url(#k-accent)"', both)
        self.assertIn('orient="auto-start-reverse"', both)

    def test_a_line_with_a_lone_number_or_an_unknown_word_is_refused(self):
        for line in ('line 10 10 50 10 50', 'line 10 10 50', 'line 10 10 50 10 dotted', 'line 10 10 arrow 50 10'):
            with self.subTest(line), self.assertRaisesRegex(ValueError, 'Unreadable line'):
                base.draw('100 100 | 說明', [line], 'k')


class Course(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pages = course.artifacts()  # also checks every link and anchor

    def test_every_older_chapter_leads_to_its_new_place(self):
        places = course.moved(course.chapters())
        self.assertEqual(sorted(places), list(range(38)))
        for old, numbers in places.items():
            page = self.pages[course.OUTPUT / f'chapter-{old}.html']
            self.assertEqual('http-equiv="refresh"' in page, len(numbers) == 1, old)
            for language in ('zh-tw', 'en'):
                page = self.pages[course.ROOT / '_pages' / f'pcie-chapter-{old}-{language}.html']
                self.assertIn(f'permalink: /pcie/chapter-{old}-{language}/\n', page)

    def test_the_pages_are_written_and_nothing_older_is_left(self):
        for path, text in self.pages.items():
            self.assertEqual(path.read_text(encoding='utf-8'), text, path.name)
        written = {path for folder, pattern in ((course.OUTPUT, '*.html'), (course.ROOT / '_posts', '*-pcie-*.md'), (course.ROOT / '_pages', 'pcie-*.html'))
                   for path in folder.glob(pattern) if not re.match(r'[\d-]+-nvme-', path.name)}
        report = course.ROOT / 'DOCS/nvme-spec-report/pcie-transport-1.4/tutorial-zh-tw.html'
        self.assertEqual(written | {report}, set(self.pages))

    def test_the_home_page_lists_the_chapters_in_order(self):
        posts = [(re.search(r'^date: (.+)$', text, re.M)[1], re.search(r'^permalink: (.+)$', text, re.M)[1])
                 for path, text in self.pages.items() if path.parent.name == '_posts']
        self.assertEqual(len({date for date, _ in posts}), 40, 'posts of the same minute are listed by file name')
        self.assertTrue(all(re.fullmatch(course.DATE + r' 00:[0-5]\d:00 \+0800', date) for date, _ in posts), 'the day in the file name')
        slugs = [chapter['slug'] for _, chapter in sorted(course.chapters().items())]
        self.assertEqual([address for _, address in sorted(posts, reverse=True)],
                         [f'/pcie/{slug}/{lang}/' for slug in slugs for lang in ('zh-tw', 'en')])

    def test_the_built_site_holds_every_page_where_its_address_says(self):
        names = course.published(self.pages)
        self.assertEqual(len(names), len(set(names)))
        for name in ('DOCS/pcie-course/one-tree.html', 'pcie/one-tree/en/index.html', 'pcie/chapter-0-zh-tw/index.html',
                     'nvmenvme-pcie-transport-1-4-en0828.html'):
            self.assertIn(name, names)

    def test_the_short_editions_have_no_drawings_and_the_pages_no_private_words(self):
        for path, text in self.pages.items():
            if path.parent.name == '_posts':
                self.assertNotIn('<svg', text, path.name)
            self.assertIsNone(re.search(r'base60|/home/|\.cache|\ufffd', text), path.name)

    def test_the_cited_places_are_the_registered_ones(self):
        self.assertGreater(pcie_sources.check(), 300)


if __name__ == '__main__':
    unittest.main()
