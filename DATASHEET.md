# Datasheet — YUA-ES Communicative Contexts Corpus v1.1.0

Following *Datasheets for Datasets* (Gebru et al., 2021).

## Motivation
- **Purpose.** Provide an open, aligned Yucatec Maya–Spanish phrase corpus to support machine translation, language technology, and documentation for a low-resource indigenous language, and to contribute to recognition of Yucatán's linguistic heritage.
- **Created by.** The Directorate of Heritage of the Secretaría de la Cultura y las Artes de Yucatán (SEDECULTA), with Maya-speaking contributors; consolidated and released by CentroGeo, part of the Secretaría de Ciencia, Humanidades, Tecnología e Innovación (Secihti, México), under agreement SEDECULTA-CDC-253-05-2024.
- **Funding / support.** Institutional collaboration between the two parties; no external funding.

## Composition
- **Instances.** 14,332 parallel phrase pairs (YUA, ES), each tagged with one of 31 communicative contexts.
- **Granularity.** Short, everyday phrases (mean length 5.25 words in Maya and 5.45 in Spanish). Most are complete sentences (statements, questions, requests); some are formulaic expressions such as greetings.
- **Language variety.** Yucatec Maya (Glottolog `yuca1254`) as written by speakers from the state of Yucatán; Spanish as spoken in Yucatán.
- **Labels.** `Communicative_Context` (a `COMMC####` code) links each pair to a communicative domain; see `contexts.tsv`.
- **Variants.** Phrases often come in series that change one element at a time (person, aspect, polarity, a lexical item). 4,327 variant groups are listed in `analysis/variant_groups.tsv`; see `analysis/variant_report.md`.
- **Splits.** Predefined in `splits/splits.tsv`: train 11,458, dev 1,504, test 1,370 pairs, with every variant group in a single split.
- **Sensitive content.** Everyday, non-sensitive topics (greetings, household, market, family, etc.). Personal names that appear in phrases are illustrative; no personal data about identifiable private individuals is intended.

## Collection process
- **Stage 1 (from January 2019).** Maya-speaking volunteers wrote phrases for a Yucatec Maya course for Spanish speakers in the Duolingo volunteer incubator, organized in lessons of increasing difficulty; each phrase could only use words already introduced. The course was not launched; a release agreement signed with Duolingo in August 2022 acknowledges SEDECULTA as the creator of the content. This stage contributed 3,167 pairs (22%).
- **Stage 2.** Three project fellows, with the SEDECULTA team, extended the material to the remaining contexts following the same procedure.
- **Procedure.** Contexts were proposed by the speakers from the way the language is taught at home. Each phrase was written first in Maya and then translated into Spanish as it would naturally be said in Yucatán.
- **Contributors.** 16 speakers: six members of the SEDECULTA team and project fellows, and ten volunteers. All are from the state of Yucatán, hold a bachelor's degree and were born in the 1980s; 15 are first-language speakers of Yucatec Maya and one is a second-language speaker; seven are women and nine are men.

## Preprocessing / cleaning
- Consolidation of the 35 raw topic files in `data/raw/` with `scripts/build_corpus.py`, which reproduces the released files byte for byte.
- Unicode NFC normalization; whitespace trimmed and collapsed. Spelling is not changed on either side.
- Exact (YUA, ES) duplicates removed (72 of 14,404 raw rows), logged in `analysis/removed_duplicates.tsv`.
- Sequential indexing to `YUAES#######`.
- `scripts/validate.py` checks encoding, schema, normalization, identifiers, duplicates, context counts and splits.

## Quality
- Supervision by a Maya-speaking member of the SEDECULTA team, a shared list of loanword spellings, and an additional correction pass by one of the contributors on part of the material.
- Human audit of a stratified random sample of 50 pairs by two independent auditors; see `audit/README.md`. Pairs flagged with a major error are listed in `KNOWN_ISSUES.md`.

## Uses
- **Suitable for.** MT (YUA↔ES), bilingual lexicon induction, educational tools, corpus linguistics, language documentation.
- **Previous uses.** A printed workbook for learning Maya (SEDECULTA, 2023) and the Yucatec Maya portion of the AmericasNLP Shared Task 2 (2024 and 2025).
- **Out of scope / caution.** Not a balanced or exhaustive sample of the language; uneven context coverage; short, template-based phrases. Should not be treated as an authoritative orthographic reference. Do not evaluate systems trained on this corpus on the AmericasNLP Shared Task 2 data, whose Maya items largely occur in the corpus.

## Distribution
- Released openly under CC-BY-4.0 via Zenodo (concept DOI 10.5281/zenodo.20631792) and GitHub.

## Maintenance
- Maintained by Alejandro Molina-Villegas (CentroGeo). Issues and contributions via the GitHub repository. Corrections are released as new versions with unchanged `Phrase_ID`s and are listed in `CHANGELOG.md`.
