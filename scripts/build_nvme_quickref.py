#!/usr/bin/env python3
"""Build the figure-reading series from .ai/nvme-quickref/: 7 volumes and an index, 3 editions (--check compares only)."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scripts import build_nvme_question_bank as bank
from scripts import nvme_figure_volume as figures
from scripts import nvme_qa_volume as base
from scripts.build_nvme_question_bank import SCRIPT, say, tr
from scripts.spec_teaching import specification_badges

ROOT = Path(__file__).resolve().parents[1]
DATE = '2026-09-29'
VOLUMES = {slug: figures.load(slug) for slug in figures.SLUGS}
SITUATIONS = {situation['id']: situation for volume in VOLUMES.values() for situation in volume['situations']}
HOME = {name: slug for slug, volume in VOLUMES.items() for name in (situation['id'] for situation in volume['situations'])}
E = base.E

# Which interface answers which kind of question. The last cell names a situation that uses it.
INTERFACES = (
    (('Identify', '能力、識別、資料格式和限制', 'Capabilities, identity, formats and limits'), 'identify-01'),
    (('Controller 的暫存器（CAP、CC、CSTS）', '能不能啟用、設定了什麼、現在的狀態', 'Whether the controller can be enabled, what was chosen, its present state'), 'init-03'),
    (('PCIe 設定空間', 'BAR、記憶體存取、link 的寬度和速度、MSI-X', 'BARs, memory access, link width and speed, MSI-X'), 'init-04'),
    (('Get Features', '目前、預設、保存的設定，以及能不能改', 'Present, default and saved settings, and whether they can be changed'), 'features-01'),
    (('Get Log Page', '健康、累計數字、事件和進度', 'Health, counters, events and progress'), 'logs-01'),
    (('CQE 的 Status', '一筆命令有沒有成功、錯在哪一類', 'Whether one command succeeded and what kind of error it met'), 'command-02'),
)
INTERFACE_EN = {'Controller 的暫存器（CAP、CC、CSTS）': 'Controller properties (CAP, CC, CSTS)', 'PCIe 設定空間': 'PCIe configuration space', 'CQE 的 Status': 'Status in the CQE'}


def url(slug: str, lang: str = 'zh', detailed: bool = False) -> str:
    if detailed:
        return slug + '.html'
    return '/nvme/figure-reference/' + ('' if slug == 'index' else slug + '/') + tr('zh-tw', 'en', lang) + '/'


def links(here: str, lang: str, detailed: bool) -> dict:
    def situation(name: str) -> tuple[str, str]:
        home = HOME[name]
        own = figures.label(VOLUMES[home], name, lang)
        if home == here:
            return f'#exercise-{name}', own
        return url(home, lang, detailed) + f'#exercise-{name}', tr(f'「{VOLUMES[home]["title"][0]}」{own}', f'{own} of “{VOLUMES[home]["title"][1]}”', lang)

    def figure(key: str, inside: str = '') -> str:
        """The place that explains a figure, or nothing when the reader is already there."""
        row = figures.FIGURES.get(key)
        if not row or VOLUMES[row['group']]['home'].get(key) == inside:
            return ''
        return ('' if row['group'] == here else url(row['group'], lang, detailed)) + f'#figure-{key.lower()}'

    def question(number: int) -> str:
        return ('../nvme-question-bank/' if detailed else '') + bank.link(number, lang, detailed)
    return dict(situation=situation, figure=figure, question=question, detail=f'/DOCS/nvme-quick-reference/{here}.html')


def index_body(lang: str, detailed: bool) -> str:
    zh, route = lang == 'zh', links('index', lang, detailed)
    entry = lambda name, text: f'<li><a href="{route["situation"](name)[0]}"><span class="qv-number">{figures.label(VOLUMES[HOME[name]], name, lang)}</span>{text}</a></li>'
    figure_name = lambda key: f'{base.SOURCES[key[0]][0]} Figure {figures.FIGURES[key]["number"]}'
    figure_title = lambda row: E(base.space(row['zh']) if zh else row['title'])
    ordered = sorted(figures.FIGURES, key=lambda key: ('BNP'.index(key[0]), int(key[1:])))
    out = ['<h1>NVMe 圖表判讀與情境練習</h1>'] if detailed else []
    out.append('<p class="qv-intro">' + tr(f'題庫講觀念，這裡練習讀圖表：遇到一個狀況，該翻開規格的哪張圖、看哪個欄位、能得到什麼結論。共 {len(SITUATIONS)} 個情境、{len(figures.FIGURES)} 張常用圖表，分成 {len(VOLUMES)} 冊。',
                                          f'The question bank explains concepts. This series practises reading figures: which one to open, which field to read and what follows from it. {len(SITUATIONS)} situations and {len(figures.FIGURES)} figures in {len(VOLUMES)} volumes.', lang) + '</p>')
    out.append('<div class="qa-controls" hidden><label for="qa-search">' + tr('搜尋情境、欄位或圖號', 'Search situations, fields or figure numbers', lang) + '</label>'
               '<input type="search" id="qa-search" placeholder="' + tr('例如 MDTS、Figure 338、沒有中斷', 'For example MDTS, Figure 338, interrupt', lang) + '">'
               '<output id="qa-count" aria-live="polite"></output></div><ol class="qv-results" id="qa-results" hidden>')
    for name, situation in SITUATIONS.items():
        writer = figures.Writer(lang, route['question'], route['situation'], f'r-{name}')
        out.append(f'<li class="qa-search-item"><a href="{route["situation"](name)[0]}"><span class="qv-number">{tr("情境", "Situation", lang)}</span>{say(situation["title"], lang)}</a><p>{writer.inline(situation["key"][lang][0])}</p></li>')
    for key in ordered:
        row = figures.FIGURES[key]
        out.append(f'<li class="qa-search-item"><a href="{route["figure"](key)}"><span class="qv-number">Figure {row["number"]}</span>{figure_title(row)}</a><p>{figure_name(key)} · {E(" · ".join(row["tags"]))}</p></li>')
    out.append('</ol><div id="qa-browse"><nav class="qv-jump" aria-label="' + tr('本頁內容', 'On this page', lang) + '"><ul>'
               + ''.join(f'<li><a href="#{anchor}">{text}</a></li>' for anchor, text in (
                   ('exercise-index', tr('從情境找', 'By situation', lang)), ('interfaces', tr('該問哪個介面', 'Which interface to ask', lang)), ('figure-index', tr('照圖號找', 'By figure number', lang)))) + '</ul></nav>')
    out.append(f'<section class="qv-situation" id="exercise-index"><h2>{tr("從情境找", "By situation", lang)}</h2>')
    for slug, volume in VOLUMES.items():
        out.append(f'<h3><a href="{url(slug, lang, detailed)}">{say(volume["title"], lang)}</a></h3><ul>' + ''.join(entry(s['id'], say(s['title'], lang)) for s in volume['situations']) + '</ul>')
    out.append(f'</section><section class="qv-situation" id="interfaces"><h2>{tr("該問哪個介面", "Which interface to ask", lang)}</h2><p>'
               + tr('同一個問題，問錯介面就得不到答案。先決定要問誰，再去找圖。', 'A question put to the wrong interface has no answer. Choose the interface first, then the figure.', lang) + '</p>')
    out.append(base._table((tr('介面', 'Interface', lang), tr('能回答什麼', 'What it answers', lang), tr('用到它的情境', 'A situation that uses it', lang)),
                           [[E(base.space(names[0]) if zh else INTERFACE_EN.get(names[0], names[0])), E(base.space(names[1]) if zh else names[2]),
                             f'<a href="{route["situation"](name)[0]}">{say(SITUATIONS[name]["title"], lang)}</a>'] for names, name in INTERFACES]))
    out.append(f'</section><section class="qv-situation" id="figure-index"><h2>{tr("照圖號找", "By figure number", lang)}</h2>')
    for letter in 'BNP':
        rows = ''.join(f'<li><a href="{route["figure"](key)}"><span class="qv-number">Figure {figures.FIGURES[key]["number"]}</span>{figure_title(figures.FIGURES[key])}</a></li>' for key in ordered if key[0] == letter)
        out.append(f'<h3>{base.SOURCES[letter][0]}</h3><ul>{rows}</ul>')
    out.append('</section></div>')
    return '\n'.join(out)


def nav(slug: str, lang: str, detailed: bool) -> str:
    other, detail = tr('en', 'zh', lang), f'/DOCS/nvme-quick-reference/{slug}.html'
    if detailed:
        items = ([] if slug == 'index' else [(url('index', 'zh', True), '圖表總索引')]) + [(url(slug, 'zh'), '重點版'), (url(slug, 'en'), 'Key points (English)')]
    else:
        items = ([] if slug == 'index' else [(url('index', lang), tr('圖表總索引', 'Figure index', lang))]) + [
            (detail, tr('詳細版（主圖和解說）', 'Detailed edition (Chinese)', lang)), (url(slug, other), tr('English', '中文重點版', lang))]
    items.append(('../nvme-question-bank/index.html' if detailed else bank.url('index', lang), tr('題庫', 'Question bank', lang)))
    return ('<nav class="qv-top" aria-label="' + tr('系列與版本', 'Series and editions', lang) + '">' + ''.join(f'<a href="{address}">{text}</a>' for address, text in items)
            + ('<button type="button" data-theme-toggle>切換明暗</button>' if detailed else '') + '</nav>')


def page(slug: str, lang: str, detailed: bool) -> str:
    content = index_body(lang, detailed) if slug == 'index' else figures.volume_html(VOLUMES[slug], lang, detailed, links(slug, lang, detailed))
    return '\n'.join(['<div class="nvme-quickref nvme-qa spec-teaching qv" data-spec-series="nvme">', nav(slug, lang, detailed),
                      '<main id="content">', specification_badges(), content, '</main></div>', SCRIPT])


def artifacts() -> dict[Path, str]:
    result = {}
    css = '\n'.join((ROOT / 'assets/css' / f'{part}.css').read_text(encoding='utf-8') for part in ('nvme-quickref', 'nvme-question-bank', 'spec-teaching'))
    for slug in ('index', *VOLUMES):
        for lang in ('zh', 'en'):
            title = (tr('NVMe 圖表判讀與情境練習：總索引', 'NVMe Figures and Situations: Index', lang) if slug == 'index' else
                     tr('NVMe 圖表判讀與情境練習 · ', 'NVMe Figures and Situations · ', lang) + VOLUMES[slug]['title'][lang == 'en'])
            front = ('---\nlayout: post\ntitle: ' + json.dumps(title, ensure_ascii=False) + f'\ndate: {DATE} 09:00:00 +0800\ncategories: [nvme]\npermalink: {url(slug, lang)}\nlang: '
                     + tr('zh-TW', 'en', lang) + ('' if lang == 'en' or slug == 'index' else f'\ndetail: /DOCS/nvme-quick-reference/{slug}.html') + '\nnvme_quickref: true\nnvme_qa: true\nspec_teaching: true\nlast_modified_at: 2026-12-20\n---\n\n')
            result[ROOT / '_posts' / f'{DATE}-nvme-figure-reference-{slug}-{tr("zh-tw", "en", lang)}.md'] = front + page(slug, lang, False) + '\n'
        title = 'NVMe 圖表判讀與情境練習' + ('' if slug == 'index' else ' · ' + VOLUMES[slug]['title'][0])
        result[ROOT / 'DOCS/nvme-quick-reference' / f'{slug}.html'] = (
            '<!doctype html>\n<html lang="zh-Hant"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
            f'<meta name="color-scheme" content="light dark"><title>{E(title)}</title><style>{css}</style></head><body class="qr-standalone">\n'
            + page(slug, 'zh', True) + '\n</body></html>\n')
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    outputs, drift = artifacts(), []
    for path, content in outputs.items():
        if not args.check:
            path.write_text(content, encoding='utf-8')
        elif not path.exists() or path.read_text(encoding='utf-8') != content:
            drift.append(str(path.relative_to(ROOT)))
    if drift:
        print('Out of date, run scripts/build_nvme_quickref.py: ' + ', '.join(drift))
        return 1
    print(f'{"Verified" if args.check else "Built"} {len(outputs)} pages: {len(SITUATIONS)} situations, {len(figures.FIGURES)} figures, {len(VOLUMES)} volumes and an index, 3 editions')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
