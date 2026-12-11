# Human quality audit (v1.1.0)

## Design

- **Sample.** 50 pairs drawn at random, stratified with proportional allocation by the four groups of raw files from which the corpus was consolidated (seed 20261203), presented in random order without indicating their origin.
- **Auditors.** Two auditors judged every pair independently: a coauthor who is a first-language speaker of Yucatec Maya and contributed to the corpus, and a linguist specializing in Yucatec Maya phonetics and phonology, a second-language speaker familiar with the INALI norm who did not take part in creating the corpus.
- **Calibration.** A round of 20 pairs outside the sample led to two clarifications before the audit (below).
- **Judgments.** For each pair: (1) the written form of the Maya phrase, covering orthography with respect to the INALI norm (2014) and grammar; (2) whether the Spanish translation conveys the meaning of the Maya phrase.
- **Scale** (inspired by MQM severity levels):
  - *No error.*
  - *Minor:* does not hinder recognition of words or change the meaning.
  - *Major:* hinders recognition of a word or changes part of the meaning (person, tense, polarity).
  - *Critical:* the phrase is not in Maya, is incomplete or illegible, or the translation does not correspond.
- **Rules.**
  - Choosing a different word or a dialectal form is not an error unless it changes the meaning.
  - Any difference in meaning noticed in the translation counts at least as a minor error.
  - Regional Spanish usage, Spanish orthography and the gender of Spanish pronouns (which Maya does not mark) are not errors.
  - Capitalization, final punctuation, italics (which plain-text files cannot represent) and forms for which the norm gives no guidance are not errors; where an auditor's only objection concerned one of these aspects, the judgment was recorded as no error.

## Results

Number of pairs at each severity level according to each auditor, and the more severe of the two judgments.

| | Maya form: coauthor | Maya form: linguist | Maya form: worse | Translation: coauthor | Translation: linguist | Translation: worse |
|---|---|---|---|---|---|---|
| No error | 43 | 38 | 34 | 47 | 46 | 44 |
| Minor error | 5 | 12 | 14 | 2 | 4 | 5 |
| Major error | 2 | 0 | 2 | 1 | 0 | 1 |
| Critical error | 0 | 0 | 0 | 0 | 0 | 0 |

- **Critical errors:** 0 of 50 pairs (upper bound of the 95% Wilson confidence interval: 7.1%).
- **Major errors:** 2 of 50 pairs (4.0%; 95% CI 1.1–13.5%), each flagged by one auditor only; listed in `../KNOWN_ISSUES.md`.
- **No error from either auditor:** 29 of 50 pairs.
- **Minor errors in the Maya form (linguist, 12):** seven concern loanwords written in Maya spelling, a deliberate convention of the team; the rest concern the hyphen in prefixed forms, the spelling of individual words, a question without the interrogative particle *wáaj*, and *naajil báaxal* for 'school'.
- **Minor errors in the translation:** omissions or agreement slips in the Spanish, such as a missing *hay* 'there is'.
- **Agreement between auditors:** exact agreement 72.0% (Maya form) and 90.0% (translation); linear weighted Cohen's κ 0.15 and 0.20. The low κ values reflect the scarcity of errors and a difference in criteria: the linguist applied the norm to loanwords, while the coauthor treated the team's convention as correct.
