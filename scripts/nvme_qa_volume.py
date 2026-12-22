"""Question-bank volumes written as one content file each (from 2026-12-19).

`.ai/nvme-question-bank/volumes/<slug>.md` holds every question in these blocks, always in this order:

    --- zh, --- en    the key edition (Pages posts): three paragraphs each, answer / why / easily confused
    --- answer        optional: a fuller Chinese answer for the detailed edition (otherwise its first zh paragraph)
    --- figures       one line per place the answer is read from: SOURCE | where to look | what it tells you
    --- explain       the Chinese explanation in the detailed edition (standalone HTML)
    --- confuse       one line per mix-up: what people assume | what is true

SOURCE reads "B §3.5.4 111-112" or "B §3.1.4 F57 73": source letter, section, figures, printed pages. The
explanation is a small Markdown subset plus two figure fences, so figures stay text in the repository:

    ```bits CAPTION          one register row; each line is "31:24 NAME VALUE" or "0 NAME VALUE"
    ```draw WIDTH HEIGHT | ALT TEXT
    box ID X Y W H "line 1\\nline 2" [soft|accent|dash]
    line X1 Y1 X2 Y2 [X3 Y3 ...] [arrow|both] [dash] [accent|muted]     both: a head at each end
    text X Y "line 1\\nline 2" [start|middle|end] [muted|strong|accent] [small]
    caption ...
    ```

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
        fields, *parts = re.split(r'^--- (zh|en|answer|figures|explain|confuse)\n', rest, flags=re.M)
        info = dict(line.split(': ', 1) for line in fields.strip().split('\n'))
        body = dict(zip(parts[::2], (part.strip('\n') for part in parts[1::2])))
        if set(body) - {'answer'} != {'zh', 'en', 'figures', 'explain', 'confuse'}:
            raise ValueError(f'{slug} Q{first}: needs zh, en, figures, explain and confuse')
        key = {lang: body[lang].split('\n\n') for lang in ('zh', 'en')}
        if any(len(parts) != 3 for parts in key.values()):
            raise ValueError(f'{slug} Q{first}: a key answer is three paragraphs: answer, why, easily confused')
        if rest.count('**') > 2 or re.search(r'^(?:- |\d+\. )?\*\*', rest, re.M):
            raise ValueError(f'{slug} Q{first}: one bold sentence per question at most, never as the opening of a paragraph or item')
        figures = [[cell.strip() for cell in line.split(' | ')] for line in body['figures'].split('\n')]
        confuse = [[cell.strip() for cell in line.split(' | ')] for line in body['confuse'].split('\n')]
        if any(len(row) != 3 for row in figures) or any(len(row) != 2 for row in confuse):
            raise ValueError(f'{slug} Q{first}: figures take three cells and confuse two')
        numbers = [int(value) for value in first.split()]
        questions.append(dict(id=numbers[0], merged=numbers[1:], title=(info['zh'], info['en']), key=key,
                              answer=body.get('answer', key['zh'][0]), explain=body['explain'],
                              sources=[parse_source(row[0]) for row in figures], figures=[row[1:] for row in figures], confuse=confuse))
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
            style = [word for word in args if not re.fullmatch(r'-?[\d.]+', word)]
            numbers = args[:len(args) - len(style)]
            if len(numbers) < 4 or len(numbers) % 2 or numbers + style != args or set(style) - {'arrow', 'both', 'dash', 'accent', 'muted'}:
                raise ValueError(f'Unreadable line: {line!r}')
            tone = next((s for s in style if s in ('accent', 'muted')), 'ink')
            end = f' marker-end="url(#{key}-{tone})"' if {'arrow', 'both'} & set(style) else ''
            end += f' marker-start="url(#{key}-{tone})"' if 'both' in style else ''
            path = ' L'.join(f'{x} {y}' for x, y in zip(numbers[::2], numbers[1::2]))
            parts.append(f'<path d="M{path}" class="qv-line qv-l-{tone}{" qv-dashed" if "dash" in style else ""}"{end}/>')
        elif kind == 'text':
            x, y, text, *style = args
            anchor = next((s for s in style if s in ('start', 'middle', 'end')), 'start')
            tone = ' '.join('qv-' + s for s in style if s in ('muted', 'strong', 'accent', 'small'))
            parts.append(_lines(float(x), float(y), text, anchor, f'qv-text {tone}'.strip()))
        else:
            raise ValueError(f'Unknown drawing command: {line!r}')
    figure = _svg(width, height, alt.strip(), parts, caption, key)
    return figure.replace('orient="auto"', 'orient="auto-start-reverse"') if 'marker-start' in figure else figure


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
                # Each cell names its column, so a phone can show a row as lines of "column: content".
                names = [E(space(cell), quote=True) for cell in head]
                out.append(f'<div class="qr-table qv-table qv-rows" tabindex="0" role="region" aria-label="{label}"><table><thead><tr>'
                           + ''.join(f'<th scope="col">{self.inline(cell)}</th>' for cell in head) + '</tr></thead><tbody>'
                           + ''.join('<tr>' + ''.join((f'<th scope="row" data-label="{name}">{self.inline(cell)}</th>' if not i else
                                                       f'<td data-label="{name}">{self.inline(cell)}</td>')
                                                      for i, (name, cell) in enumerate(zip(names, row))) + '</tr>' for row in body) + '</tbody></table></div>')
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


def place(item: dict, lang: str, figure_link, document: bool) -> str:
    """One cited place, such as "Base 2.4 Figure 41（63 頁）"; a figure links to its field guide when there is one."""
    label = f'§{item["section"]}'
    if item['figures']:
        label = 'Figure ' + _range([item['figures'][0], item['figures'][-1]])
        target = figure_link(f'{item["doc"]}{item["figures"][0]}')
        label = f'<a href="{E(target, quote=True)}">{label}</a>' if target else label
    pages = f'（{_range(item["printed"])} 頁）' if lang == 'zh' else f' (p. {_range(item["printed"])})'
    return (SOURCES[item['doc']][0] + ' ' if document else '') + label + pages


def source_line(question: dict, lang: str, figure_link) -> str:
    zh, documents = lang == 'zh', {}
    for item in question['sources']:
        documents.setdefault(item['doc'], []).append(place(item, lang, figure_link, False))
    body = ('；' if zh else '; ').join(f'{SOURCES[doc][0]} ' + ('、' if zh else ', ').join(parts) for doc, parts in documents.items())
    return f'<p class="qv-source">{"答案來自：" if zh else "Read from: "}{body}</p>'


# Every question has the same parts in the same order (user decision, 2026-12-19).
KEY_PARTS = {'zh': ('答案', '原因', '容易搞混'), 'en': ('Answer', 'Why', 'Easily confused')}
DETAIL_PARTS = ('答案', '答案在哪幾張圖表', '解說', '容易搞混')


def _table(head: tuple, rows: list[list[str]]) -> str:
    """The two fixed tables. Every cell names its column, so a phone can show a row as a short labelled list."""
    body = ''.join('<tr>' + f'<th scope="row" data-label="{head[0]}">{row[0]}</th>'
                   + ''.join(f'<td data-label="{name}">{cell}</td>' for name, cell in zip(head[1:], row[1:])) + '</tr>' for row in rows)
    return ('<div class="qr-table qv-table qv-stack"><table><thead><tr>'
            + ''.join(f'<th scope="col">{cell}</th>' for cell in head) + f'</tr></thead><tbody>{body}</tbody></table></div>')


def badge(question: dict) -> str:
    numbers = [question['id'], *question['merged']]
    return ' · '.join(f'Q{number}' for number in numbers)


def question_html(question: dict, lang: str, detailed: bool, link, figure_link, detail_url: str, local: set) -> str:
    """local: the numbers that belong to this volume. Merged numbers from another volume keep their anchor over there."""
    qid = f'q-{question["id"]:03d}'
    writer = Writer(lang, link, f'{qid}-{"d" if detailed else lang}')
    anchors = ''.join(f'<span class="qv-anchor" id="q-{number:03d}"></span>' for number in question['merged'] if number in local)
    out = [f'<article class="qv-question" id="{qid}" data-question="{question["id"]}" data-merged="{" ".join(map(str, question["merged"]))}">{anchors}'
           f'<h2><span class="qv-number">{badge(question)}</span>{E(space(question["title"][lang == "en"]) if lang == "zh" else question["title"][1])}</h2>',
           ]
    if detailed:
        sections = (f'<div class="qv-answer">{writer.blocks(question["answer"])}</div>',
                    _table(('圖表或章節', '看哪裡', '讀出什麼'), [[place(item, 'zh', figure_link, True), *map(writer.inline, row)]
                                                     for item, row in zip(question['sources'], question['figures'])]),
                    writer.blocks(question['explain']),
                    _table(('容易以為', '其實'), [[writer.inline(cell) for cell in row] for row in question['confuse']]))
        out += [f'<section><h3>{title}</h3>{section}</section>' for title, section in zip(DETAIL_PARTS, sections)]
    else:
        out += [f'<h3>{title}</h3><p>{writer.inline(text)}</p>' for title, text in zip(KEY_PARTS[lang], question['key'][lang])]
        out.append(source_line(question, lang, figure_link))
        out.append(f'<p class="qv-more"><a href="{E(detail_url, quote=True)}#{qid}">' + ('看詳細版的圖表和解說' if lang == 'zh' else 'Detailed explanation with figures (Chinese)') + '</a></p>')
    return '\n'.join(out + ['</article>'])


def volume_html(volume: dict, lang: str, detailed: bool, link, figure_link, detail_url: str, local: set, moved: dict) -> str:
    """moved: this volume's numbers that were merged into a question of another volume, as {number: new number}."""
    zh = lang == 'zh'
    edition = ('詳細版' if detailed else '重點版') if zh else 'Key points'
    note = ('undefined 表示規格沒有規定結果。頁碼是文件上印的頁碼，Base 2.4 的 PDF 頁碼要再加 26。' if zh else
            'Undefined means the specification sets no result. Page numbers are the printed ones; add 26 for the PDF page in Base 2.4.')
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


def verify(pages_of: dict[str, list[str]], places: dict | None = None) -> dict:
    """Check each place against the PDF text: figure captions on the cited pages, section headings at or before them."""
    found = {}
    for label, item in sorted((outline() if places is None else places).items()):
        pages = pages_of[item['doc']]
        numbers = list(range(item['pdf'][0], item['pdf'][1] + 1))
        for figure in item['figures']:
            if not any(re.search(rf'Figure\s+{figure}\s*:', pages[n - 1]) for n in numbers):
                raise ValueError(f'{label}: Figure {figure} is not on PDF pages {numbers}')
        section = re.escape(item['section'])
        # Level-4 headings lose their numbers in the extracted text; their parent section is checked instead.
        parent = re.escape('.'.join(item['section'].split('.')[:3]))
        heading = [n for n, page in enumerate(pages, 1) if n > 25 and re.search(rf'^\s*(?:{section}|{parent})\.?\s+[A-Za-z]', page, re.M)]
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
