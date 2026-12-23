#!/usr/bin/env python3
"""Paper guides: .ai/paper-guides/NAME/{top,page,short}.md -> one offline page and two short posts.

page.md: `=== number`, the title, then --- answer / figures / explain / confuse, as in the question bank (nvme_qa_volume.py).
A figures row is `P page place | where to look | what it shows | words on that page`; P is the paper, C the CXL specification.
The words let --paper FILE.pdf check each place. A row of the specification has `-`: its text stays out of this repository.
short.md: `=== number`, then title and text in Chinese, title and text in English.
"""
from __future__ import annotations
import argparse
from html import escape
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from scripts import nvme_qa_volume as v  # noqa: E402

GUIDES = {'cxlmc': {
    'date': '2026-12-22', 'first_page': 546, 'category': 'CXL',
    'title': ('帶讀 CXLMC：一台機器當掉，共享記憶體裡的資料還對嗎？', 'A guide to CXLMC: is shared memory still right after one machine crashes?'),
    'names': 'Simon Guo、Conan Truong、Brian Demsky', 'names_en': 'Simon Guo, Conan Truong and Brian Demsky',
    'paper': 'CXLMC: Model Checking CXL Shared Memory Programs', 'where': 'ASPLOS 2026', 'pages': '546–562', 'doi': '10.1145/3779212.3790150'}}
TOGGLE = ("<script>(function(){const t=document.querySelector('[data-theme-toggle]'),r=document.documentElement;t.addEventListener('click',()=>{"
          "const d=r.dataset.theme?r.dataset.theme==='dark':matchMedia('(prefers-color-scheme: dark)').matches;r.dataset.theme=d?'light':'dark';});})();</script>")
CSS = ('.qv .cx-top h2 {margin:2.4rem 0 .8rem;font-size:1.3em;}\n.qv .cx-top h2:first-child {margin-top:1.4rem;}\n'
       '.qv .qv-question h4 {margin:2rem 0 .3rem;font-size:1.02em;color:var(--st-ink);}')


class Writer(v.Writer):
    """The question bank's writer, with [text](address) links and small headings."""
    def inline(self, text):
        found = []
        for part in re.split(r'(\[[^\[\]]+\]\(https?://[^)]+\))', text):
            link = re.fullmatch(r'\[([^\[\]]+)\]\((https?://[^)]+)\)', part)
            found.append(f'<a href="{escape(link[2])}">{escape(v.space(link[1]))}</a>' if link else super(Writer, self).inline(part) if part else '')
        return ''.join(found)

    def blocks(self, text):
        return re.sub(r'<p>(##|####) (.*?)</p>', lambda m: f'<h{len(m[1])}>{m[2]}</h{len(m[1])}>', super().blocks(text))


def questions(source: Path) -> list[dict]:
    found = []
    for chunk in re.split(r'^=== ', (source / 'page.md').read_text(encoding='utf-8'), flags=re.M)[1:]:
        number, title, rest = chunk.split('\n', 2)
        parts = dict(re.findall(r'^--- (\w+)\n(.*?)(?=^--- \w+\n|\Z)', rest, flags=re.M | re.S))
        rows = {name: [[cell.strip() for cell in line.split(' | ')] for line in parts[name].strip().split('\n')] for name in ('figures', 'confuse')}
        if any(len(row) != 4 for row in rows['figures']) or any(len(row) != 2 for row in rows['confuse']):
            raise ValueError(f'Question {number}: a table row has the wrong number of cells')
        found.append({'number': int(number), 'title': title, **parts, **rows})
    return found


def shorts(source: Path) -> dict:
    found = {}
    for chunk in re.split(r'^=== ', (source / 'short.md').read_text(encoding='utf-8'), flags=re.M)[1:]:
        key, *lines = chunk.strip().split('\n')
        half = len(lines) // 2
        found[key] = {'zh': lines[:half], 'en': lines[half:]}
    return found


def credit(guide: dict, language: str) -> str:
    link = f'<a href="https://doi.org/{guide["doi"]}">doi.org/{guide["doi"]}</a>'
    licence = '<a href="https://creativecommons.org/licenses/by/4.0/">CC BY 4.0</a>'
    if language == 'zh':
        return (f'<p class="qv-source">論文：{guide["names"]}，{guide["paper"]}，{guide["where"]}，{guide["pages"]} 頁，{link}，以 {licence} 授權。'
                '圖是依論文重畫並改成中文，例子和整理的地方都在圖說或文中標明。規格：Compute Express Link Specification 4.0，只用來對照名詞。</p>')
    return (f'<p class="qv-source">Paper: {guide["names_en"]}, {guide["paper"]}, {guide["where"]}, pages {guide["pages"]}, {link}, licensed under {licence}. '
            'This page retells it in our own words; the measurements are the authors’.</p>')


def detailed(name: str, guide: dict, source: Path) -> str:
    items, title = questions(source), guide['title'][0]

    def article(item):
        writer = Writer('zh', lambda n: f'#q-{n}', f'q{item["number"]}')
        places = [[writer.inline(cell) for cell in (_place(row[0]), row[1], row[2])] for row in item['figures']]
        sections = (('答案', f'<div class="qv-answer">{writer.blocks(item["answer"])}</div>'), ('看論文的哪裡', v._table(('位置', '看哪裡', '讀出什麼'), places)),
                    ('解說', writer.blocks(item['explain'])), ('容易搞混', v._table(('容易以為', '其實'), [[writer.inline(cell) for cell in row] for row in item['confuse']])))
        return (f'<article class="qv-question" id="q-{item["number"]}"><h2><span class="qv-number">Q{item["number"]}</span>{escape(v.space(item["title"]))}</h2>'
                + ''.join(f'<section><h3>{head}</h3>{body}</section>' for head, body in sections) + '</article>')

    top = Writer('zh', lambda n: f'#q-{n}', 'top').blocks((source / 'top.md').read_text(encoding='utf-8'))
    listing = ''.join(f'<li><a href="#q-{item["number"]}"><span class="qv-number">Q{item["number"]}</span>{escape(v.space(item["title"]))}</a></li>' for item in items)
    css = '\n'.join([*((ROOT / f'assets/css/{part}.css').read_text(encoding='utf-8') for part in ('nvme-quickref', 'nvme-question-bank', 'spec-teaching')), CSS])
    return f'''<!doctype html>
<html lang="zh-Hant"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="color-scheme" content="light dark"><title>{escape(title)}</title><style>{css}</style></head><body class="qr-standalone">
<div class="nvme-quickref nvme-qa spec-teaching qv" data-spec-series="nvme">
<nav class="qv-top" aria-label="版面"><a href="/papers/{name}/zh-tw/">中文重點版</a><a href="/papers/{name}/en/">English</a><a href="#question-index">題目</a><button type="button" data-theme-toggle>切換明暗</button></nav>
<main id="content">
<header><p class="qv-edition">論文帶讀</p><h1>{escape(title)}</h1></header>
<div class="cx-top">{top}</div>
<nav class="qv-list" id="question-index" aria-label="題目"><ol>{listing}</ol></nav>
{"".join(article(item) for item in items)}
{credit(guide, 'zh')}
</main></div>
{TOGGLE}
</body></html>
'''


def _place(text: str) -> str:
    kind, page, place = text.split(' ', 2)
    return f'論文 {place}（{page} 頁）' if kind == 'P' else f'CXL 4.0 {place}（{page} 頁）'


def post(name: str, guide: dict, source: Path, language: str) -> str:
    zh, short = language == 'zh', shorts(source)
    numbers = [item['number'] for item in questions(source)]
    if list(short) != ['top', *map(str, numbers)] or any(len(short[key][side]) != (1 if key == 'top' else 2) for key in short for side in ('zh', 'en')):
        raise ValueError('short.md and page.md do not have the same questions, or a title or text is missing')
    clean = (lambda text: escape(v.space(text), quote=False)) if zh else (lambda text: escape(text, quote=False))
    title, top = guide['title'][0 if zh else 1], short['top'][language][0]
    full = f'/DOCS/paper-guides/{name}.html'
    other = f'<a href="/papers/{name}/en/">English</a>' if zh else f'<a href="/papers/{name}/zh-tw/">中文</a>'
    body = ''.join(f'<h2>{clean(short[str(n)][language][0])}</h2>\n<p>{clean(short[str(n)][language][1])}</p>\n' for n in numbers)
    return f'''---
layout: post
title: "{title}"
date: {guide["date"]} 22:00:00 +0800
permalink: /papers/{name}/{'zh-tw' if zh else 'en'}/
categories: ["{guide["category"]}"]
tags: ["{guide["category"]}"]
lang: {'zh-TW' + chr(10) + 'detail: ' + full if zh else 'en'}
description: "{top}"
nvme_quickref: true
nvme_qa: true
spec_teaching: true
---

<div class="nvme-quickref nvme-qa spec-teaching qv" data-spec-series="nvme">
<nav class="qv-top" aria-label="{'版本' if zh else 'Versions'}"><a href="{full}">{'詳細版（圖解和論文出處）' if zh else 'Full guide with figures (Chinese)'}</a>{other}</nav>
<main id="content"><section class="qv-question"><p>{clean(top)}</p>
{body}<p class="qv-more"><a href="{full}">{'看詳細版的圖、論文出處和容易搞混的地方' if zh else 'Open the full guide with the figures and the places in the paper (Chinese)'}</a></p>
{credit(guide, language)}</section></main>
</div>
'''


def pages(name: str) -> dict:
    guide, source = GUIDES[name], ROOT / '.ai/paper-guides' / name
    return {ROOT / f'DOCS/paper-guides/{name}.html': detailed(name, guide, source),
            ROOT / f'_posts/{guide["date"]}-paper-{name}-zh-tw.md': post(name, guide, source, 'zh'),
            ROOT / f'_posts/{guide["date"]}-paper-{name}-en.md': post(name, guide, source, 'en')}


def missing(name: str, pdf: Path) -> list[str]:
    """Places whose words are not on the page they name."""
    def plain(text):
        return re.sub(r'[\W_]+', '', text.replace('-\n', '')).lower()
    text = subprocess.run(['pdftotext', str(pdf), '-'], check=True, capture_output=True, text=True).stdout.split('\f')
    first = GUIDES[name]['first_page']
    rows = [row for item in questions(ROOT / '.ai/paper-guides' / name) for row in item['figures'] if row[0].startswith('P ')]
    return [row[0] for row in rows if not plain(row[3]) or plain(row[3]) not in plain(text[int(row[0].split(' ')[1]) - first])]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--check', action='store_true', help='Compare with the files on disk; write nothing')
    parser.add_argument('--paper', type=Path, help='The PDF of the paper: check that each place holds its words')
    args = parser.parse_args()
    wrong = 0
    for name in GUIDES:
        for path, text in pages(name).items():
            if args.check:
                if not path.is_file() or path.read_text(encoding='utf-8') != text:
                    print(f'{path.relative_to(ROOT)}: differs from its source; run scripts/build_paper_guide.py')
                    wrong += 1
            else:
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(text, encoding='utf-8')
        if args.paper:
            for place in missing(name, args.paper):
                print(f'{name}: words not found at {place}')
                wrong += 1
    print('Paper guides: ' + (f'{wrong} problems' if wrong else 'OK'))
    return int(bool(wrong))


if __name__ == '__main__':
    raise SystemExit(main())
