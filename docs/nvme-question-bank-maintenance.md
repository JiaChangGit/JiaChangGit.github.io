# NVMe question bank

Rewritten in December 2026. The rules in force are in `AGENTS.md`, the dated decisions in `docs/agents-history.md`; the notes of the earlier 17-part format are in
the Git history of this file.

## Content and pages

- A volume is one file, `.ai/nvme-question-bank/volumes/<slug>.md`. `scripts/nvme_qa_volume.py` documents the markup and
  renders it. Figures are text (`bits` and `draw` blocks) turned into inline SVG.
- `=== 3 7` means Q7 was merged into Q3. A merged number keeps an anchor, in its own volume or in the list of moved
  questions. Numbers 1 to 328 belong to the original list; later questions continue from 329 in any volume.
- `--- answer` is optional: a fuller answer for the detailed edition. The key edition keeps three short paragraphs.
- `.ai/nvme-question-bank/index.md` sorts every question by work situation. The build fails when one is missing.
- `scripts/build_nvme_question_bank.py` writes the detailed pages, the posts in both languages and the index.
- `volume-evidence.json` holds the cited pages and their digests, never their text. The source PDFs stay private.

```sh
python3 -B scripts/build_nvme_question_bank.py            # or --check
python3 -B scripts/nvme_qa_sources.py --check
python3 -B scripts/nvme_qa_sources.py --source-dir /path/to/original/pdfs --refresh   # after a citation changed
python3 -B -m unittest discover -s tests
```

`build_nvme_reports.py` owns the NVMe landing page and its links to the bank.

## Findings in the supplied specifications

No errata were supplied. The text names these conflicts and does not pick a value.

- Base Figure 38 prints the same MJR, MNR and TER for 2.3 and 2.4, so VS alone cannot separate them.
- Base Figure 104 gives I/O Command Set Combination Rejected as 2Bh, Figure 554 as 15h.
- Base Figure 104 gives the MNSOIP-limit error as 3Ch, Figure 455 as 12h.
- Figure 165 describes the required capacity, while the prose before it describes the largest creatable capacity.
- The Supported Events bitmap (Figure 233) reserves bit 16, while Figure 236 defines event type 10h.
- The field table (Figure 338) calls the bits LPA.CSES and LPA.LPEDS; some cross-references say SPEDS.

Easy to get wrong:

- Create CQ uses shall for its CQR and PC error, Create SQ uses should.
- Namespace Sanitize permits Crypto Erase only; the subsystem's Overwrite support does not extend to it.
- A short self-test ends with a Controller Level Reset, an extended one resumes.
- Admin commands over PCIe cannot use SGLs.
- The reserved encodings of a defined field and reserved fields have different obligations for the receiver.

## Publishing

Do not date a post later than its publication; Jekyll leaves out future posts. Keep the Ruby and Bundler versions of the
repository. After a push, both workflows must succeed for the same commit, and the live pages are compared with it.
