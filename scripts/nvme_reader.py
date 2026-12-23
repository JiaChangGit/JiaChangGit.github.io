"""Reader-oriented editions, with one home for each source-backed conclusion.

The HTML course exposes the mechanism progressively. The paired posts explain the overall flow and representative cases before
directing the reader to the specification.
"""
from __future__ import annotations

import html
import re
from difflib import SequenceMatcher
from pathlib import Path
from scripts.nvme_lessons import LESSONS
from scripts.spec_teaching import SERIES_REPORTS, specification_badges
from scripts.nvme_plain_language import chinese
from scripts.nvme_plain import PLAIN, names as plain_names

ROOT = Path(__file__).resolve().parents[1]


def esc(value):
    return html.escape(str(value), quote=False)


def pair(language, zh, en):
    return en if language == "en" else zh


def text_key(language):
    return "en" if language == "en" else "zh_tw"


def similar(left, right):
    def norm(value):
        return re.sub(r"[\W_]+", "", value.casefold())
    a, b = norm(left), norm(right)
    return bool(a and b) and (a in b or b in a or SequenceMatcher(None, a, b).ratio() > .76)


class Reading:
    def __init__(self, report_id, report, claims, figures, modules, language, tutorial, api):
        self.id, self.report, self.claims = report_id, report, claims
        self.figures, self.modules = figures, modules
        self.all_modules = modules
        if not tutorial:
            selected = POST_MODULES.get(report_id)
            self.modules = [m for m in modules if not selected or m['id'] in selected]
        if tutorial and report_id == 'admin-io-spec-walkthrough':
            from scripts.nvme_admin_io_deep_course import ORDER
            self.modules = sorted(modules,key=lambda m: ORDER.index(m['id'].removeprefix('adminio-')))
        self.lang, self.tutorial, self.api = language, tutorial, api
        self.by_id = {c["id"]: c for c in claims}
        self.used_claims, self.used_figures = set(), set()
        self.detail_homes = {}
        self.used_guides = set()
        self.figure_label = None
        self.figure_paragraph_no = 0
        # Approved shared teaching articles remind readers at the first two uses.
        self.term_note_counts = {}
        self.section_no = 0
        self.section_paragraph_no = 0
        self.axis_no = 0
        self.axis_paragraph_no = 0
        self.term_sources = dict(api.REPORT_GLOSSARIES[report_id])
        if report_id == 'nvm-command-set-1.3':
            from scripts.nvme_nvmcs_figures import TERMS
            self.term_sources.update({t: '' for t in TERMS})
        elif report_id in {'base-boot-partitions','base-telemetry','base-sanitize'}:
            from scripts.nvme_bts_terms import TERMS
            self.term_sources.update({t: '' for t in TERMS})
        self.definitions = {}
        for term in set(self.term_sources) | set(api.TERM_LIBRARY):
            definition = api.report_term_definition(term, report_id, language, api.term_definition)
            if not any(s in definition for s in ("這是本 Figure", "A source field label", "來源定義尚未", "source-located field", "依本 Figure 上方", "interpret within this Figure")):
                self.definitions[term] = definition

        from scripts.nvme_reader_terms import definitions
        self.definitions.update(definitions(report_id, language))
        if report_id in PLAIN:
            from scripts.nvme_plain_terms import definitions as plain_definitions
            self.definitions.update(plain_definitions(language, PLAIN[report_id].get('terms')))

    def terms(self, value, extra=()):
        candidates = dict(self.definitions)
        for term, definition in extra:
            if not any(s in definition for s in ("這是本 Figure", "A source field label", "相關欄位", "Related fields", "依本 Figure 上方", "interpret within this Figure")):
                candidates.setdefault(term, definition)
        notes = []
        grouped = {}
        for term in sorted(candidates, key=lambda t: (-len(t), t)):
            pattern = r'(?<![A-Za-z0-9])' + re.escape(term) + (r'(?=\d|\b)' if term == 'CDW' else r'(?![A-Za-z0-9])')
            term_key = term.casefold()
            case_insensitive = {
                'Host', 'logical block', 'metadata', 'Dword', 'token bucket',
                'index', 'offset', 'index-offset', 'zero-based', 'word',
                'page offset', 'bit range', 'raw value',
            }
            limit = 2 if self.id in SERIES_REPORTS else 1
            if self.term_note_counts.get(term_key, 0) >= limit or not re.search(pattern, value, re.I if term in case_insensitive else 0):
                continue
            definition = candidates[term]
            self.term_note_counts[term_key] = self.term_note_counts.get(term_key, 0) + 1
            grouped.setdefault(definition, []).append(term)
        for definition, terms in grouped.items():
            notes.append(f'<div><dt>{esc(" / ".join(terms))}</dt><dd>{esc(definition)}</dd></div>')
        if not notes:
            return ""
        return '<dl class="term-note" aria-label="' + pair(self.lang, "本段名詞", "Terms in this passage") + '">' + "".join(notes) + '</dl>'

    def begin_section(self, number):
        self.section_no = int(number)
        self.section_paragraph_no = 0

    def begin_axis(self, number):
        self.axis_no = int(number)
        self.axis_paragraph_no = 0

    def paragraph(self, value, extra=(), css=""):
        if not value:
            return ""
        if self.lang == 'zh':
            value = chinese(value)
        classes = 'reader-paragraph' + (f' {css}' if css else '')
        if self.figure_label:
            self.figure_paragraph_no += 1
            label=f'{self.figure_label}-{self.figure_paragraph_no}'
            number=f'<span class="paragraph-number figure-paragraph-number" aria-label="{label}">{label}</span>'
        else:
            self.section_paragraph_no += 1
            number = f'<span class="paragraph-number" aria-label="{self.section_no:02d}.{self.section_paragraph_no:02d}">{self.section_no:02d}.{self.section_paragraph_no:02d}.</span>'
        return f'<p class="{classes}">{number}<span class="paragraph-text">{esc(value)}</span></p>' + self.terms(value, extra)

    def axis_paragraph(self, value, extra=()):
        """Render text inside a main-axis card with its own block numbering."""
        if not value:
            return ""
        self.axis_paragraph_no += 1
        number = f'{self.axis_no:02d}-{self.axis_paragraph_no:02d}'
        return (
            f'<p class="axis-paragraph"><span class="axis-paragraph-number" '
            f'aria-label="{number}">{number}</span><span class="paragraph-text">{esc(value)}</span></p>'
            + self.terms(value, extra)
        )

    def source(self, claims):
        if not claims:
            return ""
        citation_key = "citation_en" if self.lang == "en" else "citation_zh_tw"
        short = []
        for c in claims:
            source = {"NVME-BASE-2.4": "Base 2.4", "NVME-NVM-CS-1.3": "NVM Command Set 1.3", "NVME-PCIE-TRANSPORT-1.4": "PCIe Transport 1.4"}[c["source_id"]]
            ref = f'{source} §{c["section"]}'
            if ref not in short:
                short.append(ref)
        citations = list(dict.fromkeys(c[citation_key] for c in claims))
        return ('<details class="source-note"><summary>' + pair(self.lang, "來源：", "Sources: ") + esc(" · ".join(short)) + '</summary>'
                + "".join('<p>' + esc(c) + '</p>' for c in citations) + '</details>')

    def claim(self, c):
        if c["id"] in self.used_claims:
            return ""
        self.used_claims.add(c["id"])
        return f'<!-- claim:{c["id"]} -->\n' + self.paragraph(c[text_key(self.lang)]) + self.source([c])

    def table(self, headers, rows, caption="", labelledby="", terms=True, stack=False):
        if not rows:
            return ""
        out = ['<div class="table-wrap"><table'+(' aria-labelledby="'+esc(labelledby)+'"' if labelledby else '')+'>']
        if caption:
            out.append('<caption>' + esc(caption) + '</caption>')
        out += ['<thead><tr>' + ''.join('<th scope="col">' + esc(c) + '</th>' for c in headers) + '</tr></thead><tbody>']
        # stack: on a narrow screen each row becomes a block, and the last cell shows its heading again
        out += ['<tr>' + ''.join('<td' + (' data-label="' + esc(h) + '"' if stack else '') + '>' + esc(c) + '</td>' for h, c in zip(headers, row, strict=True)) + '</tr>' for row in rows]
        out.append('</tbody></table></div>')
        return ''.join(out) + (self.terms(' '.join(' '.join(row) for row in rows)) if terms else '')

    def route(self, name):
        from importlib import import_module
        return import_module('scripts.nvme_' + name).render_route(self)

    def figure(self, f):
        if f['id'] in self.used_figures:
            return ''
        self.used_figures.add(f['id'])
        c = self.by_id[f['id'] + '-CLAIM']
        label = {'NVME-BASE-2.4': 'Base', 'NVME-NVM-CS-1.3': 'NVM', 'NVME-PCIE-TRANSPORT-1.4': 'PCIe'}[f['source_id']]
        self.figure_label = label+f['number']
        self.figure_paragraph_no = 0
        from scripts.nvme_figure_lessons import lesson
        from scripts.nvme_field_guides import get
        teaching = lesson(f)
        out = [f'<!-- figure-table:{f["id"]} -->', f'<article class="field-note" id="figure-{f["id"]}"><h4>{label} Figure {f["number"]} · {esc(f["title"])}</h4>']
        out.append('<div class="figure-takeaway"><h5>一句話重點</h5>'+self.claim(c)+'</div>')
        out.append('<div class="figure-example"><h5>用例子讀懂</h5>'+self.paragraph(teaching['example'])+'</div>')
        guide = get(f)
        out.append('<div class="figure-detail"><a class="reading-link" href="#fields-'+guide['id']+'">欄位、條件與相關細節：'+esc(guide['title'])+' →</a></div></article>')
        self.figure_label = None
        return '\n'.join(out)

    def field_guide(self, f):
        from scripts.nvme_field_guides import get
        guide = get(f)
        if guide['id'] in self.used_guides:
            return ''
        self.used_guides.add(guide['id'])
        related = [item for item in self.figures if get(item)['id'] == guide['id']]
        labels = {'NVME-BASE-2.4':'Base','NVME-NVM-CS-1.3':'NVM','NVME-PCIE-TRANSPORT-1.4':'PCIe'}
        heading_id = 'fields-heading-'+guide['id']
        out = ['<section class="field-guide" id="fields-'+guide['id']+'"><h4 id="'+heading_id+'">'+esc(guide['title'])+'</h4>']
        out.append(self.paragraph(guide['relation']))
        out.append(self.table(guide.get('headers', ['一起判讀的欄位或標示','如何共同決定操作或結果','帶入情境後怎麼讀']), guide['rows'], labelledby=heading_id, stack=True))
        out.append('<nav class="figure-crossrefs" aria-label="對照本組規格圖表">'+''.join('<a href="#figure-'+item['id']+'">'+labels[item['source_id']]+' '+item['number']+'</a>' for item in related)+'</nav>')
        out.append(self.source([self.by_id[item['id']+'-CLAIM'] for item in related]))
        out.append('</section>')
        return '\n'.join(out)

    def assigned_figures(self):
        groups = {m['id']: [] for m in self.modules}
        remainder = []
        for f in self.figures:
            module = None
            if f.get('teaching_module'):
                module = f['teaching_module']
            elif self.id == 'nvm-command-set-1.3':
                from scripts.nvme_nvmcs_figures import lesson_for
                module = lesson_for(f)['id']
            else:
                matches = [m for m in self.modules if int(f['number']) in m['figures']]
                if matches:
                    # Same Figure numbers across documents need the proper topic.
                    if f['source_id'] == 'NVME-NVM-CS-1.3':
                        matches = [m for m in matches if any(self.by_id[s]['source_id'] == f['source_id'] for s in m['sources'])] or matches
                    module = matches[0]['id']
            if module in groups:
                groups[module].append(f)
            else:
                remainder.append(f)
        # Place dependencies beside the concept that uses them, not in an
        # unrelated catch-all at the end. Keys include source document identity.
        extra = {
            'base-ch3': {'39':'properties-init','40':'properties-init','49':'properties-init','50':'properties-init','51':'properties-init',
                         **{str(n):'memory-capacity' for n in range(65,72)}},
            'base-admin-fw-logs': {'155':'fw-lid03-proof','347':'fw-lid03-proof','348':'fw-lid03-proof','474':'fw-lid03-proof'},
            'base-power-features': {'483':'apst-state-machine'},
            'base-self-test-namespace-management': {'346':'namespace-events'},
            'pcie-transport-1.4': {'68':'eom','69':'config-error'},
            'base-boot-telemetry-sanitize': {
                **{str(n):'boot-protection' for n in (188,189,190,191,192,193,198,199,464,465,466,757,758,760,761,762)},
                **{str(n):'telemetry-capture' for n in (203,205,206,207,208,209)},
            },
        }.get(self.id, {})
        if self.id in {'base-device-self-test','base-hmb-emulation','base-namespace-management','base-boot-partitions','base-telemetry','base-sanitize'}:
            from scripts.nvme_report_split import EXTRA
            extra.update({str(n):self.modules[0]['id'] for n in EXTRA[self.id]})
        if self.id == 'base-boot-partitions':
            extra.update({str(n):'boot-protection' for n in (188,189,190,191,192,193,198,199,464,465,466,757,758,760,761,762,338)})
        if self.id == 'base-telemetry':
            extra.update({str(n):'telemetry-capture' for n in (203,205,206,207,208,209)})
        unassigned = []
        for f in remainder:
            target = extra.get(f['number'])
            if target:
                groups[target].append(f)
            else:
                unassigned.append(f)
        return groups, unassigned

    def body(self):
        from scripts.nvme_reader_context import REPORT_CONTEXT
        from scripts.nvme_reader_visuals import module_illustration
        context = REPORT_CONTEXT[self.id]
        if self.tutorial and self.id == 'admin-io-spec-walkthrough' and self.id not in PLAIN:
            from scripts.nvme_admin_io_deep_course import INTRO, BACKGROUND
            context = dict(context, intro={'zh':INTRO}, background={'zh':BACKGROUND})
        self.begin_section(0)
        out = ['<section id="topic-overview" class="topic-overview">']
        out.append(self.paragraph(context['intro'][self.lang], css='opening'))
        plain = PLAIN.get(self.id)
        claims_first = not plain and (self.id == 'admin-io-spec-walkthrough' or self.report.get('course_claim_first'))
        out.append('<h2 id="main-ideas">' + (pair(self.lang, *plain['things']) if plain else pair(self.lang, '這篇的主軸', 'The main ideas')) + '</h2>')
        out.append('<div class="topic-map">')
        for index, (title, explanation) in enumerate(context['axes'][self.lang], 1):
            self.begin_axis(index)
            out.append(f'<article><span class="axis-number">{index:02d}</span><h3>{esc(title)}</h3>{self.axis_paragraph(explanation)}</article>')
        out.append('</div>')
        for paragraph in context['background'][self.lang]:
            out.append(self.paragraph(paragraph))
        from scripts.nvme_overviews import OVERVIEWS
        overview = OVERVIEWS[self.id]
        if self.tutorial and self.id == 'admin-io-spec-walkthrough' and not plain:
            from scripts.nvme_admin_io_deep_course import CONNECTIONS
            overview = {'zh':CONNECTIONS}
        out.append('<div class="overview-connections"><h3>' + (pair(self.lang, *plain['why_heading']) if plain else pair(self.lang, '把主軸連起來', 'Connecting the main ideas')) + '</h3>')
        for passage in overview[self.lang]:
            out.append(self.paragraph(passage))
        if plain:
            out.append(plain['picture'](self.lang))
        out.append('</div>')
        out.append('</section>')
        if self.id in SERIES_REPORTS and plain:
            from scripts.nvme_report_openings import practice
            out.append(practice(self))
        elif self.id in SERIES_REPORTS:
            # Replace the generic axis cards with the authored diagram and route.
            self.term_note_counts = {}
            self.begin_section(0)
            from scripts.nvme_report_openings import opening
            out = [opening(self)]
        if self.id == 'admin-io-spec-walkthrough' and not self.tutorial and not plain:
            from scripts.nvme_admin_io import render_route
            out.append(render_route(self))
        early_routes = {'base-read-recovery-level': 'rrl', 'base-command-feature-lockdown': 'lockdown', 'base-flexible-data-placement': 'fdp', 'base-directives-streams': 'directives'}
        late_routes = {'base-sq-associations': 'sqa', 'base-endurance-group-events': 'endurance', 'base-namespace-write-protection': 'nwp', 'base-persistent-event-log': 'pel'}
        if plain:  # the reading order for the specification comes after the lessons
            early_routes, late_routes = {}, {**early_routes, **late_routes}
        if self.id in early_routes and not self.tutorial:
            out.append(self.route(early_routes[self.id]))
        groups, remainder = self.assigned_figures() if self.tutorial else ({m['id']:[] for m in self.modules}, [])
        for index, module in enumerate(self.modules, 1):
            lesson = LESSONS[module['id']]
            self.begin_section(index)
            if module['id'] == 'nvmcs-rate-graph':
                self.definitions['SC'] = pair(self.lang, 'Scope；此處是儲存媒體存取描述子的作用範圍，與 CQE 的 Status Code 不同。', 'Scope: the scope of a storage-medium access descriptor, distinct from CQE Status Code.')
                self.definitions['SI'] = pair(self.lang, 'Scope Identifier；指定 SC 所選範圍中的實體。', 'Scope Identifier: identifies the entity in the scope selected by SC.')
            sources = [self.by_id[s] for s in module['sources']]
            fresh = [c for c in sources if c['id'] not in self.used_claims]
            if not self.tutorial:
                fresh = fresh[:module.get('overview_claim_count', 1)]
            out.append(f'<section class="lesson" id="module-{module["id"]}"><h2 id="heading-{module["id"]}"><span class="section-number">{index:02d}</span> {esc(module["title"][self.lang])}</h2>')
            lead = module['lead'][self.lang]
            if not self.tutorial and not any(similar(module['lead'][lang], c[text_key(lang)]) for c in fresh for lang in ('zh', 'en')):
                out.append(self.paragraph(lead))
            written = plain['modules'][module['id']] if plain else {}  # the plain lesson, if this report has one
            if self.tutorial and 'lead' in written:
                out.append(self.paragraph(lead))
            if self.tutorial and claims_first:
                out.extend(self.claim(c) for c in fresh)
                fresh = []
            early_illustration = ''
            if self.tutorial and claims_first:
                from scripts.nvme_course_visuals import course_illustration
                early_illustration = course_illustration(module['id'])
            if self.tutorial:
                from scripts.nvme_course_walkthroughs import COURSES
                course = COURSES.get(module['id'])
                out.append('<div class="lesson-explanation">')
                if course:
                    repeats_title = course['title'] == module['title'][self.lang]
                    out.append('<div class="course-walkthrough">')
                    if not repeats_title:
                        out.append('<h3>'+esc(course['title'])+'</h3>')
                    step_heading = 'h3' if repeats_title else 'h4'
                    for step_index, (title, passage) in enumerate(course['steps']):
                        out.append('<'+step_heading+'>'+esc(title)+'</'+step_heading+'>'+self.paragraph(passage))
                        if early_illustration and step_index == 1:
                            out.append(early_illustration)
                            out.append(self.terms(re.sub('<[^>]+>', ' ', early_illustration)))
                    out.append('<aside class="course-outcome">'+self.paragraph(course['outcome'])+'</aside></div>')
                else:
                    out.extend(self.paragraph(p) for p in lesson['teaching'])
                if not claims_first:
                    out.append(self.source(sources))
                out.append('</div>')
            from scripts.nvme_course_visuals import course_illustration
            if plain:
                draw = written.get('picture')
                illustration = draw() if draw and self.tutorial else ''
            else:
                illustration = (course_illustration(module['id']) if self.tutorial else '') or module_illustration(self.id, module, self.lang)
            if illustration and not early_illustration:
                out.append(illustration)
                out.append(self.terms(re.sub('<[^>]+>', ' ', illustration)))
            if self.tutorial and fresh:
                out.append('<h3>' + ('規格的條件，一條一條看（第一次讀可以跳過）' if plain else '把流程對回規格條件') + '</h3>')
            out.extend(self.claim(c) for c in fresh)
            rows = module['rows'][self.lang]
            headers = lesson['headers'][self.lang]
            if rows:
                out.append(self.table(headers[:len(rows[0])], rows, module.get('caption', module['title'])[self.lang]))
            example = module['example'][self.lang]
            if example and (not (self.tutorial and course) or 'example' in written) and not any(similar(module['example'][lang], c[text_key(lang)]) for c in sources for lang in ('zh', 'en')):
                out.append('<aside class="worked-example"><h3>' + (pair(self.lang, '舉個例子', 'An example') if plain else pair(self.lang, '說明性範例', 'Illustrative example')) + '</h3>' + self.paragraph(example) + '</aside>')
            if plain and plain_names(plain, module['id'], self.lang):
                out.append(self.table(pair(self.lang, ['這裡的說法', '英文和縮寫', '補充'], ['Here', 'Name and abbreviation', 'Note']),
                                      plain_names(plain, module['id'], self.lang), pair(self.lang, '關鍵字整理：規格裡的英文和縮寫', 'Keywords: names and abbreviations in the specification'), terms=False))
            # Normative exceptions live in the claim; simulated debugging is omitted.
            if groups[module['id']]:
                out.append('<a class="reading-link" href="#reading-' + module['id'] + '">' + pair(self.lang, '閱讀相關規格圖表 → ', 'Read the related specification figures → ') + esc(module['title'][self.lang]) + '</a>')
            out.append('</section>')
        remaining_claims = [c for c in self.claims if c['figure'] is None and c['id'] not in self.used_claims] if self.tutorial else []
        if remainder:
            raise ValueError(f'{self.id}: figures lack a teaching home: {[f["id"] for f in remainder]}')
        self.begin_section(len(self.modules) + 1)
        walkthrough = plain and self.id == 'admin-io-spec-walkthrough'
        if not self.tutorial and (self.id in late_routes or walkthrough):
            if walkthrough:
                from scripts.nvme_admin_io import render_route
                route = render_route(self)
            else:
                route = self.route(late_routes[self.id])
            if plain:
                route = re.sub('<h2>.*?</h2>', lambda _: '<h2>' + pair(self.lang, '想看規格原文，照這個順序翻（第一次讀可以跳過）', 'Reading the specification itself, page by page (skip this on a first reading)') + '</h2>', route, count=1, flags=re.S)
            out.append('<section id="spec-reading">'+route+'</section>')
            out.append('<a class="reading-link" href="/DOCS/nvme-spec-report/'+self.id+'/tutorial-zh-tw.html">'+pair(self.lang,'開啟完整中文教學與逐圖解釋 →','Open the complete Chinese tutorial and figure explanations →')+'</a>')
            self.begin_section(len(self.modules)+2)
            out.append(self.api.render_questions(self.id,self.all_modules,self.claims,self.lang,'html',len(self.modules)+2))
            return '\n'.join(out)
        if not self.tutorial:
            out.append('<section id="spec-reading"><h2>' + (pair(self.lang, '想看規格原文，從哪裡找', 'Where to find this in the specification') if plain else pair(self.lang, '接著打開 Spec 看什麼', 'Where to continue in the specification')) + '</h2>')
            out.append(self.paragraph(pair(self.lang, '照這張表找章節。中文詳細版另外逐張解釋了規格裡的圖表。', 'Use this table to find the sections. The detailed Chinese edition also explains each specification figure.') if plain else pair(self.lang,
                '正式報告時使用開頭的 B01–B22、N01–N07 順向路徑；以下僅供按觀念查找，不需要逐列重新翻一次 Spec。' if self.id == 'admin-io-spec-walkthrough' else '以下按概念列出閱讀位置。報告時先用上面的流程說明問題，再打開對應章節看欄位與完整條件。中文教學 HTML 另有本篇全部圖表的逐圖重點、案例與細節。',
                'Use the opening B01–B22 and N01–N07 route for the live report. The following is a conceptual lookup index, not another pass through the specification.' if self.id == 'admin-io-spec-walkthrough' else 'Use the flow above to frame the problem, then open the corresponding sections for fields and full conditions. The Chinese tutorial also explains every in-scope figure with its takeaway, example, and details.')))
            rows=[]
            for module in self.all_modules:
                references=list(dict.fromkeys({'NVME-BASE-2.4':'Base 2.4','NVME-NVM-CS-1.3':'NVM 1.3','NVME-PCIE-TRANSPORT-1.4':'PCIe Transport 1.4'}[self.by_id[s]['source_id']]+' §'+self.by_id[s]['section'] for s in module['sources']))
                rows.append([module['title'][self.lang], ' · '.join(references)])
            out.append(self.table(pair(self.lang,['要說明的觀念','Spec 閱讀位置'],['Concept to explain','Specification sections']),rows))
            out.append('<a class="reading-link" href="/DOCS/nvme-spec-report/'+self.id+'/tutorial-zh-tw.html">'+pair(self.lang,'開啟完整中文教學與逐圖解釋 →','Open the complete Chinese tutorial and figure explanations →')+'</a></section>')
            self.begin_section(len(self.modules)+2)
            out.append(self.api.render_questions(self.id,self.all_modules,self.claims,self.lang,'html',len(self.modules)+2))
            return '\n'.join(out)
        out.append('<section id="figure-reading"><h2><span class="section-number">' + str(len(self.modules)+1).zfill(2) + '</span> ' + pair(self.lang, '讀懂本篇的規格圖表', 'Reading the specification figures') + '</h2>')
        out.append(self.paragraph(pair(self.lang,
            '前面講的內容，在規格裡分散在好幾張圖表。這一節告訴你每張圖表在回答什麼問題、先看哪裡、哪裡容易看錯。打算自己翻規格的時候再讀，第一次讀可以跳過。',
            'The specification figures below are grouped by concept. Each group explains the reading order and question to resolve, followed by the fields or behavior described by each figure. Follow links from the lessons or use this section to connect fields to complete operations.')))
        for index, module in enumerate(self.modules, 1):
            if not groups[module['id']]:
                continue
            out.append('<details open class="figure-reading-group" id="reading-' + module['id'] + '"><summary>' + pair(self.lang, '圖表組 ', 'Figure group ') + f'{index:02d} · ' + esc(module['title'][self.lang]) + f' · {len(groups[module["id"]])} 張圖表</summary>')
            out.append(self.paragraph(LESSONS[module['id']]['reading'][self.lang]))
            out.append('<a class="reading-link" href="#module-' + module['id'] + '">' + pair(self.lang, '回到本節的解釋與範例', 'Return to the explanation and example') + '</a>')
            for f in groups[module['id']]:
                out.append(self.field_guide(f))
                out.append(self.figure(f))
            out.append('</details>')
        out.extend(self.claim(c) for c in remaining_claims)
        out.append('</section>')
        if not self.tutorial:
            out.append('</details>')
        question_section = len(self.modules) + 2
        self.begin_section(question_section)
        out.append(self.api.render_questions(self.id, self.modules, self.claims, self.lang, 'html', question_section))
        return '\n'.join(out)


POST_MODULES = {
 'admin-io-spec-walkthrough': {'adminio-command-map','adminio-abort','adminio-aer','adminio-firmware','adminio-format','adminio-logs','adminio-identify','adminio-security','adminio-features','adminio-queues','adminio-flush','adminio-copy','adminio-read','adminio-write','adminio-nvm-identify','adminio-selftest','adminio-namespace','adminio-boot','adminio-telemetry','adminio-sanitize'},
 'nvm-command-set-1.3': {'nvmcs-capacity','nvmcs-metadata','nvmcs-read-write','nvmcs-compare-verify','nvmcs-copy','nvmcs-atomic','nvmcs-pi-checking','nvmcs-rate-modes'},
}


def render(report_id, report, claims, figures, modules, language, tutorial, api):
    reading = Reading(report_id, report, claims, figures, modules, language, tutorial, api)
    body = reading.body()
    revised = report_id in SERIES_REPORTS
    if revised:
        body = specification_badges() + body
    route_link = ''
    title = report['title_en'] if language == 'en' else (report.get('title_tutorial_zh',report['title_zh']) if tutorial else report['title_zh'])
    sources = '\n'.join(api.SOURCES[s]['marker'] for s in dict.fromkeys(c['source_id'] for c in claims))
    footer = '<footer class="reference-editions"><details class="source-note"><summary>' + pair(language, '採用的規格版本', 'Specification editions') + '</summary>' + ''.join('<p>' + esc(s) + '</p>' for s in sources.splitlines()) + '</details></footer>'
    if not tutorial:
        description = pair(language, '從主題主軸到關鍵機制、條件與例子的 NVMe 技術報告。', 'An NVMe technical report covering the main ideas, mechanisms, conditions, and examples.')
        frontmatter = api.frontmatter(report_id, title, description, language)
        frontmatter = frontmatter.replace('toc: yes', 'toc: yes\nnvme_notes: true')
        if revised:
            frontmatter = frontmatter.replace('nvme_notes: true','nvme_notes: true\nspec_teaching: true\nlast_modified_at: 2026-10-23')
        root = '<div class="nvme-note spec-teaching" data-spec-series="nvme">' if revised else '<div class="nvme-note">'
        return frontmatter + '\n' + root + '\n' + body + '\n' + footer + '\n</div>\n'
    css = (ROOT / 'assets/css/nvme-reader.css').read_text(encoding='utf-8')
    root_class = 'edition-tutorial'
    if revised:
        css += '\n' + (ROOT / 'assets/css/spec-teaching.css').read_text(encoding='utf-8')
        root_class += ' spec-teaching'
    toc = ''.join(f'<a href="#module-{m["id"]}">{index:02d} {esc(m["title"]["zh"])}</a>' for index, m in enumerate(reading.modules, 1))
    return f'''<!DOCTYPE html>
<html lang="zh-Hant-TW"><head><meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0, viewport-fit=cover">
<meta name="color-scheme" content="light dark">
<meta name="theme-color" content="#eef1f2" media="(prefers-color-scheme: light)">
<meta name="theme-color" content="#0c1113" media="(prefers-color-scheme: dark)">
<title>{esc(title)}</title><style>{css}</style></head>
<body class="{root_class}"{(' data-spec-series="nvme"' if revised else '')}><a class="skip-link" href="#main">跳到正文</a>
<div class="reader-shell"><aside class="reader-nav"><details open><summary>閱讀目錄</summary><nav aria-label="章節目錄"><a href="#topic-overview">主題與主軸</a>{route_link}{toc}<a href="#figure-reading">讀懂本篇的規格圖表</a><a href="#knowledge-check">學完後想一想</a></nav></details></aside>
<main id="main" class="nvme-note{(' spec-teaching' if revised else '')}"{(' data-spec-series="nvme"' if revised else '')}><header class="reader-heading"><p class="eyebrow">NVMe · 規格與原理</p><h1>{esc(title)}</h1></header>
{body}
{footer}</main></div></body></html>'''
