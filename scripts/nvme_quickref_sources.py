#!/usr/bin/env python3
"""Check the registered figures and the places cited by the figure-reading series, optionally against the local PDFs."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scripts import nvme_figure_volume as figures
from scripts import nvme_qa_volume as base
from scripts.nvme_qa_sources import registered


def check() -> int:
    stored = json.loads(figures.EVIDENCE.read_text(encoding='utf-8'))
    if stored['source_hashes'] != {key: source['sha256'] for key, source in registered().items()}:
        raise ValueError('The registered specifications changed; verify the citations against the PDFs again')
    return figures.check_evidence()


def verify(folder: Path, refresh: bool) -> int:
    hashes, texts = {}, {}
    for key, source in registered().items():
        path = folder / source['filename']
        hashes[key] = hashlib.sha256(path.read_bytes()).hexdigest()
        if hashes[key] != source['sha256']:
            raise ValueError('Different input PDF: ' + source['filename'])
        texts[key] = subprocess.check_output(['pdftotext', '-layout', str(path), '-']).decode().split('\f')
    for key, figure in figures.FIGURES.items():
        start, end = figure['pdf_pages']
        content = '\f'.join(texts[key[0]][start - 1:end])
        if not re.search(rf'Figure\s+{figure["number"]}\s*:', content):
            raise ValueError(f'Figure heading absent: {key}')
        if base._digest(content) != figure['page_text_sha256']:
            raise ValueError(f'Source page evidence changed: {key}')
    # A registered figure was just checked over all its pages; a long table does not repeat its caption on each of them.
    places = {label: {**item, 'figures': [n for n in item['figures'] if f'{item["doc"]}{n}' not in figures.FIGURES]}
              for label, item in figures.outline().items()}
    found = dict(schema_version=1, source_hashes=hashes, places=base.verify(texts, places))
    if refresh:
        figures.EVIDENCE.write_text(json.dumps(found, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    elif json.loads(figures.EVIDENCE.read_text(encoding='utf-8')) != found:
        raise ValueError('The cited pages differ from the registered evidence')
    return len(found['places'])


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source-dir', type=Path)
    parser.add_argument('--refresh', action='store_true')
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    if args.refresh and not args.source_dir:
        parser.error('--refresh requires --source-dir')
    count = verify(args.source_dir, args.refresh) if args.source_dir else check()
    print(f'Figure series: {len(figures.FIGURES)} figures and {count} cited places ' + ('verified against the original PDFs' if args.source_dir else 'match the registered evidence'))


if __name__ == '__main__':
    main()
