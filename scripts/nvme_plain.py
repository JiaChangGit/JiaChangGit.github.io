"""Plain-word editions of the NVMe reports: one file per report, laid over the shared text tables.

Every file in nvme_plain_reports defines REPORT (see base_telemetry.py). Pairs are (Chinese, English).
apply() replaces the opening, cards, module text, walkthroughs, claims and questions of that report;
the reader then uses the plain headings, the numbered main picture and the name tables.
"""
import re
from importlib import import_module
from pathlib import Path

PLAIN = {}


def pair(value):
    return {'zh': value[0], 'en': value[1]}


def load():
    folder = Path(__file__).with_name('nvme_plain_reports')
    for path in sorted(folder.glob('[a-z]*.py')):
        report = import_module('scripts.nvme_plain_reports.' + path.stem).REPORT
        PLAIN[report['id']] = report


def split(rows, width, where):
    out = {'zh': [], 'en': []}
    for row in rows:
        for language, text in zip(('zh', 'en'), row):
            cells = [cell.strip() for cell in text.split('|')]
            if len(cells) != width:
                raise ValueError(f'{where}: {len(cells)} cells instead of {width}: {text}')
            out[language].append(cells)
    return out


def names(report, module, language):
    rows = report['modules'].get(module, {}).get('names', [])
    from scripts.nvme_plain_terms import TERMS
    terms = {**TERMS, **report.get('terms', {})}

    def spell_out(cell):
        def full(match):
            name = terms.get(match[0], ('',))[0]
            if not name or name.lower() in cell.lower():
                return match[0]
            return f'{match[0]} ({name})' if language == 'en' else f'{match[0]}（{name}）'
        return re.sub(r'(?<![A-Za-z0-9])[A-Z][A-Z0-9]{1,9}(?![A-Za-z0-9=]| [A-Z][a-z])', full, cell).replace('） ', '）')
    return [[here, spell_out(name), note] for here, name, note in split(rows, 3, f'{report["id"]} {module} names')[language]]


def apply(reports, modules):
    from scripts.nvme_course_walkthroughs import COURSES
    from scripts.nvme_lessons import LESSONS
    from scripts.nvme_overviews import OVERVIEWS
    from scripts.nvme_reader_context import REPORT_CONTEXT
    from scripts.nvme_report_split import HUB_SUMMARIES
    from scripts.nvme_review_bank import BANK
    load()
    for rid, new in PLAIN.items():
        if 'intro' not in new:  # the sample report keeps its text in the shared tables
            continue
        HUB_SUMMARIES[rid] = new['summary']  # the list page is Chinese only
        REPORT_CONTEXT[rid] = {'intro': pair(new['intro']), 'background': {'zh': [], 'en': []},
                               'axes': {'zh': [(a[0], a[1]) for a in new['axes']], 'en': [(a[2], a[3]) for a in new['axes']]}}
        OVERVIEWS[rid] = {'zh': [p[0] for p in new['why']], 'en': [p[1] for p in new['why']]}
        wanted = {m['id'] for m in modules[rid]}
        if wanted != set(new['modules']):
            raise ValueError(f'{rid}: modules differ: {sorted(wanted ^ set(new["modules"]))}')
        for module in modules[rid]:
            text = new['modules'][module['id']]
            headers = [h.split('|') for h in text['headers']]
            for key in ('title', 'lead', 'example', 'caption'):
                module[key] = pair(text[key])
            module['rows'] = split(text['rows'], len(headers[0]), f'{rid} {module["id"]}')
            lesson = LESSONS[module['id']]
            lesson['headers'] = {'zh': headers[0], 'en': headers[1]}
            if 'reading' in text:
                lesson['reading'] = pair(text['reading'])
            title, steps, outcome = text['course']
            COURSES[module['id']] = {'title': title, 'steps': steps, 'outcome': outcome}
        claims = {c['key']: c for c in reports[rid]['claims'] if not c.get('figure')}
        if set(claims) != set(new['claims']):
            raise ValueError(f'{rid}: claims differ: {sorted(set(claims) ^ set(new["claims"]))}')
        for key, (zh, en) in new['claims'].items():
            claims[key]['zh_tw'], claims[key]['en'] = zh, en
        bank = {q['id'].removeprefix(rid + '-'): q for q in BANK[rid]}
        if set(bank) != set(new['questions']):
            raise ValueError(f'{rid}: questions differ: {sorted(set(bank) ^ set(new["questions"]))}')
        for key, (qz, qe, az, ae) in new['questions'].items():
            bank[key]['question'], bank[key]['answer'] = {'zh': qz, 'en': qe}, {'zh': az, 'en': ae}
