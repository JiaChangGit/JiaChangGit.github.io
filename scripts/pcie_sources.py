#!/usr/bin/env python3
"""Check the sections, figures, tables and pages the PCIe chapters cite, optionally against the original local PDFs.

--check compares the chapters with the registered evidence, --source-dir reads the PDFs again, and --refresh writes
the evidence after every place was found there. The evidence holds digests of the cited pages, never their text.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scripts.build_pcie_course import chapters

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / '.ai/pcie-course/evidence.json'
OFFSET = {'B': 0, 'P': 0, 'V': 26, 'F': 0}  # PDF page minus printed page


def registered() -> dict[str, dict]:
    nvme = json.loads((ROOT / '.ai/nvme-report/source-register.json').read_text(encoding='utf-8'))['sources']
    pcie = json.loads((ROOT / '.ai/pcie-course/source-register.json').read_text(encoding='utf-8'))['sources']
    by_id = {source['id']: source for source in pcie}
    return {'B': by_id['PCIE-BASE-6.0'], 'V': nvme[0], 'P': nvme[2], 'F': by_id['PCI-FW-3.3']}


def cited() -> dict[str, dict]:
    """Every place the chapters name, as "B §7.5.1.1 Table 7-4 925-925"."""
    return {f'{item["doc"]} §{item["section"]} {item["figure"] + " " if item["figure"] else ""}{item["pages"][0]}-{item["pages"][1]}': item
            for chapter in chapters().values() for step in chapter['steps'] for item in step['sources']}


def find(label: str, item: dict, pages: list[str]) -> str:
    """The digest of the cited pages, once the caption and the section heading were found where they should be."""
    first, last = (page + OFFSET[item['doc']] for page in item['pages'])
    text = '\f'.join(pages[first - 1:last])
    if item['figure'] and not re.search(item['figure'].replace(' ', r'\W+') + r'(?![\d-])', text):
        raise ValueError(f'{label}: {item["figure"]} is not on the cited pages')
    # Deeper headings lose their numbers in the text of the NVMe PDFs; the section around them is looked for instead.
    parts = item['section'].split('.')
    names = [item['section']] + (['.'.join(parts[:n]) for n in range(2, len(parts))] if item['doc'] != 'B' else [])
    heading = '|'.join(re.escape(name) for name in names)
    if not any(re.search(rf'^\W*(?:{heading})\.?\s+[A-Z0-9_]', page, re.M) for page in pages[:last]):
        raise ValueError(f'{label}: no heading of this section up to the cited page')
    return hashlib.sha256(re.sub(r'\s+', ' ', text).strip().encode()).hexdigest()


def verify(folder: Path) -> dict:
    hashes, places, texts = {}, {}, {}
    for key, source in registered().items():
        path = folder / source['filename']
        hashes[key] = hashlib.sha256(path.read_bytes()).hexdigest()
        if hashes[key] != source['sha256']:
            raise ValueError('Different input PDF: ' + source['filename'])
        texts[key] = subprocess.check_output(['pdftotext', '-layout', str(path), '-']).decode().split('\f')
    for label, item in sorted(cited().items()):
        places[label] = find(label, item, texts[item['doc']])
    return dict(schema_version=1, source_hashes=hashes, places=places)


def check() -> int:
    stored = json.loads(EVIDENCE.read_text(encoding='utf-8'))
    if stored['source_hashes'] != {key: source['sha256'] for key, source in registered().items()}:
        raise ValueError('The registered specifications changed; verify the citations against the PDFs again')
    changed = set(stored['places']) ^ set(cited())
    if changed:
        raise ValueError(f'Cited places changed; verify them with --source-dir ... --refresh: {sorted(changed)[:5]}')
    return len(stored['places'])


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source-dir', type=Path)
    parser.add_argument('--refresh', action='store_true')
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    if args.refresh and not args.source_dir:
        parser.error('--refresh requires --source-dir')
    try:
        if args.source_dir:
            found = verify(args.source_dir)
            if args.refresh:
                EVIDENCE.write_text(json.dumps(found, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
            elif json.loads(EVIDENCE.read_text(encoding='utf-8')) != found:
                raise ValueError('The cited pages differ from the registered evidence')
        count = len(found['places']) if args.source_dir else check()
    except (OSError, ValueError) as error:
        print(f'PCIe citations failed: {error}', file=sys.stderr)
        return 1
    print(f'PCIe citations: {count} places ' + ('verified against the original PDFs' if args.source_dir else 'match the registered evidence'))
    return 0


if __name__ == '__main__':
    sys.exit(main())
