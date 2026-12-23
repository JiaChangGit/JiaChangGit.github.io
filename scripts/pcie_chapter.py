"""PCIe chapters written as one content file each (from 2026-12-20).

`.ai/pcie-course/chapters/<slug>.md` starts with `slug`, `number`, `old` (the chapters merged into it), `title` and
`title-en`, followed by these blocks in this order:

    --- before     what earlier chapters provide, and what the reader can do afterwards
    --- story      the situation that opens the chapter, with the numbered main drawing
    === TITLE      one section per step; lines that start with "@ " name the places it is read from
    --- confuse    one line per mix-up: what people assume | what is true
    --- check      one line per question: question | answer (always visible)
    --- next       one paragraph that leads to the next chapter
    --- zh, --- en the key editions (Pages posts)

A source line reads "@ B §7.5.1.1.9 T7-7 925 | what to look for". While a chapter is being written it carries a third
part, words from that page, to check the place against the PDF text; they are never printed and do not enter this repository. Drawings, tables and links to the question bank use
the notation of nvme_qa_volume.py.
"""
from __future__ import annotations

import html
import re

from scripts import nvme_qa_volume as base

SOURCES = {'B': 'PCIe Base 6.0', 'P': 'NVMe over PCIe Transport 1.4', 'V': 'NVMe Base 2.4', 'F': 'PCI Firmware 3.3'}
E = html.escape


def parse_source(line: str) -> dict:
    place, look, *words = (cell.strip() for cell in line[2:].split(' | '))
    match = re.fullmatch(r'([BPVF]) §([0-9A-Z.]+)(?: ([FT])([0-9-]+))? (\d+)(?:-(\d+))?', place)
    if not match:
        raise ValueError(f'Unreadable source: {line!r}')
    doc, section, kind, number, start, end = match.groups()
    return dict(doc=doc, section=section, figure=f'{"Figure" if kind == "F" else "Table"} {number}' if kind else '',
                pages=[int(start), int(end or start)], look=look, words=words[0] if words else '')


def load(text: str) -> dict:
    head, rest = text.split('\n--- before\n', 1)
    chapter = dict(line.split(': ', 1) for line in head.strip().split('\n'))
    parts = re.split(r'^--- (story|confuse|check|next|zh|en)\n', '--- before\n' + rest, flags=re.M)
    body = {'before': parts[0].split('\n', 1)[1], **dict(zip(parts[1::2], parts[2::2]))}
    if set(body) != {'before', 'story', 'confuse', 'check', 'next', 'zh', 'en'}:
        raise ValueError(f'{chapter["slug"]}: missing {sorted({"story", "confuse", "check", "next", "zh", "en"} - set(body))}')
    story, *steps = re.split(r'^=== ', body['story'], flags=re.M)
    chapter.update(body, story=story, steps=[])
    for step in steps:
        title, rest = step.split('\n', 1)
        lines = rest.split('\n')
        sources = [parse_source(line) for line in lines if line.startswith('@ ')]
        if not sources or rest.count('**') > 2:
            raise ValueError(f'{title}: needs a source and takes one bold sentence at most')
        chapter['steps'].append(dict(title=title, sources=sources, text='\n'.join(line for line in lines if not line.startswith('@ '))))
    for name in ('confuse', 'check'):
        chapter[name] = [[cell.strip() for cell in line.split(' | ')] for line in body[name].strip().split('\n')]
        if any(len(row) != 2 for row in chapter[name]):
            raise ValueError(f'{chapter["slug"]}: every line of {name} takes two cells')
    return chapter


def _place(item: dict) -> str:
    return f'{SOURCES[item["doc"]]} §{item["section"]}{" " + item["figure"] if item["figure"] else ""}（{base._range(item["pages"])} 頁）'


def detail(chapter: dict, link) -> str:
    """The Chinese teaching page: its body without the page frame."""
    writer = base.Writer('zh', link, f'c{chapter["number"]}')
    title = E(base.space(chapter['title']))
    contents = ''.join(f'<li><a href="#s-{n}">{writer.inline(step["title"])}</a></li>' for n, step in enumerate(chapter['steps'], 1))
    out = [f'<header><p class="qv-edition">PCIe 從零開始 · 第 {chapter["number"]} 章</p><h1>{title}</h1>{writer.blocks(chapter["before"])}</header>',
           f'<nav class="qv-list" aria-label="本章內容"><ol><li><a href="#story">情境</a></li>{contents}'
           '<li><a href="#confuse">容易搞混</a></li><li><a href="#check">檢查自己</a></li></ol></nav>',
           f'<section class="qv-question" id="story"><h2>情境</h2>{writer.blocks(chapter["story"])}</section>']
    for n, step in enumerate(chapter['steps'], 1):
        places = ''.join(f'<li>{writer.inline(item["look"])}：{E(_place(item))}</li>' for item in step['sources'])
        out.append(f'<section class="qv-question" id="s-{n}"><h2>{writer.inline(step["title"])}</h2>{writer.blocks(step["text"])}'
                   f'<div class="qv-source"><p>想看規格原文</p><ul>{places}</ul></div></section>')
    pairs = ''.join(f'<dt>{writer.inline(question)}</dt><dd>{writer.inline(answer)}</dd>' for question, answer in chapter['check'])
    table = base._table(('容易以為', '其實'), [[writer.inline(cell) for cell in row] for row in chapter['confuse']])
    return '\n'.join(out + [f'<section class="qv-question" id="confuse"><h2>容易搞混</h2>{table}</section>',
                            f'<section class="qv-question" id="check"><h2>檢查自己</h2><dl class="pc-check">{pairs}</dl></section>',
                            f'<section class="pc-next"><h2>下一章</h2>{writer.blocks(chapter["next"])}</section>'])


def key(chapter: dict, lang: str) -> str:
    return base.Writer(lang, lambda number: f'#q-{number:03d}', f'c{chapter["number"]}-{lang}').blocks(chapter[lang])
