---
name: import-vocab-scan
description: Turn a photo or PDF scan of a Latin vocabulary list into a chapter word list in this repository's vocabula/ format. Use when the user attaches or points to an image or PDF of a vocabulary list and wants it as an LLPSI-style list.
---

# Import a vocabulary scan

The format is defined in README.md, "Conventions for word lists". Read that section first; it wins over anything here.

## 1. Get the pages
- Attached images and PDFs can be read directly with the Read tool.
- A PDF over 10 pages: read it with `pages` in ranges of up to 20. If the pages are hard to read, render them at a higher resolution:
  `pdftoppm -r 200 -png scan.pdf <scratchpad>/page`, then Read each PNG.
- A phone photo that is sideways or upside down: rotate it with Pillow before reading.

## 2. Settle the target
- Chapter number: take it from the scan's heading. If the scan doesn't show it, ask the user.
- Output file: `vocabula/llpsi_NN.txt` (two-digit NN).
  - The file does not exist: create it.
  - It exists at version 1.0: this is a revision. Keep the existing entries, follow "Revising a chapter" in the README, and use the scan to add missing words and fix meanings.
  - It exists at version 1.5: merge. Add words that are missing, and report every difference instead of silently overwriting.
- For a list that is not from LLPSI (another textbook, a teacher's own list), ask the user where to write it before writing anything to vocabula/.

## 3. Transcribe verbatim
Write the transcription in the scratchpad exactly as printed, one entry per line, columns read top to bottom and left column first. Do not fix anything yet. Mark unreadable characters with `[?]` and list them for the user.

## 4. Normalize each entry
Follow the README's part-of-speech table. Common conversions from handouts:

| Scan shows | Write |
|---|---|
| no macrons (`tectum`) | macrons restored (`tēctum`) |
| `-ntis m.`, `m/f`, `m`, `npl` | `-entis, m.`, `mf.`, `m.`, `npl.` |
| `bonus 3`, `bonus, -a, -um` | `bonus, -a, -um` |
| `mitto, -ere, misi, missum` | `mittō, mittere, mīsī, missum` |
| `convenio 4`, `amo 1` | all four principal parts written out |
| `osculor, -ari` (deponent) | `ōsculor, ōsculārī, ōsculātus sum` |
| `(+abl.)`, `(+acc.)` | keep, as `(+abl)`, `(+acc)` after the meaning |
| `word - meaning`, `word = meaning` | `word : meaning : XIX` |

- Keep the scan's English meanings. Add a common meaning only when the scan's is misleading on its own.
- Order: keep the scan's order.
- When you are not sure of a macron or a principal part, still write your best form, and list it in the report.

## 5. Check
```
python tools/vocab_check.py --fix --dupes vocabula vocabula/llpsi_NN.txt
```
- `--fix` writes the BOM and CRLF line endings and fixes spacing. It never changes words.
- Fix every problem it reports and run it again until the file is OK.
- `seen before` lines list headwords already in another chapter. The chapter field is the chapter where the word first appears, so for each:
  same meaning as the earlier list → leave it out of this chapter and say so; a new meaning → keep it in this chapter.

## 6. Report to the user
- How many entries were read, written, merged or left out.
- Every `[?]` reading and every uncertain macron or principal part.
- The `seen before` decisions.
- Update the "revised so far" range in README.md if this finished a revision.
