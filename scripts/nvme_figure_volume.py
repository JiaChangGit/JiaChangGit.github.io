"""The figure-reading volumes: situations that teach how to read the specification figures (from 2026-12-20).

`.ai/nvme-quickref/volumes/<slug>.md` holds every situation in these blocks, always in this order:

    === init-01           the situation's permanent name; its anchor is #exercise-init-01
    zh: / en:             the two titles
    --- zh, --- en        the key edition: three paragraphs each, answer / where to look / easily misread
    --- answer            optional: the detailed edition's own answer (otherwise the first two zh paragraphs)
    --- figures           one line per figure to open: PLACE | which field | what it tells you
    --- explain           the Chinese walk through the figures, with one numbered main drawing
    --- confuse           one line per misreading: what people assume | what is true

PLACE is a registered figure ("B41", or "B338 353" for one page of a long table) or the question bank's form
("B §3.2.1 78-80"). The last block, `=== figures`, gives one sentence in each language for every registered figure
of the volume that no situation opens. Text may link to [[init-03]] (a situation) and [[Q54]] (the question bank).
Drawings and tables use the question bank's notation; see nvme_qa_volume.py.
"""
from __future__ import annotations

import html
import json
from pathlib import Path
import re

from scripts import nvme_qa_volume as base

ROOT = Path(__file__).resolve().parents[1]
CONTROL = ROOT / '.ai/nvme-quickref'
CONTENT = CONTROL / 'volumes'
EVIDENCE = CONTROL / 'volume-evidence.json'
FIGURES = json.loads((CONTROL / 'figures.json').read_text(encoding='utf-8'))['figures']
SLUGS = ('init', 'command', 'identify', 'io', 'features', 'logs', 'maintenance')
KEY_PARTS = {'zh': ('答案', '看哪張圖', '容易讀錯'), 'en': ('Answer', 'Where to look', 'Easily misread')}
DETAIL_PARTS = ('答案', '要看哪幾張圖表', '照著圖表讀', '容易讀錯')
E = html.escape
space = base.space


def parse_place(entry: str) -> dict:
    match = re.fullmatch(r'([BNP]\d+)(?: (\d+)(?:-(\d+))?)?', entry.strip())
    if not match:
        return base.parse_source(entry)
    key, start, end = match.groups()
    row = FIGURES[key]
    printed = [int(start), int(end or start)] if start else list(row['printed_pages'])
    if not row['printed_pages'][0] <= printed[0] <= printed[1] <= row['printed_pages'][1]:
        raise ValueError(f'{entry}: the figure is on pages {row["printed_pages"]}')
    offset = base.SOURCES[key[0]][1]
    return dict(doc=key[0], section=row['section'], figures=[row['number']], printed=printed, pdf=[page + offset for page in printed])


def cells(text: str, count: int, where: str) -> list[list[str]]:
    rows = [[cell.strip() for cell in line.split(' | ')] for line in text.split('\n') if line.strip()]
    if any(len(row) != count for row in rows):
        raise ValueError(f'{where}: every line takes {count} cells: {[row for row in rows if len(row) != count]}')
    return rows


def load(slug: str) -> dict:
    """The volume's titles, introductions, situations and quick table; raises on a missing part."""
    head, *blocks = re.split(r'^=== ', (CONTENT / f'{slug}.md').read_text(encoding='utf-8'), flags=re.M)
    meta = dict(line.split(': ', 1) for line in head.strip().split('\n') if line.strip())
    if meta['slug'] != slug:
        raise ValueError(f'{slug}.md names another volume: {meta["slug"]}')
    situations, quick = [], {}
    for block in blocks:
        name, rest = block.split('\n', 1)
        if name == 'figures':
            quick = {key: (zh, en) for key, zh, en in cells(rest, 3, f'{slug} figures')}
            continue
        fields, *parts = re.split(r'^--- (zh|en|answer|figures|explain|confuse)\n', rest, flags=re.M)
        info = dict(line.split(': ', 1) for line in fields.strip().split('\n'))
        body = dict(zip(parts[::2], (part.strip('\n') for part in parts[1::2])))
        if set(body) - {'answer'} != {'zh', 'en', 'figures', 'explain', 'confuse'}:
            raise ValueError(f'{name}: needs zh, en, figures, explain and confuse')
        key = {lang: body[lang].split('\n\n') for lang in ('zh', 'en')}
        if any(len(parts) != 3 for parts in key.values()):
            raise ValueError(f'{name}: the key edition is three paragraphs: answer, where to look, easily misread')
        if rest.count('**') > 2:
            raise ValueError(f'{name}: one bold sentence per situation at most')
        rows = cells(body['figures'], 3, name)
        situations.append(dict(id=name, title=(info['zh'], info['en']), key=key, answer=body.get('answer', '\n\n'.join(key['zh'][:2])),
                               explain=body['explain'], sources=[parse_place(row[0]) for row in rows],
                               figures=[row[1:] for row in rows], confuse=cells(body['confuse'], 2, name)))
    volume = dict(slug=slug, title=(meta['zh'], meta['en']), intro=(meta['intro-zh'], meta['intro-en']), situations=situations, quick=quick)
    # Every registered figure of the volume has one place: the first situation that opens it, or the quick table.
    volume['home'] = home = {}
    for situation in situations:
        for item in situation['sources']:
            for number in item['figures']:
                figure = f'{item["doc"]}{number}'
                if FIGURES.get(figure, {}).get('group') == slug:
                    home.setdefault(figure, situation['id'])
    group = {figure for figure, row in FIGURES.items() if row['group'] == slug}
    if set(quick) != group - set(home):
        raise ValueError(f'{slug}: the quick table should hold {sorted(group - set(home))}, it has {sorted(quick)}')
    return volume


class Writer(base.Writer):
    """The question bank's writer with links to situations as well as questions."""

    def __init__(self, lang: str, link, situation_link, key: str):
        super().__init__(lang, link, key)
        self.situation_link = situation_link

    def inline(self, text: str) -> str:
        out = []
        for part in re.split(r'(\[\[[a-z]+-\d\d\]\])', text):
            if part.startswith('[['):
                address, label = self.situation_link(part[2:-2])
                out.append(f'<a href="{E(address, quote=True)}">{E(label)}</a>')
            elif part:
                out.append(super().inline(part))
        # The bank writer labels a link "Q54"; here the reader needs to know which series it opens.
        return re.sub(r'>Q(\d+)</a>', r'>題庫 Q\1</a>' if self.lang == 'zh' else r'>question bank Q\1</a>', ''.join(out))


def number(volume: dict, name: str) -> int:
    return [situation['id'] for situation in volume['situations']].index(name) + 1


def label(volume: dict, name: str, lang: str) -> str:
    return (f'情境 {number(volume, name)}' if lang == 'zh' else f'Situation {number(volume, name)}')


def situation_html(volume: dict, situation: dict, lang: str, detailed: bool, links: dict) -> str:
    """links: question, situation and figure addresses, and the address of the detailed page."""
    name = situation['id']
    writer = Writer(lang, links['question'], links['situation'], f'{name}-{"d" if detailed else lang}')
    figure_link = lambda key: links['figure'](key, name)
    anchors = ''.join(f'<span class="qv-anchor" id="figure-{key.lower()}"></span>' for key, home in volume['home'].items() if home == name)
    title = space(situation['title'][0]) if lang == 'zh' else situation['title'][1]
    out = [f'<article class="qv-question" id="exercise-{name}" data-situation="{name}">{anchors}'
           f'<h2><span class="qv-number">{label(volume, name, lang)}</span>{E(title)}</h2>']
    if detailed:
        sections = (f'<div class="qv-answer">{writer.blocks(situation["answer"])}</div>',
                    base._table(('圖表', '看哪個欄位', '讀出什麼'), [[base.place(item, 'zh', figure_link, True), *map(writer.inline, row)]
                                                           for item, row in zip(situation['sources'], situation['figures'])]),
                    writer.blocks(situation['explain']),
                    base._table(('容易以為', '其實'), [[writer.inline(cell) for cell in row] for row in situation['confuse']]))
        out += [f'<section><h3>{part}</h3>{section}</section>' for part, section in zip(DETAIL_PARTS, sections)]
    else:
        out += [f'<h3>{part}</h3><p>{writer.inline(text)}</p>' for part, text in zip(KEY_PARTS[lang], situation['key'][lang])]
        out.append(base.source_line(situation, lang, figure_link).replace('答案來自：', '圖表：').replace('Read from: ', 'Figures: '))
        out.append(f'<p class="qv-more"><a href="{E(links["detail"], quote=True)}#exercise-{name}">'
                   + ('看詳細版的主圖和解說' if lang == 'zh' else 'Detailed explanation with a drawing (Chinese)') + '</a></p>')
    return '\n'.join(out + ['</article>'])


def quick_html(volume: dict, lang: str, links: dict) -> str:
    """Registered figures that no situation of this volume opens, one sentence each."""
    zh = lang == 'zh'
    writer = Writer(lang, links['question'], links['situation'], 'quick')
    rows = ''
    for key, text in volume['quick'].items():
        row = FIGURES[key]
        name = row['zh'] if zh else row['title']
        rows += (f'<li id="figure-{key.lower()}"><span class="qv-number">{base.SOURCES[key[0]][0]} Figure {row["number"]}</span> '
                 f'{E(space(name) if zh else name)}<br>{writer.inline(text[0] if zh else text[1])} '
                 + (f'（{base._range(row["printed_pages"])} 頁）' if zh else f'(p. {base._range(row["printed_pages"])})') + '</li>')
    return (f'<section class="qv-question" id="figure-index"><h2>{"本冊其他圖表" if zh else "Other figures of this volume"}</h2>'
            f'<p>{"上面的情境沒有打開這幾張，但查詢時常會翻到。" if zh else "The situations above do not open these, but they are often looked up."}</p><ul class="qv-figures">{rows}</ul></section>')


def volume_html(volume: dict, lang: str, detailed: bool, links: dict) -> str:
    zh = lang == 'zh'
    edition = ('詳細版' if detailed else '重點版') if zh else 'Key points'
    note = ('頁碼是文件上印的頁碼，Base 2.4 的 PDF 頁碼要再加 26。' if zh else 'Page numbers are the printed ones; add 26 for the PDF page in Base 2.4.')
    writer = Writer(lang, links['question'], links['situation'], 'intro')
    out = [f'<header><p class="qv-edition">{("NVMe 圖表判讀與情境練習 · " if zh else "NVMe figures and situations · ") + edition}</p>'
           + (f'<h1>{E(space(volume["title"][0]))}</h1>' if detailed else '')
           + f'<p class="qv-intro">{writer.inline(volume["intro"][0 if zh else 1])}</p><p class="qv-note">{E(note)}</p></header>',
           f'<nav class="qv-list" id="exercises" aria-label="{"本冊情境" if zh else "Situations in this volume"}"><ol>']
    for situation in volume['situations']:
        title = space(situation['title'][0]) if zh else situation['title'][1]
        out.append(f'<li><a href="#exercise-{situation["id"]}"><span class="qv-number">{label(volume, situation["id"], lang)}</span>{E(title)}</a></li>')
    if volume['quick']:
        out.append(f'<li><a href="#figure-index"><span class="qv-number">{"速查" if zh else "Lookup"}</span>{"本冊其他圖表" if zh else "Other figures of this volume"}</a></li>')
    out.append('</ol></nav>')
    out += [situation_html(volume, situation, lang, detailed, links) for situation in volume['situations']]
    if volume['quick']:
        out.append(quick_html(volume, lang, links))
    return '\n'.join(out)


def outline() -> dict:
    """Every cited place, in the question bank's form."""
    places: dict = {}
    for slug in SLUGS:
        for situation in load(slug)['situations']:
            for item in situation['sources']:
                places.setdefault(f'{item["doc"]} §{item["section"]} F{",".join(map(str, item["figures"]))} {base._range(item["pdf"])}', item)
    return places


def check_evidence() -> int:
    stored = json.loads(EVIDENCE.read_text(encoding='utf-8'))
    expected = set(outline())
    if set(stored['places']) != expected:
        raise ValueError('Cited places changed; verify them against the PDFs with nvme_quickref_sources.py --source-dir ... --refresh')
    return len(expected)
