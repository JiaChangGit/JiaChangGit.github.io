"""Question-bank volumes written as one content file each (from 2026-12-19).

`.ai/nvme-question-bank/volumes/<slug>.md` holds, per question, a short Chinese and English answer (the key
edition: Pages posts) and a full Chinese explanation (the detailed edition: standalone HTML). The markup is a small
Markdown subset plus two figure fences, so figures stay text in the repository:

    ```bits CAPTION          one register row; each line is "31:24 NAME VALUE" or "0 NAME VALUE"
    ```draw WIDTH HEIGHT | ALT TEXT
    box ID X Y W H "line 1\\nline 2" [soft|accent|dash]
    line X1 Y1 X2 Y2 [arrow] [dash] [accent|muted]
    text X Y "line 1\\nline 2" [start|middle|end] [muted|strong|accent]
    caption ...
    ```

`src:` entries read "B §3.5.4 111-112" or "B §3.1.4 F57 73": source letter, section, figures, printed pages.
The first number after === is the question's anchor; the others were merged into it and keep working anchors.
"""
from __future__ import annotations

import hashlib
import html
import json
from pathlib import Path
import re
import shlex

ROOT = Path(__file__).resolve().parents[1]
CONTENT = ROOT / '.ai/nvme-question-bank/volumes'
EVIDENCE = ROOT / '.ai/nvme-question-bank/volume-evidence.json'
SOURCES = {'B': ('Base 2.4', 26), 'N': ('NVM Command Set 1.3', 0), 'P': ('PCIe Transport 1.4', 0)}
E = html.escape
CJK = '\u4e00-\u9fff'


def space(text: str) -> str:
    """A thin editorial rule shared with the other volumes: one space between Chinese and Latin text or digits."""
    return re.sub(rf'(?<=[{CJK}])(?=[A-Za-z0-9])|(?<=[A-Za-z0-9])(?=[{CJK}])', ' ', text)


def slugs() -> list[str]:
    return sorted(path.stem for path in CONTENT.glob('*.md'))


def parse_source(entry: str) -> dict:
    match = re.fullmatch(r'([BNP]) §([0-9A-Z.]+)(?: F(\d+)(?:-(\d+))?)? (\d+)(?:-(\d+))?', entry.strip())
    if not match:
        raise ValueError(f'Unreadable source: {entry!r}')
    doc, section, first, last, start, end = match.groups()
    offset = SOURCES[doc][1]
    pages = [int(start), int(end or start)]
    figures = list(range(int(first), int(last or first) + 1)) if first else []
    return dict(doc=doc, section=section, figures=figures, printed=pages, pdf=[page + offset for page in pages])


def load(slug: str) -> dict:
    """The volume's titles, introductions and questions; raises on a missing part."""
    text = (CONTENT / f'{slug}.md').read_text(encoding='utf-8')
    head, *blocks = re.split(r'^=== ', text, flags=re.M)
    meta = dict(line.split(': ', 1) for line in head.strip().split('\n') if line.strip())
    if meta['slug'] != slug:
        raise ValueError(f'{slug}.md names another volume: {meta["slug"]}')
    questions = []
    for block in blocks:
        first, rest = block.split('\n', 1)
        fields, *parts = re.split(r'^--- (zh|en|detail)\n', rest, flags=re.M)
        info = dict(line.split(': ', 1) for line in fields.strip().split('\n'))
        body = dict(zip(parts[::2], (part.strip('\n') for part in parts[1::2])))
        if set(body) != {'zh', 'en', 'detail'}:
            raise ValueError(f'{slug} Q{first}: needs zh, en and detail')
        numbers = [int(value) for value in first.split()]
        questions.append(dict(id=numbers[0], merged=numbers[1:], title=(info['zh'], info['en']), body=body,
                              sources=[parse_source(item) for item in info['src'].split(';')]))
    return dict(slug=slug, title=(meta['zh'], meta['en']), intro=(meta['intro-zh'], meta['intro-en']), questions=questions)


# ---- figures -----------------------------------------------------------------------------------------------------

def _lines(x: float, y: float, text: str, anchor: str, cls: str, height: int = 20) -> str:
    spans = ''.join(f'<tspan x="{x:g}" dy="{0 if n == 0 else height}">{E(space(row))}</tspan>' for n, row in enumerate(text.split('\\n')))
    return f'<text x="{x:g}" y="{y:g}" text-anchor="{anchor}" class="{cls}">{spans}</text>'


def _svg(width: int, height: int, alt: str, parts: list[str], caption: str, key: str) -> str:
    arrow = ''.join(f'<marker id="{key}-{name}" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto">'
                    f'<path d="M0 0 L10 5 L0 10 z" class="qv-{name}"/></marker>' for name in ('ink', 'accent', 'muted'))
    return (f'<figure class="qv-figure"><div class="qv-scroll" tabindex="0"><svg viewBox="0 0 {width} {height}" role="img" aria-labelledby="{key}-t">'
            f'<title id="{key}-t">{E(space(alt))}</title><defs>{arrow}</defs>' + ''.join(parts) + '</svg></div>'
            + (f'<figcaption>{E(space(caption))}</figcaption>' if caption else '') + '</figure>')


def draw(header: str, body: list[str], key: str) -> str:
    size, alt = header.split('|', 1)
    width, height = map(int, size.split())
    parts, caption = [], ''
    for line in body:
        if not line.strip():
            continue
        if line.startswith('caption '):
            caption = line[8:]
            continue
        lexer = shlex.shlex(line, posix=True)
        lexer.whitespace_split, lexer.escape, lexer.commenters = True, '', ''
        kind, *args = list(lexer)
        if kind == 'box':
            _, x, y, w, h, text, *style = args
            x, y, w, h = map(float, (x, y, w, h))
            parts.append(f'<rect x="{x:g}" y="{y:g}" width="{w:g}" height="{h:g}" rx="4" class="qv-box {" ".join("qv-" + s for s in style)}"/>')
            if text:
                rows = text.count('\\n') + 1
                parts.append(_lines(x + w / 2, y + h / 2 - (rows - 1) * 10 + 5, text, 'middle', 'qv-text'))
        elif kind == 'line':
            x1, y1, x2, y2, *style = args
            tone = next((s for s in style if s in ('accent', 'muted')), 'ink')
            end = f' marker-end="url(#{key}-{tone})"' if 'arrow' in style else ''
            parts.append(f'<path d="M{x1} {y1} L{x2} {y2}" class="qv-line qv-l-{tone}{" qv-dashed" if "dash" in style else ""}"{end}/>')
        elif kind == 'text':
            x, y, text, *style = args
            anchor = next((s for s in style if s in ('start', 'middle', 'end')), 'start')
            tone = ' '.join('qv-' + s for s in style if s in ('muted', 'strong', 'accent'))
            parts.append(_lines(float(x), float(y), text, anchor, f'qv-text {tone}'.strip()))
        else:
            raise ValueError(f'Unknown drawing command: {line!r}')
    return _svg(width, height, alt.strip(), parts, caption, key)


def bits(caption: str, body: list[str], key: str, lang: str) -> str:
    fields = []
    for line in body:
        place, name, value = line.split()
        high, _, low = place.partition(':')
        fields.append((int(high), int(low or high), name, value))
    for (_, low, *_), (high, *_) in zip(fields, fields[1:]):
        if low != high + 1:
            raise ValueError(f'{caption}: bit {low} is not followed by bit {low - 1}')
    width = 760
    need = [max(len(name) * (14 if re.search(f'[{CJK}]', name) else 9.5), len(value) * 9, len(f'{high}:{low}') * 7.5) + 12 for high, low, name, value in fields]
    extra = [(high - low) ** .5 for high, low, *_ in fields]
    spare = max(0, width - 4 - sum(need))
    sizes = [n + spare * e / (sum(extra) or 1) for n, e in zip(need, extra)]
    scale = min(1, (width - 4) / sum(sizes))
    parts, x = [], 2.0
    for (high, low, name, value), size in zip(fields, sizes):
        w = size * scale
        reserved = name in ('保留', '其他', 'Reserved', 'Other')
        parts.append(f'<rect x="{x:.1f}" y="24" width="{w:.1f}" height="58" class="qv-box{"" if reserved else " qv-soft"}"/>')
        parts.append(_lines(x + w / 2, 16, f'{high}:{low}' if high != low else str(high), 'middle', 'qv-text qv-small qv-muted'))
        parts.append(_lines(x + w / 2, 48, name, 'middle', 'qv-text' + (' qv-muted' if reserved else ' qv-strong')))
        parts.append(_lines(x + w / 2, 70, value, 'middle', 'qv-text qv-mono' + (' qv-muted' if reserved else '')))
        x += w
    said = ('，' if lang == 'zh' else ', ').join(f'bits {high}:{low} {name}={value}' for high, low, name, value in fields)
    return _svg(width, 88, f'{caption}：{said}' if lang == 'zh' else f'{caption}: {said}', parts, caption, key)


# ---- text --------------------------------------------------------------------------------------------------------

class Writer:
    """Turns the Markdown subset into HTML. link(number) gives a question's address in this edition."""

    def __init__(self, lang: str, link, key: str):
        self.lang, self.link, self.key, self.count = lang, link, key, 0

    def inline(self, text: str) -> str:
        out = []
        for part in re.split(r'(`[^`]+`|\[\[Q\d+\]\]|\*\*.+?\*\*)', text):
            if part.startswith('`'):
                out.append(f'<code>{E(part[1:-1])}</code>')
            elif part.startswith('[[Q'):
                number = int(part[3:-2])
                out.append(f'<a href="{E(self.link(number), quote=True)}">Q{number}</a>')
            elif part.startswith('**'):
                out.append(f'<strong>{self.inline(part[2:-2])}</strong>')
            else:
                out.append(E(part))
        # Space text nodes only, never attribute values.
        return ''.join(piece if piece.startswith('<') else space(piece) for piece in re.split(r'(<[^>]+>)', ''.join(out)))

    def blocks(self, text: str) -> str:
        lines, out, n = text.split('\n'), [], 0
        while n < len(lines):
            line = lines[n]
            if not line.strip():
                n += 1
            elif line.startswith('```'):
                end = lines.index('```', n + 1)
                kind, _, header = line[3:].partition(' ')
                self.count += 1
                key = f'{self.key}-f{self.count}'
                out.append(draw(header, lines[n + 1:end], key) if kind == 'draw' else bits(header, lines[n + 1:end], key, self.lang))
                n = end + 1
            elif line.startswith('### '):
                out.append(f'<h3>{self.inline(line[4:])}</h3>')
                n += 1
            elif line.startswith('|'):
                rows = []
                while n < len(lines) and lines[n].startswith('|'):
                    rows.append([cell.strip() for cell in lines[n].strip().strip('|').split('|')])
                    n += 1
                head, body = rows[0], rows[2:]
                if any(len(row) != len(head) for row in rows):
                    raise ValueError(f'{self.key}: uneven table near {head}')
                label = '可橫向捲動的表格' if self.lang == 'zh' else 'Scrollable table'
                out.append(f'<div class="qr-table qv-table" tabindex="0" role="region" aria-label="{label}"><table><thead><tr>'
                           + ''.join(f'<th scope="col">{self.inline(cell)}</th>' for cell in head) + '</tr></thead><tbody>'
                           + ''.join('<tr>' + ''.join((f'<th scope="row">{self.inline(cell)}</th>' if not i else f'<td>{self.inline(cell)}</td>')
                                                      for i, cell in enumerate(row)) + '</tr>' for row in body) + '</tbody></table></div>')
            elif re.match(r'(?:- |\d+\. )', line):
                tag, items = ('ul', []) if line.startswith('- ') else ('ol', [])
                while n < len(lines) and re.match(r'- ' if tag == 'ul' else r'\d+\. ', lines[n]):
                    items.append(f'<li>{self.inline(lines[n].split(" ", 1)[1])}</li>')
                    n += 1
                out.append(f'<{tag}>{"".join(items)}</{tag}>')
            else:
                paragraph = []
                while n < len(lines) and lines[n].strip() and not re.match(r'(?:```|### |\||- |\d+\. )', lines[n]):
                    paragraph.append(lines[n].strip())
                    n += 1
                out.append(f'<p>{self.inline(("" if self.lang == "zh" else " ").join(paragraph))}</p>')
        return '\n'.join(out)


def _range(pages: list[int]) -> str:
    return str(pages[0]) if pages[0] == pages[1] else f'{pages[0]}–{pages[1]}'


def source_line(question: dict, lang: str, figure_link) -> str:
    """One line per question, in document order; every figure has its own printed pages and links to its field guide."""
    zh = lang == 'zh'
    documents: dict = {}
    for item in sorted(question['sources'], key=lambda item: ('BNP'.index(item['doc']), item['printed'], item['figures'])):
        pages = f'（{_range(item["printed"])} 頁）' if zh else f' (p. {_range(item["printed"])})'
        label = ''
        if item['figures']:
            label = 'Figure ' + _range([item['figures'][0], item['figures'][-1]])
            target = figure_link(f'{item["doc"]}{item["figures"][0]}')
            label = ' ' + (f'<a href="{E(target, quote=True)}">{label}</a>' if target else label)
        documents.setdefault(item['doc'], []).append(f'§{item["section"]}{label}{pages}')
    body = ('；' if zh else '; ').join(f'{SOURCES[doc][0]} ' + ('、' if zh else ', ').join(parts) for doc, parts in documents.items())
    return f'<p class="qv-source">{"來源：" if zh else "Sources: "}{body}</p>'


def badge(question: dict) -> str:
    numbers = [question['id'], *question['merged']]
    return ' · '.join(f'Q{number}' for number in numbers)


def question_html(question: dict, lang: str, detailed: bool, link, figure_link, detail_url: str, local: range) -> str:
    """local: the numbers that belong to this volume. Merged numbers from another volume keep their anchor over there."""
    qid = f'q-{question["id"]:03d}'
    writer = Writer(lang, link, f'{qid}-{"d" if detailed else lang}')
    anchors = ''.join(f'<span class="qv-anchor" id="q-{number:03d}"></span>' for number in question['merged'] if number in local)
    out = [f'<article class="qv-question" id="{qid}" data-question="{question["id"]}" data-merged="{" ".join(map(str, question["merged"]))}">{anchors}'
           f'<h2><span class="qv-number">{badge(question)}</span>{E(space(question["title"][lang == "en"]) if lang == "zh" else question["title"][1])}</h2>',
           writer.blocks(question['body']['detail' if detailed else lang])]
    if not detailed:
        out.append(f'<p class="qv-more"><a href="{E(detail_url, quote=True)}#{qid}">' + ('看完整推導、圖和算例' if lang == 'zh' else 'Full explanation with figures (Chinese)') + '</a></p>')
    out.append(source_line(question, lang, figure_link))
    return '\n'.join(out + ['</article>'])


def volume_html(volume: dict, lang: str, detailed: bool, link, figure_link, detail_url: str, local: range, moved: dict) -> str:
    """moved: this volume's numbers that were merged into a question of another volume, as {number: new number}."""
    zh = lang == 'zh'
    edition = ('詳細版' if detailed else '重點版') if zh else 'Key points'
    note = ('數值例子都是教學用的假設值，不是量測結果；尾碼 h 是十六進位，b 是二進位。Status 寫成 SCT/SC，例如 1/02h。來源標的是文件上印的頁碼，Base 2.4 的 PDF 頁碼要再加 26。' if zh else
            'Number examples are teaching values, not measurements. h marks hexadecimal and b binary; a status is written SCT/SC, such as 1/02h. Sources give printed page numbers; add 26 for the PDF page in Base 2.4.')
    out = [f'<header><p class="qv-edition">{("NVMe 自問自答題庫 · " if zh else "NVMe self-study bank · ") + edition}</p>'
           # The site layout already prints a post's title.
           + (f'<h1>{E(volume["title"][0])}</h1>' if detailed else '')
           + f'<p class="qv-intro">{writer_inline(volume["intro"][0 if zh else 1], lang)}</p><p class="qv-note">{E(note)}</p></header>',
           f'<nav class="qv-list" id="question-index" aria-label="{"本冊題目" if zh else "Questions in this volume"}"><ol>']
    for question in volume['questions']:
        title = space(question['title'][0]) if zh else question['title'][1]
        out.append(f'<li><a href="#q-{question["id"]:03d}"><span class="qv-number">Q{question["id"]}</span>{E(title)}</a></li>')
    out.append('</ol></nav>')
    out += [question_html(question, lang, detailed, link, figure_link, detail_url, local) for question in volume['questions']]
    if moved:
        rows = ''.join(f'<li id="q-{old:03d}">Q{old} → <a href="{E(link(new), quote=True)}">Q{new}</a></li>' for old, new in sorted(moved.items()))
        out.append(f'<section class="qv-moved"><h2>{"併到其他冊的題目" if zh else "Questions merged into other volumes"}</h2><ul>{rows}</ul></section>')
    return '\n'.join(out)


def writer_inline(text: str, lang: str) -> str:
    return Writer(lang, lambda number: f'#q-{number:03d}', 'intro').inline(text)


# ---- source evidence ---------------------------------------------------------------------------------------------

def _digest(text: str) -> str:
    return hashlib.sha256(re.sub(r'\s+', ' ', text).strip().encode()).hexdigest()


def outline() -> dict:
    """Every cited place of every volume in this format, as "B §3.5.4 F57 73-73"."""
    places: dict = {}
    for slug in slugs():
        for question in load(slug)['questions']:
            for item in question['sources']:
                places.setdefault(f'{item["doc"]} §{item["section"]} F{",".join(map(str, item["figures"]))} {_range(item["pdf"])}', item)
    return places


def verify(pages_of: dict[str, list[str]]) -> dict:
    """Check each place against the PDF text: figure captions on the cited pages, section headings at or before them."""
    found = {}
    for label, item in sorted(outline().items()):
        pages = pages_of[item['doc']]
        numbers = list(range(item['pdf'][0], item['pdf'][1] + 1))
        for figure in item['figures']:
            if not any(re.search(rf'Figure\s+{figure}\s*:', pages[n - 1]) for n in numbers):
                raise ValueError(f'{label}: Figure {figure} is not on PDF pages {numbers}')
        section = re.escape(item['section'])
        # Level-4 headings lose their numbers in the extracted text; their parent section is checked instead.
        parent = re.escape('.'.join(item['section'].split('.')[:3]))
        heading = [n for n, page in enumerate(pages, 1) if n > 25 and re.search(rf'^\s*(?:{section}|{parent})\s+[A-Za-z]', page, re.M)]
        if item['doc'] == 'B' and (not heading or min(heading) > item['pdf'][1]):
            raise ValueError(f'{label}: section heading not found up to PDF page {item["pdf"][1]}')
        found[label] = _digest('\f'.join(pages[n - 1] for n in numbers))
    return found


def check_evidence() -> int:
    stored = json.loads(EVIDENCE.read_text(encoding='utf-8'))
    expected = set(outline())
    if set(stored['places']) != expected:
        raise ValueError('Volume sources changed; verify them against the PDFs with nvme_qa_sources.py --source-dir ... --refresh')
    return len(expected)
