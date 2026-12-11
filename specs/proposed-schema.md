# Proposed schema for vocabulary data

Status: proposal (not implemented)

## Goals
- Hold vocabulary from more than one source (`vocabula/llpsi`, `vocabula/wheelock`, ...).
- Support deduplicating and merging word lists across sources.
- Generate output formats from one authoritative source: the current flashcard `.txt`, printable lists, combined lists.

## Principles
1. **Structured data is authoritative.** The `.txt` lists are generated from it and are not edited by hand.
2. **Generation needs no inference.** Every printed piece is stored exactly as it is printed. Building a `.txt` file only looks values up and joins them; it never derives one form from another.

   For example, the data does not store a full genitive (`portūs`) and derive the ending `-ūs`: that means finding the part shared with `portus`, which is guesswork and often fails (`merx, -rcis`; `āter, -tra, -trum`; `iter, itineris`). The data stores the forms as written.

## Record format
One YAML file per unit (chapter or lesson), checked against a JSON Schema.

```yaml
# vocabula/llpsi/16.yaml
source: llpsi
unit: 16
title: Lingua Latina Per Se Illustrata - Capitulum 16
citation: by Hans H. Ørberg, ISBN 1585102385
version: "1.5"
credit: Original list by Paul Denisowski
entries:
  - pos: noun
    forms: [portus, -ūs]
    gender: m
    meanings: [harbor]
  - pos: noun
    forms: [septentriōnēs, -um]
    gender: mpl
    meanings: [north]
  - pos: adjective
    forms: [āter, -tra, -trum]
    meanings: [black, dark]
  - pos: verb
    forms: [intersum, interesse, interfuī, "-"]
    meanings: [be between]
  - pos: verb
    forms: [opperior, opperīrī, oppertus sum]
    meanings: ["wait (for)", await]
  - pos: conjunction
    forms: [cum]
    meanings: [when, since]
```

### File-level fields
| Field | Meaning |
|---|---|
| `source` | Source folder name, e.g. `llpsi`. |
| `unit` | Chapter or lesson number (integer). |
| `title`, `citation`, `version`, `credit` | Header lines of the generated `.txt`. |
| `entries` | Entries in display order. |

### Entry fields
| Field | Required | Meaning |
|---|---|---|
| `pos` | yes | Part of speech: `noun`, `adjective`, `verb`, `adverb`, `preposition`, `conjunction`, `pronoun`, `numeral`, `interjection`, `form` (single or irregular forms a chapter teaches), `term` (grammatical terms). |
| `forms` | yes | The headword forms, exactly as printed, in order. A missing principal part is `"-"`. |
| `gender` | nouns | Printed gender code: `m`, `f`, `n`, `mf`, `mpl`, `fpl`, `npl`. |
| `meanings` | yes | English meanings, each exactly as printed, brackets included. |
| `homograph` | no | Integer to tell apart entries that would otherwise share a matching key (see below). |
| `unit` | no | Overrides the file's `unit` for this entry. Not needed by the current LLPSI data. |
| `ref` | no | ID in an outside dictionary (Wiktionary, LiLa) to help with hard matches. |
| `needs_review` | no | `true` for entries imported from unrevised lists. |

## Generating the `.txt`
| `.txt` part | How it's built from the data |
|---|---|
| Header | Each file-level field becomes one `# ...` line, in a fixed order. `# end` goes last. |
| Headword | `forms` joined with `, `. If `gender` is set, `, {gender}.` is added. |
| Meanings | `meanings` joined with `, `. Each item is copied as is. |
| Chapter | `unit` converted to Roman numerals (a fixed calculation, not a guess). |
| Entry order | The same order as the data file. |
| Encoding | UTF-8 with a BOM and CRLF line endings. |

Each entry line is `headword : meanings : chapter`. `pos` isn't used for the `.txt`; it's for merging and other output formats.

## Deduplication and merging
Merging is separate from `.txt` generation and only feeds combined outputs.

- **Matching key:** `forms[0]` lowercased, macrons removed, `j→i` and `v→u`, plus `pos` (plus `homograph` if set). This matches `nāvigō` with a source that writes `navigo`, but keeps `cum` (conjunction) apart from `cum` (preposition). The current LLPSI lists already repeat `cum`, `quam`, `quod` and `vīs` across chapters with different meanings, so the headword text alone is not a safe key.
- **Merge by collecting:** a combined record lists every appearance (`{source: llpsi, unit: 16}`, `{source: wheelock, unit: 5}`) and keeps each meaning tagged with its source. Choosing which meanings to show is the exporter's job.
- **Outside IDs:** when `ref` is set, it decides the match over the matching key.

## Migration of the LLPSI lists
1. **One-time import** of the revised (v1.5) files into YAML by splitting on ` : ` and `, `. This step involves guessing (e.g. part of speech), so its output is reviewed. It is not part of the regular build. Splitting meanings on commas is safe for the current data: no bracketed note contains a comma.
2. **Round-trip check:** generate the `.txt` from the YAML and compare it byte for byte with the current file. Keep this as a test.
3. **Fixes made during migration**, the only expected differences in step 2:
   - extra spaces before ` : ` (several lines in chapters II and IV)
   - `lacrima, -ae. f.` (chapter VII)
   - `vās, vāsis n.` (chapter XXX)
   - chapter V's header says version 1.0 though it is revised
4. **Unrevised chapters (V and XIX–XXXV):** either finish revising them in `.txt` first, then import them, or import them with `needs_review: true` and revise the YAML directly.

Facts this relies on: in all 18 revised files, every entry's chapter field matches the file's chapter, so `unit` is stored once per file.

## Open questions
- YAML or TOML for the data files.
- Where generated `.txt` files live (committed next to the data, or built on demand).
- Whether to link entries to an outside dictionary (`ref`) from the start.
