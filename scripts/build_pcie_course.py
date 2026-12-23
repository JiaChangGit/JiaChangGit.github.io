#!/usr/bin/env python3
"""Build "PCIe from zero": 20 chapters, each as a Chinese page that works offline and two short posts (Chinese, English).

Content lives in .ai/pcie-course/chapters: one <slug>.md per chapter (format in pcie_chapter.py) and index.md, which
groups the chapters for the overview ("# GROUP", then "NUMBER | what the chapter answers"). The addresses of the 38
older chapters and of the NVMe over PCIe report stay: each becomes a small page that leads to its new chapter.

--check compares the pages with their content and writes nothing; --site-dir looks for every page in a built site.
"""
from __future__ import annotations

import argparse
import html
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scripts import nvme_qa_volume as base, pcie_chapter
from scripts.build_nvme_question_bank import SCRIPT, link as question_link

ROOT = Path(__file__).resolve().parents[1]
CONTENT = ROOT / '.ai/pcie-course/chapters'
OUTPUT = ROOT / 'DOCS/pcie-course'
DATE = '2026-12-22'
OLD = range(38)
REPORT = 'transport-1.4'  # the report that became a chapter, as its header names it
E = html.escape


def chapters() -> dict[int, dict]:
    found = [pcie_chapter.load(path.read_text(encoding='utf-8')) for path in sorted(CONTENT.glob('*.md')) if path.name not in ('index.md', 'plan.md')]
    result = {int(chapter['number']): chapter for chapter in found}
    if len(result) != len(found) or sorted(result) != list(range(1, len(result) + 1)):
        raise ValueError(f'Chapter numbers must run from 1 without gaps: {sorted(int(c["number"]) for c in found)}')
    for path in CONTENT.glob('*.md'):
        if path.name not in ('index.md', 'plan.md') and path.stem not in {chapter['slug'] for chapter in found}:
            raise ValueError(f'{path.name}: the file is named after its slug')
    return dict(sorted(result.items()))


def moved(course: dict[int, dict]) -> dict[int, list[int]]:
    """Which chapters took over each older one, the main one first."""
    places: dict[int, list[int]] = {}
    for number, chapter in course.items():
        for old in chapter['old'].split():
            if old.isdigit():
                places.setdefault(int(old), []).append(number)
    if sorted(places) != list(OLD):
        raise ValueError(f'Older chapters without a new place: {sorted(set(OLD) - set(places))}')
    return places


def url(chapter: dict, lang: str) -> str:
    return f'/pcie/{chapter["slug"]}/{"zh-tw" if lang == "zh" else "en"}/'


def chapter_links(body: str, course: dict[int, dict], own: int, address) -> str:
    """「第 8 章」 and 「第 3、12 章」 lead to those chapters, in running text only."""
    def linked(found) -> str:
        def to(number: str, text: str) -> str:
            return text if int(number) == own or int(number) not in course else f'<a href="{address(course[int(number)])}">{text}</a>'
        return to(found[1], found[0]) if found[1].isdigit() else re.sub(r'\d+', lambda n: to(n[0], n[0]), found[0])

    out, closed = [], 0
    for piece in re.split(r'(<[^>]+>)', body):
        if piece.startswith('<'):
            if re.match(r'<(?:a|svg|h1|title)[ >]', piece):
                closed += 1
            elif re.match(r'</(?:a|svg|h1|title)>', piece):
                closed -= 1
        elif not closed:
            piece = re.sub(r'第 (\d+(?:(?:、| 到 )\d+)*) 章', linked, piece)
        out.append(piece)
    return ''.join(out)


def nav(items: list[tuple[str, str]], label: str, toggle: bool) -> str:
    return (f'<nav class="qv-top" aria-label="{label}">' + ''.join(f'<a href="{address}">{E(text)}</a>' for address, text in items)
            + ('<button type="button" data-theme-toggle>切換明暗</button>' if toggle else '') + '</nav>')


def frame(top: str, body: str, bottom: str = '') -> str:
    return '\n'.join(['<div class="nvme-quickref nvme-qa spec-teaching qv" data-spec-series="pcie">', top, f'<main id="content">{body}</main>', bottom + '</div>', SCRIPT])


def standalone(title: str, content: str, css: str) -> str:
    return ('<!doctype html>\n<html lang="zh-Hant"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
            f'<meta name="color-scheme" content="light dark"><title>{E(title)}</title><style>{css}</style></head><body class="qr-standalone">\n{content}\n</body></html>\n')


def detail(course: dict[int, dict], number: int) -> str:
    chapter = course[number]
    around = [(f'{course[n]["slug"]}.html', f'{arrow}第 {n} 章'.strip()) for n, arrow in ((number - 1, '← '), (number + 1, '→ ')) if n in course]
    top = nav([('index.html', '課程總覽'), *around, (url(chapter, 'zh'), '重點版'), (url(chapter, 'en'), 'Key points (English)')], '課程與版本', True)
    body = pcie_chapter.detail(chapter, lambda n: '../nvme-question-bank/' + question_link(n, 'zh', True))
    return frame(top, chapter_links(body, course, number, lambda other: other['slug'] + '.html'),
                 nav([('index.html', '課程總覽'), *around], '前後章節', False))


def key(course: dict[int, dict], number: int, lang: str) -> str:
    chapter, zh = course[number], lang == 'zh'
    top = nav([('/DOCS/pcie-course/index.html', '課程總覽' if zh else 'Course overview (Chinese)'),
               (f'/DOCS/pcie-course/{chapter["slug"]}.html', '詳細版（圖解和規格出處）' if zh else 'Detailed edition with drawings (Chinese)'),
               (url(chapter, 'en' if zh else 'zh'), 'English' if zh else '中文重點版')], '課程與版本' if zh else 'Course and editions', False)
    body = chapter_links(pcie_chapter.key(chapter, lang), course, number, lambda other: url(other, lang)) if zh else pcie_chapter.key(chapter, lang)
    return frame(top, f'<section class="qv-question">{body}</section>')


def groups(course: dict[int, dict]) -> list[tuple[str, list[tuple[int, str]]]]:
    result: list = []
    for line in (CONTENT / 'index.md').read_text(encoding='utf-8').strip().split('\n'):
        if line.startswith('# '):
            result.append((line[2:], []))
        else:
            number, text = line.split(' | ')
            result[-1][1].append((int(number), text))
    if [number for _, rows in result for number, _ in rows] != list(course):
        raise ValueError('index.md must name every chapter once, in order')
    return result


def overview(course: dict[int, dict]) -> str:
    parts = []
    for title, rows in groups(course):
        items = ''.join(f'<li><a href="{course[n]["slug"]}.html"><span class="qv-number">{n}</span><span>{E(base.space(course[n]["title"]))}'
                        f'<span class="pc-line">{E(base.space(text))}</span></span></a></li>' for n, text in rows)
        parts.append(f'<h2 class="pc-part">{E(title)}</h2><nav class="qv-list" aria-label="{E(title)}"><ol>{items}</ol></nav>')
    intro = ('<header><p class="qv-edition">PCIe 從零開始</p><h1>PCIe 從零開始：20 章</h1>'
             '<p>從一台電腦裡誰接著誰講起，一直到虛擬機和加密。不需要先懂 PCIe。大多數的例子是 NVMe SSD，因為它剛好用到 PCIe 的每一個部分。</p>'
             '<p>第一次讀，照順序走。已經碰到問題的人，先看<a href="one-tree.html">第 1 章</a>最後的表，從現象找到該讀的章節。</p>'
             '<p class="qv-note">內容依據 PCI Express Base 6.0、NVMe over PCIe Transport 1.4 和 NVMe Base 2.4。每一節最後列出規格的章節與頁碼。這裡只講觀念，寫程式或做驗證時，請看規格原文。</p></header>')
    return frame(nav([('one-tree.html', '從第 1 章開始'), ('../nvme-question-bank/index.html', 'NVMe 自問自答題庫')], '課程', True), intro + '\n'.join(parts))


def forward(targets: list[tuple[str, str]], lang: str, front: str = '') -> str:
    """The page behind an older address: it leads on by itself when there is one new place."""
    zh = lang == 'zh'
    title = '這一章已經改寫' if zh else 'This chapter was rewritten'
    lead = '新的位置：' if zh else 'Its new place:'
    refresh = f'<meta http-equiv="refresh" content="0; url={targets[0][0]}">' if len(targets) == 1 else ''
    items = ''.join(f'<li><a href="{address}">{E(base.space(text) if zh else text)}</a></li>' for address, text in targets)
    return (front + f'<!doctype html>\n<html lang="{"zh-Hant" if zh else "en"}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
            f'<meta name="robots" content="noindex"><meta name="color-scheme" content="light dark">{refresh}<title>{title}</title></head>'
            f'<body style="max-width:40rem;margin:3rem auto;padding:0 1rem;font:17px/1.8 sans-serif"><h1 style="font-size:1.4rem">{title}</h1><p>{lead}</p><ul>{items}</ul></body></html>\n')


def artifacts() -> dict[Path, str]:
    course = chapters()
    css = '\n'.join((ROOT / 'assets/css' / f'{part}.css').read_text(encoding='utf-8') for part in ('nvme-quickref', 'nvme-question-bank', 'spec-teaching', 'pcie-course'))
    result = {OUTPUT / 'index.html': standalone('PCIe 從零開始', overview(course), css)}
    for number, chapter in course.items():
        slug = chapter['slug']
        result[OUTPUT / f'{slug}.html'] = standalone(f'PCIe 第 {number} 章：{base.space(chapter["title"])}', detail(course, number), css)
        for lang in ('zh', 'en'):
            title = f'PCIe 第 {number} 章：{base.space(chapter["title"])}' if lang == 'zh' else f'PCIe chapter {number}: {chapter["title-en"]}'
            first = next(line for line in chapter[lang].strip().split('\n') if line.strip())
            minute = 61 - 2 * number - (lang == 'en')  # the site lists the newest post first: chapter 1, then 2, Chinese before English
            front = {'layout': 'post', 'title': title, 'date': f'{DATE} 00:{minute:02}:00 +0800', 'permalink': url(chapter, lang), 'categories': ['PCIe'],
                     'tags': ['PCIe'], 'lang': 'zh-TW' if lang == 'zh' else 'en', 'description': re.sub(r'[*`]', '', first),
                     'nvme_quickref': True, 'nvme_qa': True, 'spec_teaching': True, 'spec_series': 'pcie'}
            if lang == 'zh':
                front['detail'] = f'/DOCS/pcie-course/{slug}.html'
            header = '\n'.join(f'{name}: {value if name in ("layout", "date", "permalink", "lang", "detail") else json.dumps(value, ensure_ascii=False)}' for name, value in front.items())
            result[ROOT / '_posts' / f'{DATE}-pcie-{slug}-{"zh-tw" if lang == "zh" else "en"}.md'] = f'---\n{header}\n---\n\n{key(course, number, lang)}\n'
    for old, places in moved(course).items():
        names = {n: (f'第 {n} 章：{course[n]["title"]}', f'Chapter {n}: {course[n]["title-en"]}') for n in places}
        result[OUTPUT / f'chapter-{old}.html'] = forward([(course[n]['slug'] + '.html', names[n][0]) for n in places], 'zh')
        for lang in ('zh', 'en'):
            suffix = 'zh-tw' if lang == 'zh' else 'en'
            result[ROOT / '_pages' / f'pcie-chapter-{old}-{suffix}.html'] = forward(
                [(url(course[n], lang), names[n][lang == 'en']) for n in places], lang,
                f'---\nlayout: null\npermalink: /pcie/chapter-{old}-{suffix}/\nsitemap: false\n---\n')
    chapter = next(chapter for chapter in course.values() if chapter['old'] == REPORT)
    result[ROOT / 'DOCS/nvme-spec-report/pcie-transport-1.4/tutorial-zh-tw.html'] = forward([(f'../../pcie-course/{chapter["slug"]}.html', chapter['title'])], 'zh')
    for lang, suffix in (('zh', 'zh-tw'), ('en', 'en')):
        result[ROOT / '_pages' / f'pcie-transport-report-{suffix}.html'] = forward(
            [(url(chapter, lang), chapter['title' if lang == 'zh' else 'title-en'])], lang,
            f'---\nlayout: null\npermalink: /nvmenvme-pcie-transport-1-4-{suffix}0828\nsitemap: false\n---\n')
    check_links(result)
    return result


def published(outputs: dict[Path, str]) -> list[str]:
    """Where each page lies in the built site."""
    result = []
    for path, text in outputs.items():
        address = re.search(r'^permalink: /(\S+)$', text, re.M)
        result.append(path.relative_to(ROOT).as_posix() if not address else address[1] + ('index.html' if address[1].endswith('/') else '.html'))
    return result


class Links(HTMLParser):
    def __init__(self, text: str):
        super().__init__()
        self.ids, self.hrefs = [], []
        self.feed(text)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if 'id' in attrs:
            self.ids.append(attrs['id'])
        if tag == 'a' and 'href' in attrs:
            self.hrefs.append(attrs['href'])


def check_links(outputs: dict[Path, str]) -> None:
    """Every link leads to a page and an anchor that exist: among these pages, or already in the repository."""
    pages = {path: Links(text) for path, text in outputs.items()}
    addresses = {found[1]: path for path, text in outputs.items() if (found := re.search(r'^permalink: (\S+)$', text, re.M))}
    errors = []
    for path, page in pages.items():
        name = path.relative_to(ROOT)
        errors += [f'{name}: id {i} is used twice' for i in sorted({i for i in page.ids if page.ids.count(i) > 1})]
        for href in page.hrefs:
            address, _, anchor = href.partition('#')
            target = path if not address else addresses.get(address) or (ROOT / address.lstrip('/') if address.startswith('/') else (path.parent / address).resolve())
            if target not in pages and target.is_file():
                pages_text = target.read_text(encoding='utf-8')
                if anchor and f'id="{anchor}"' not in pages_text:
                    errors.append(f'{name}: {href} has no such anchor')
            elif target not in pages:
                errors.append(f'{name}: {href} leads nowhere')
            elif anchor and anchor not in pages[target].ids:
                errors.append(f'{name}: {href} has no such anchor')
    if errors:
        raise ValueError('\n'.join(errors))


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    parser.add_argument('--site-dir', type=Path)
    args = parser.parse_args()
    try:
        outputs = artifacts()
    except (OSError, ValueError, KeyError) as error:
        print(f'PCIe course failed: {error}', file=sys.stderr)
        return 1
    if args.site_dir:
        missing = [name for name in published(outputs) if not (args.site_dir / name).is_file()]
        print(f'{len(outputs) - len(missing)} of {len(outputs)} PCIe pages are in the built site' + (', missing: ' + ', '.join(missing) if missing else ''))
        return int(bool(missing))
    changed = [path for path, text in outputs.items() if not path.exists() or path.read_text(encoding='utf-8') != text]
    if args.check and changed:
        print('PCIe pages differ from their content: ' + ', '.join(str(path.relative_to(ROOT)) for path in changed[:8]) + f' ({len(changed)} in all)', file=sys.stderr)
        return 1
    for path in changed:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(outputs[path], encoding='utf-8', newline='\n')
    print(f'{"Verified" if args.check else "Built"} {len(outputs)} PCIe pages: {len(chapters())} chapters in 3 editions, an overview, and {len(OLD) + 1} older addresses in 3 editions')
    return 0


if __name__ == '__main__':
    sys.exit(main())
