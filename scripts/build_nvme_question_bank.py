#!/usr/bin/env python3
"""Build the question bank: one page per volume plus an index, in three editions.

Content lives in .ai/nvme-question-bank: volumes/<slug>.md holds the questions (format in nvme_qa_volume.py) and
index.md lists them by work situation:

    # ZH | EN        a situation
    > ZH | EN        one line about it
    ## ZH | EN       a group inside the situation
    12 34 56         question numbers, in reading order
"""
from __future__ import annotations

import argparse
import html
import json
from pathlib import Path
import re
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scripts import nvme_qa_volume as volume_files
from scripts.spec_teaching import specification_badges

ROOT = Path(__file__).resolve().parents[1]
E = html.escape
FIGURES = json.loads((ROOT / '.ai/nvme-quickref/figures.json').read_text(encoding='utf-8'))['figures']
INDEX = ROOT / '.ai/nvme-question-bank/index.md'

# The volumes in reading order, with the numbers each one had in the original list of 328. Questions written later
# (from 329) live wherever their content file says.
ORIGINAL = {
    'initialization': (1, 9), 'queues': (10, 21), 'doorbells': (22, 30), 'commands': (31, 43), 'identify': (44, 53),
    'features': (54, 68), 'logs': (69, 81), 'asynchronous-events': (82, 92), 'errors': (93, 106), 'recovery': (107, 117),
    'format-sanitize': (118, 135), 'firmware-boot': (136, 148), 'self-test': (149, 156), 'namespace-management': (157, 173),
    'reset-shutdown': (174, 187), 'health': (188, 204), 'persistent-events': (205, 216), 'keep-alive': (217, 222),
    'memory': (223, 236), 'security': (237, 245), 'virtualization': (246, 255), 'capacity': (256, 267), 'media': (268, 275),
    'pointers': (276, 285), 'interrupts': (286, 296), 'integration': (297, 320), 'data-io': (321, 328), 'reservations': None,
}
# Every question of this volume moved to another topic; its page only says where.
DISSOLVED = {'integration': ('整合驗證與證據交叉比對', 'Integrated validation and evidence correlation')}
VOLUMES = {slug: volume_files.load(slug) for slug in ORIGINAL if slug not in DISSOLVED and slug in volume_files.slugs()}
QUESTIONS = {q['id']: q for volume in VOLUMES.values() for q in volume['questions']}
MERGED = {old: q['id'] for q in QUESTIONS.values() for old in q['merged']}
HOME = {n: slug for slug, span in ORIGINAL.items() if span for n in range(span[0], span[1] + 1)}
HOME.update({n: slug for slug, volume in VOLUMES.items() for q in volume['questions'] for n in (q['id'], *q['merged']) if n > 328})
EARLY = {'index', 'initialization', 'queues', 'doorbells', 'commands', 'identify', 'features'}


def post_date(slug: str) -> str:
    return '2026-10-01' if slug in EARLY else {'data-io': '2026-10-03', 'reservations': '2026-12-20'}.get(slug, '2026-10-02')


def tr(zh: str, en: str, lang: str) -> str:
    return zh if lang == 'zh' else en


def say(pair: tuple, lang: str) -> str:
    return E(volume_files.space(pair[0]) if lang == 'zh' else pair[1])


def url(slug: str, lang: str = 'zh', detailed: bool = False) -> str:
    if detailed:
        return slug + '.html'
    return '/nvme/question-bank/' + ('' if slug == 'index' else slug + '/') + ('zh-tw' if lang == 'zh' else 'en') + '/'


def link(number: int, lang: str, detailed: bool, here: str = '') -> str:
    home = HOME[number]
    return ('' if home == here else url(home, lang, detailed)) + f'#q-{number:03d}'


def name(slug: str) -> tuple:
    return DISSOLVED.get(slug) or VOLUMES[slug]['title']


def local_numbers(slug: str) -> set[int]:
    return {number for number, home in HOME.items() if home == slug}


# ---- the index -----------------------------------------------------------------------------------------------------

def situations() -> list[dict]:
    """The work situations of index.md; raises when a question is unknown or missing."""
    found, seen = [], set()
    for line in INDEX.read_text(encoding='utf-8').splitlines():
        if line.startswith('# '):
            found.append(dict(title=tuple(line[2:].split(' | ')), note=('', ''), groups=[]))
        elif line.startswith('> '):
            found[-1]['note'] = tuple(line[2:].split(' | '))
        elif line.startswith('## '):
            found[-1]['groups'].append((tuple(line[3:].split(' | ')), []))
        elif line.strip():
            numbers = [int(value) for value in line.split()]
            unknown = [n for n in numbers if n not in QUESTIONS]
            if unknown:
                raise ValueError(f'index.md names questions that do not exist: {unknown}')
            found[-1]['groups'][-1][1].extend(numbers)
            seen.update(numbers)
    missing = sorted(QUESTIONS.keys() - seen)
    if missing:
        raise ValueError(f'index.md leaves out questions: {missing}')
    return found


def index_body(lang: str, detailed: bool) -> str:
    zh = lang == 'zh'
    entry = lambda n: f'<li><a href="{link(n, lang, detailed)}"><span class="qv-number">Q{n}</span>{say(QUESTIONS[n]["title"], lang)}</a></li>'
    out = []
    if detailed:
        out.append('<h1>NVMe 自問自答題庫</h1>')
    out.append('<p class="qv-intro">' + tr(f'{len(QUESTIONS)} 題，依主題分成 {len(VOLUMES)} 冊。每題先給答案，再說明答案寫在規格的哪幾張圖表、為什麼是這樣，最後列出容易搞混的地方。',
                                          f'{len(QUESTIONS)} questions in {len(VOLUMES)} volumes. Each one gives the answer, the reason and what is easily confused.', lang) + '</p>')
    out.append('<div class="qa-controls" hidden><label for="qa-search">' + tr('搜尋全部題目', 'Search all questions', lang) + '</label>'
               '<input type="search" id="qa-search" placeholder="' + tr('Status 名稱、欄位或關鍵字', 'A status name, a field or a keyword', lang) + '">'
               '<output id="qa-count" aria-live="polite"></output></div>')
    out.append('<ol class="qv-results" id="qa-results" hidden>')
    for number in sorted(QUESTIONS):
        question = QUESTIONS[number]
        answer = volume_files.Writer(lang, lambda n: link(n, lang, detailed), f'r{number}').inline(question['key'][lang][0])
        out.append(f'<li class="qa-search-item"><a href="{link(number, lang, detailed)}"><span class="qv-number">{volume_files.badge(question)}</span>{say(question["title"], lang)}</a><p>{answer}</p></li>')
    out.append('</ol><div id="qa-browse">')
    parts = situations()
    out.append('<nav class="qv-jump" aria-label="' + tr('本頁內容', 'On this page', lang) + '"><ul>'
               + ''.join(f'<li><a href="#situation-{n}">{say(part["title"], lang)}</a></li>' for n, part in enumerate(parts, 1))
               + f'<li><a href="#volumes">{tr("照主題找", "By topic", lang)}</a></li></ul></nav>')
    for n, part in enumerate(parts, 1):
        out.append(f'<section class="qv-situation" id="situation-{n}"><h2>{say(part["title"], lang)}</h2><p>{say(part["note"], lang)}</p>')
        for title, numbers in part['groups']:
            out.append(f'<h3>{say(title, lang)}</h3><ul>{"".join(map(entry, numbers))}</ul>')
        out.append('</section>')
    out.append(f'<section class="qv-situation" id="volumes"><h2>{tr("照主題找", "By topic", lang)}</h2><dl>')
    for slug, volume in VOLUMES.items():
        out.append(f'<dt><a href="{url(slug, lang, detailed)}">{say(volume["title"], lang)}</a></dt><dd>{volume_files.writer_inline(volume["intro"][not zh], lang)}</dd>')
    out.append('</dl></section></div><section class="qv-situation"><h2>' + tr('讀的時候要注意', 'While reading', lang) + '</h2><ul><li>'
               + tr('shall 是必須，should 是建議，may 是可以。undefined 表示規格沒有規定結果，不能自己指定一個。',
                    'Shall is a requirement, should a recommendation and may a permission. Undefined means that the specification sets no result.', lang) + '</li><li>'
               + tr('要引用規格時，打開詳細版，照「答案在哪幾張圖表」列的頁碼去看原文。',
                    'To cite the specification, open the detailed Chinese edition and follow the figures and pages it lists.', lang) + '</li><li>'
               + tr('舊題號仍然有效。內容相近的題目已經合併，舊連結會帶到合併後的題目。',
                    'Old numbers still work. Similar questions were merged, and an old link leads to the merged question.', lang) + '</li><li>'
               + tr('範圍是 PCIe SSD 用到的三份規格，不含 NVMe over Fabrics、PCIe Link 與封包細節。',
                    'The scope is the three specifications as used by PCIe SSDs, without NVMe over Fabrics, the PCIe link and packet details.', lang) + '</li></ul></section>')
    return '\n'.join(out)


# ---- pages ---------------------------------------------------------------------------------------------------------

SCRIPT = '''<script>
(function(){
 const id=location.hash.slice(1),old=/^(q-\\d{3})-a-\\d{2}$/.exec(id);
 if(old&&!document.getElementById(id))location.replace('#'+old[1]);
 const toggle=document.querySelector('[data-theme-toggle]'),root=document.documentElement;
 if(toggle)toggle.addEventListener('click',()=>{const dark=root.dataset.theme?root.dataset.theme==='dark':matchMedia('(prefers-color-scheme: dark)').matches;root.dataset.theme=dark?'light':'dark';});
 const input=document.getElementById('qa-search');if(!input)return;
 const list=document.getElementById('qa-results'),browse=document.getElementById('qa-browse'),count=document.getElementById('qa-count');
 const items=[...list.children].map(el=>[el,el.textContent.toLowerCase()]);
 input.closest('.qa-controls').hidden=false;
 function search(){
  const words=input.value.trim().toLowerCase().split(/\\s+/).filter(Boolean);let found=0;
  items.forEach(([el,text])=>{const hit=words.every(word=>text.includes(word));el.hidden=!hit;found+=hit;});
  list.hidden=!words.length;browse.hidden=!!words.length;count.textContent=words.length?found+' / '+items.length:'';
 }
 input.addEventListener('input',search);search();
})();
</script>'''


def nav(slug: str, lang: str, detailed: bool) -> str:
    if slug == 'index':
        items = [(url('index', 'zh'), '重點版'), (url('index', 'en'), 'Key points (English)')] if detailed else [
            ('/DOCS/nvme-question-bank/index.html', tr('詳細版（圖表和解說）', 'Detailed edition (Chinese)', lang)),
            (url('index', 'en' if lang == 'zh' else 'zh'), tr('English', '中文重點版', lang))]
    elif detailed:
        items = [(url('index', 'zh', True), '題庫總索引'), (url(slug, 'zh'), '重點版'), (url(slug, 'en'), 'Key points (English)')]
    else:
        items = [(url('index', lang), tr('題庫總索引', 'Question index', lang)),
                 (f'/DOCS/nvme-question-bank/{slug}.html', tr('詳細版（圖表和解說）', 'Detailed edition (Chinese)', lang)),
                 (url(slug, 'en' if lang == 'zh' else 'zh'), tr('English', '中文重點版', lang))]
    return ('<nav class="qv-top" aria-label="' + tr('題庫與版本', 'Bank and editions', lang) + '">' + ''.join(f'<a href="{u}">{t}</a>' for u, t in items)
            + ('<button type="button" data-theme-toggle>切換明暗</button>' if detailed else '') + '</nav>')


def volume_body(slug: str, lang: str, detailed: bool) -> str:
    def figure_link(key: str) -> str:
        if key not in FIGURES:
            return ''
        group = FIGURES[key]['group']
        return (f'../nvme-quick-reference/{group}.html' if detailed else f'/nvme/figure-reference/{group}/{tr("zh-tw", "en", lang)}/') + f'#figure-{key.lower()}'
    here, local = {q['id'] for q in VOLUMES[slug]['questions']}, local_numbers(slug)
    moved = {old: new for old, new in MERGED.items() if old in local and new not in here}
    return volume_files.volume_html(VOLUMES[slug], lang, detailed, lambda n: link(n, lang, detailed, slug), figure_link,
                                    f'/DOCS/nvme-question-bank/{slug}.html', local, moved)


def dissolved_body(slug: str, lang: str, detailed: bool) -> str:
    """Where each question went, so that old links still arrive somewhere."""
    rows = ''.join(f'<li id="q-{n:03d}">Q{n} → <a href="{link(MERGED[n], lang, detailed)}">Q{MERGED[n]} {say(QUESTIONS[MERGED[n]]["title"], lang)}</a></li>'
                   for n in sorted(local_numbers(slug)))
    return ((f'<h1>{say(name(slug), lang)}</h1>' if detailed else '') + '<p class="qv-intro">'
            + tr('這一冊的題目已經併入其他主題，下面列出每一題的新位置。', 'The questions of this volume now belong to other topics. Their new places are listed here.', lang)
            + f'</p><section class="qv-moved"><ul>{rows}</ul></section>')


def page(slug: str, lang: str, detailed: bool) -> str:
    body = index_body if slug == 'index' else dissolved_body if slug in DISSOLVED else volume_body
    content = body(lang, detailed) if slug == 'index' else body(slug, lang, detailed)
    return '\n'.join(['<div class="nvme-quickref nvme-qa spec-teaching qv" data-spec-series="nvme">', nav(slug, lang, detailed),
                      '<main id="content">', specification_badges(), content, '</main></div>', SCRIPT])


def artifacts() -> dict[Path, str]:
    result = {}
    css = '\n'.join((ROOT / 'assets/css' / f'{part}.css').read_text(encoding='utf-8') for part in ('nvme-quickref', 'nvme-question-bank', 'spec-teaching'))
    for slug in ['index', *(slug for slug in ORIGINAL if slug in VOLUMES or slug in DISSOLVED)]:
        for lang in ('zh', 'en'):
            title = (tr('NVMe 自問自答題庫：總索引', 'NVMe Self-Study Bank: Index', lang) if slug == 'index' else
                     tr('NVMe 自問自答題庫 · ', 'NVMe Self-Study Bank · ', lang) + name(slug)[lang == 'en'])
            front = ('---\nlayout: post\ntitle: ' + json.dumps(title, ensure_ascii=False) + f'\ndate: {post_date(slug)} 00:00:00 +0800\ncategories: [nvme]\npermalink: '
                     + url(slug, lang) + '\nlang: ' + tr('zh-TW', 'en', lang) + ('' if lang == 'en' or slug == 'index' else f'\ndetail: /DOCS/nvme-question-bank/{slug}.html') + '\nnvme_quickref: true\nnvme_qa: true\nspec_teaching: true\nlast_modified_at: 2026-12-20\n---\n\n')
            result[ROOT / '_posts' / f'{post_date(slug)}-nvme-question-bank-{slug}-{tr("zh-tw", "en", lang)}.md'] = front + page(slug, lang, False) + '\n'
        title = 'NVMe 自問自答題庫' + ('' if slug == 'index' else ' · ' + name(slug)[0])
        result[ROOT / 'DOCS/nvme-question-bank' / f'{slug}.html'] = (
            '<!doctype html>\n<html lang="zh-Hant"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
            f'<meta name="color-scheme" content="light dark"><title>{E(title)}</title><style>{css}</style></head><body class="qr-standalone">\n'
            + page(slug, 'zh', True) + '\n</body></html>\n')
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    outputs, drift = artifacts(), []
    for path, content in outputs.items():
        if not args.check:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content, encoding='utf-8')
        elif not path.exists() or path.read_text(encoding='utf-8') != content:
            drift.append(str(path.relative_to(ROOT)))
    if drift:
        raise SystemExit('Question-bank pages differ from their content: ' + ', '.join(drift))
    print(f'{"Verified" if args.check else "Built"} {len(outputs)} pages: {len(QUESTIONS)} questions, {len(VOLUMES)} volumes and an index, 3 editions')


if __name__ == '__main__':
    main()
