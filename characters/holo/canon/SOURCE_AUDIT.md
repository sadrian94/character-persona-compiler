# Source audit: volumes 1–6

Status: **blocked for scene-level canon verification**  
Audited: 2026-07-21

## Outcome

The six supplied EPUB files can be opened and their OPF spine can be parsed,
but they are not reliable enough for a fresh scene-by-scene canon audit.  In
sampled chapters, groups of dialogue and narration paragraphs appear out of
narrative order.

The disorder is already present in each chapter's XHTML.  Paragraph elements
have no IDs, ordering attributes, layout rules, scripts, or other metadata from
which the intended sequence can be reconstructed.  The scraper's current text
path serializes `#TextContent` in that stored DOM order, so the audit extractor
is not the source of the problem.

## Source fingerprints

These hashes identify the exact supplied files inspected during this audit.

| Volume | Bytes | SHA-256 |
|---:|---:|---|
| 1 | 2,604,914 | `5001E11058A8FF6FC36FAB4711DDB7E73E79EF9E0A8E3CF3F846D0266BCB0551` |
| 2 | 3,231,282 | `D5E27DB7FA7270EBEF8F90290A871866856F4AAB40E73019274EF3C31BBA8098` |
| 3 | 2,694,158 | `A35F5F1A44BC84A83EBC594C11116E476D42605884A45F62D96E1E332C053BF2` |
| 4 | 2,864,078 | `C9B81BB416745DF8CBDBF90D858D0B3AE5BBFE1F443CF09AE31E6E2437A438EA` |
| 5 | 3,308,203 | `0F35F9B35B0395A3D32F434D7B1A4F361CC33CEB042633D80BC388057B8DA279` |
| 6 | 3,472,556 | `F94C21EBDBC5CA423CBB3DBACB8C055920B548198DB6A1C38D91B389FC3FC1AB` |

## Audit policy

- Do not create scene locators, causal interpretations, or dialogue examples
  from these files while paragraph order is unresolved.
- Isolated passages may be used only as leads to re-check against a clean
  source; they are not considered verified evidence.
- Do not change `persona.yaml` merely to fit a decontextualized passage.
- The existing volume-level evidence index remains **provisional**.  It records
  prior interpretive conclusions, not the result of this attempted reread.
- Original novel text and temporary extraction output are not committed to the
  repository.

## Unblocking options

1. Preferred: provide clean EPUB/TXT files whose chapter paragraphs display in
   correct reading order.
2. Alternative: repair the separate scraper's anti-scramble handling and
   download volumes 1–6 again, then repeat this audit against new hashes.

After clean sources are available, expand `evidence-vol-01-06.yaml` from
volume-level summaries into records with stable evidence IDs, scene locators,
observations, interpretations, linked persona rule IDs, confidence, scope, and
counterexamples.
