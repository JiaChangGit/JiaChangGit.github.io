#!/usr/bin/env python3
"""Check the figures, sections and pages the question bank cites, optionally against the original local PDFs."""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from scripts import nvme_qa_volume as volume_files

ROOT = Path(__file__).resolve().parents[1]


def registered() -> dict[str, dict]:
    sources = json.loads((ROOT / '.ai/nvme-report/source-register.json').read_text(encoding='utf-8'))['sources']
    return dict(zip('BNP', sources))


def check() -> int:
    stored = json.loads(volume_files.EVIDENCE.read_text(encoding='utf-8'))
    if stored['source_hashes'] != {key: source['sha256'] for key, source in registered().items()}:
        raise ValueError('The registered specifications changed; verify the citations against the PDFs again')
    return volume_files.check_evidence()


def verify(folder: Path, refresh: bool) -> int:
    hashes, texts = {}, {}
    for key, source in registered().items():
        path = folder / source['filename']
        hashes[key] = hashlib.sha256(path.read_bytes()).hexdigest()
        if hashes[key] != source['sha256']:
            raise ValueError('Different input PDF: ' + source['filename'])
        texts[key] = subprocess.check_output(['pdftotext', '-layout', str(path), '-']).decode().split('\f')
    found = dict(schema_version=1, source_hashes=hashes, places=volume_files.verify(texts))
    if refresh:
        volume_files.EVIDENCE.write_text(json.dumps(found, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    elif json.loads(volume_files.EVIDENCE.read_text(encoding='utf-8')) != found:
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
    print(f'Question-bank citations: {count} places ' + ('verified against the original PDFs' if args.source_dir else 'match the registered evidence'))


if __name__ == '__main__':
    main()
