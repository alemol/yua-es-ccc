# YUA-ES Communicative Contexts Corpus

**A parallel corpus of everyday Yucatec Maya–Spanish phrases for NLP and computational linguistics research.**

[![License: CC BY 4.0](https://img.shields.io/badge/License-CC%20BY%204.0-blue.svg)](https://creativecommons.org/licenses/by/4.0/)
[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.20631792.svg)](https://doi.org/10.5281/zenodo.20631792)

---

## Resumen (ES)

Corpus paralelo de **14,332 pares de frases alineadas maya yucateco (YUA) – español (ES)**, organizado en **31 contextos comunicativos** de la vida cotidiana. Fue creado mediante la colaboración institucional entre el **Centro de Investigación en Ciencias de Información Geoespacial (CentroGeo)** y la **Secretaría de la Cultura y las Artes de Yucatán (SEDECULTA)**, bajo la dirección de **Alejandro Molina Villegas**, en el marco del convenio **SEDECULTA-CDC-253-05-2024**, con el fin de incentivar proyectos encaminados a la generación de herramientas tecnológicas en lengua maya y contribuir al reconocimiento del patrimonio lingüístico del estado.

## Overview (EN)

This dataset contains **14,332 aligned phrase pairs** in Yucatec Maya (YUA) and Spanish (ES), organized around **31 communicative contexts** drawn from everyday life. The phrases were written first in Yucatec Maya by 16 Maya-speaking contributors and then translated into the regional Spanish of Yucatán. It is intended for:

- Machine translation (Maya ↔ Spanish), especially low-resource MT
- Linguistic annotation and corpus studies
- Development of educational and documentation tools for Yucatec Maya
- Language preservation and revitalization efforts

| | |
|---|---|
| **Version** | 1.1.0 (December 2026) |
| **Language pair** | Yucatec Maya (YUA, Glottolog `yuca1254`) — Spanish (ES) |
| **Pairs** | 14,332 |
| **Communicative contexts** | 31 |
| **Unique YUA tokens** | 3,103 |
| **Unique ES tokens** | 2,548 |
| **Splits** | train 11,458 / dev 1,504 / test 1,370 |
| **License** | CC-BY-4.0 |
| **Format** | UTF-8 TSV |

Version 1.1.0 adds predefined splits, the consolidation and validation scripts with the raw source files, an analysis of phrase variants, a human quality audit and the outputs of a machine-translation baseline. **The text of the corpus is identical to version 1.0.0** (see `CHANGELOG.md`).

---

## What's included

| Path | Description |
|------|-------------|
| `YUA_ES_communicative_contexts_corpus_v1.tsv` | Main parallel corpus (14,332 rows) |
| `contexts.tsv` | Metadata for the 31 communicative contexts |
| `splits/` | Train/dev/test splits that keep each group of phrase variants in a single split |
| `scripts/` | Consolidation, validation, variant-analysis and split scripts (see `scripts/README.md`) |
| `data/raw/` | The 35 raw topic files from which the corpus is consolidated |
| `analysis/` | Variant groups, variant report and the list of removed duplicates |
| `audit/` | Design and results of the human quality audit |
| `baseline_results/` | Configuration, metrics and test outputs of the NLLB-200 baseline |
| `KNOWN_ISSUES.md` | Pairs flagged by the audit, with the corrections proposed |
| `CHANGELOG.md` | Changes between versions |
| `DATASHEET.md` | Dataset documentation (Datasheets for Datasets, Gebru et al. 2021) |
| `CITATION.cff` | Citation metadata |
| `LICENSE` | CC-BY-4.0 license and attribution terms |

---

## Data format

### Main corpus — `YUA_ES_communicative_contexts_corpus_v1.tsv`

| Column | Type | Description |
|--------|------|-------------|
| `Phrase_ID` | string | Unique, sequential identifier: `YUAES` + 7 digits |
| `YUA` | string | Yucatec Maya phrase |
| `ES` | string | Spanish translation |
| `Communicative_Context` | string | Communicative-context code `COMMC####` (foreign key; joins to `contexts.tsv` → `Context_ID`) |

Example:

```
Phrase_ID	YUA	ES	Communicative_Context
YUAES0000001	Táan in bin koonol tu k'íiwikil koonol	Estoy yendo a vender al mercado	COMMC0001
YUAES0000002	Táan a bin koonol tu k'íiwikil koonol	Estás yendo a vender al mercado	COMMC0001
```

### Contexts — `contexts.tsv`

| Column | Type | Description |
|--------|------|-------------|
| `Context_ID` | string | Generic context code: `COMMC0001`–`COMMC0031` (primary key) |
| `Communicative_Context` | string | Readable label combining the Maya tag and Spanish name (e.g. `kiiwikil-Mercado`) |
| `n_phrases` | integer | Number of phrases in this context |

The 31 contexts cover greetings and farewells, market, park, house, cornfield (*milpa*), homestead (*solar*), school, weather, courtesy, family, work, place and origin, location, daily culinary customs, physical description, shopping, travel, pets, local fauna, and personal-information domains (name, age, birthplace, marital status, residence), among others. See `contexts.tsv` for the full list with counts.

### Splits — `splits/splits.tsv`

| Column | Description |
|--------|-------------|
| `Phrase_ID` | Joins to the main corpus |
| `split` | `train`, `dev` or `test` |
| `group_id` | Variant group (`VG#####`) |

The phrases often come in small series that change one element at a time. Pairs are grouped as variants when their Maya sides are identical, their Spanish sides are identical (ignoring case and punctuation), or both sides differ by at most one word; whole groups are assigned to one split (seed 20261203, about 80/10/10 per context). Please use these splits so that results are comparable. See `splits/split_report.md` and `analysis/variant_report.md`.

---

## Orthography

The Maya side follows, as its guide, the INALI writing norms for Yucatec Maya (2014), with a team list fixing the Maya spelling of Spanish loanwords (e.g. *merkaado*, *aabwelo*). Text is kept as written by the contributors: only Unicode NFC and whitespace were normalized. Initial capitalization and final punctuation are not enforced, because each phrase is an independent teaching item.

## Quality

A stratified random sample of 50 pairs was judged independently by two auditors, a first-language speaker and a linguist, for the written form of the Maya phrase and for the adequacy of the translation. No critical errors were found; two pairs had a major error, listed in `KNOWN_ISSUES.md`. See `audit/README.md`.

## Baseline

`facebook/nllb-200-distilled-600M` fine-tuned on the training split in both directions reaches chrF++ 83.2 (YUA→ES) and 82.8 (ES→YUA) on the test split. See `baseline_results/README.md`.

---

## Credits & authorship

This dataset is the product of an institutional collaboration between:

- **Centro de Investigación en Ciencias de Información Geoespacial (CentroGeo)** — Secretaría de Ciencia, Humanidades, Tecnología e Innovación (Secihti, México)
- **Secretaría de la Cultura y las Artes de Yucatán (SEDECULTA)** — Gobierno del Estado de Yucatán, México

Carried out under agreement **SEDECULTA-CDC-253-05-2024**.

**Data authors** (direct contributors to data creation, annotation, and validation):

1. **Alejandro Molina-Villegas** — CentroGeo (Secihti, México) — Technical lead / Responsable Técnico
2. **María Elisa Chavarrea Chim** — SEDECULTA — Linguistic supervision
3. **Samuel Canul Yah** — SEDECULTA — Maya language specialist
4. **Sary Lorena Hau Ucán** — SEDECULTA — Maya language specialist
5. **Daniela Esther Cano Chan** — SEDECULTA (fellow) — Annotation
6. **Alejandra del Rocío Moo Batun** — SEDECULTA (fellow) — Annotation
7. **Gregorio Hau Caamal** — SEDECULTA (fellow) — Annotation

The first stage of the material was written by volunteers in the Duolingo incubator: César Can, Alfredo Hau, Lilia Hau, Marcos Pech, Felipe Tzec, Feliciano Sánchez, Milner Bacab, Teresa Pool, José Tec and Lizbeth Carrillo. We thank Carlos Martín Sobrino Gómez for his work as auditor and Alejandro Daniel Espinosa Chim for his participation in the calibration of the audit.

---

## Use in the AmericasNLP Shared Task 2 (2024 and 2025)

**Material from this corpus was used in the Yucatec Maya (`yuca1254`) portion of the AmericasNLP Shared Task 2: Creation of Educational Materials for Indigenous Languages**, in its 2024 edition and again in 2025, which reused the same data.

This shared task asks NLP systems to **automatically generate language-learning exercises**: given a base sentence and a target property, a system transforms the sentence by changing that single property (for example, negation or tense).

> **Caution:** most of the shared task's Maya items occur literally in this corpus. Systems trained on this corpus should not be evaluated on the shared task's data.

> **If you use these data for any AmericasNLP task, you must cite this corpus (see _How to cite_).**

---

## How to cite

See `CITATION.cff`. Example BibTeX:

```bibtex
@misc{molina_villegas_2026_yua_es,
  title     = {{YUA-ES Communicative Contexts Corpus}},
  author    = {Molina-Villegas, Alejandro and Chavarrea Chim, Mar{\'i}a Elisa
               and Canul Yah, Samuel and Hau Uc{\'a}n, Sary Lorena
               and Cano Chan, Daniela Esther and Moo Batun, Alejandra del Roc{\'i}o
               and Hau Caamal, Gregorio},
  year      = {2026},
  version   = {1.1.0},
  publisher = {Zenodo},
  doi       = {10.5281/zenodo.20631792},
  note      = {Dataset}
}
```

The DOI above always resolves to the latest version; each version also has its own DOI on Zenodo.

---

## Known limitations

- Phrase length is short and everyday-register by design (originally aimed at educational materials).
- Coverage across contexts is uneven (from 53 to 2,472 pairs); see `contexts.tsv`.
- All contributors are from the state of Yucatán; the corpus is not a balanced sample of Yucatec Maya varieties.
- Some Spanish strings depart from standard orthography or phrasing. This is **intentional and preserved**: these renderings reflect how a local Maya–Spanish bilingual would naturally translate.
- Quality was audited on a sample, not pair by pair; see `audit/README.md` and `KNOWN_ISSUES.md`.
- Context names in `contexts.tsv` are editorial interpretations of the Maya table labels.

---

## License

Released under the **Creative Commons Attribution 4.0 International (CC-BY-4.0)** license. You may share and adapt the material, including commercially, provided you give appropriate credit to the data authors and the institutional collaboration (see `CITATION.cff` and `LICENSE`). Full text: https://creativecommons.org/licenses/by/4.0/

---

## Positioning

We release this corpus to support the view that the path forward for technology in indigenous languages is quality data in the open commons, with transparent authorship and shared credit for the speaker communities and professionals who create it.
