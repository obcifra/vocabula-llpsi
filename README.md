## Vocabula LLPSI
Illa sunt vocabula quae in LLPSI Capitulis I-XXXV reperiuntur.
Discipulus vocabula exerceat ut scientiam linguae Latinae melioret.
Discipulus utatur schedis vel tabulis ut vocabula discat.

Emitte "Lingua Latina per Se Illustrata" auctore Hans H. Ørberg.

## Conventions for word lists
Each chapter has its own list in `vocabula/llpsi_NN.txt`, where `NN` is the two-digit chapter number.
The lists were first made by Paul Denisowski (version 1.0). They are being revised one chapter at a time
into the format below (version 1.5). Chapters I–XVIII have been revised so far
(chapter V is revised, but its header still reads version 1.0).

### File format
- UTF-8 with a byte-order mark (BOM) and Windows (CRLF) line endings. Keep these when you edit a file.
- Lines that start with `#` are comments. `combine.py` skips them.
- Every file opens with this header:
  ```
  # Lingua Latina Per Se Illustrata - Capitulum 16
  # by Hans H. Ørberg, ISBN 1585102385
  # Version 1.5
  # Original list by Paul Denisowski
  ```
- Every file ends with the line `# end`.

### Entry format
Each word has one line with three fields, separated by ` : ` (space, colon, space):

```
Latin headword : English meaning(s) : chapter
```

- **Chapter**: the chapter where the word first appears, in Roman numerals (`XVI`).
- **English meanings**: separated by commas. Parentheses hold clarifications, e.g. `draw (water), bail`.
- **Latin**: long vowels carry macrons (`ā ē ī ō ū`).

### Headwords by part of speech
| Part of speech | Form | Example |
|---|---|---|
| Noun | nominative, genitive ending, gender (`m.`, `f.`, `n.`; plural-only nouns use `mpl.`, `fpl.`, `npl.`) | `portus, -ūs, m. : harbor : XVI` |
| Adjective (1st/2nd declension) | masculine, feminine and neuter endings | `āter, -tra, -trum : black, dark : XVI` |
| Adjective (3rd declension) | nominative, neuter ending | `omnis, -e : all, every : XIV` |
| Comparative | masculine/feminine, neuter ending | `prior, -ius : first, former, front- : XV` |
| Verb | four principal parts written out in full: 1st person singular present, present infinitive, 1st person singular perfect, supine | `nāvigō, nāvigāre, nāvigāvī, nāvigātum : sail : XVI` |
| Deponent / semi-deponent verb | present, infinitive, perfect participle + `sum` | `sequor, sequī, secūtus sum : follow : XVI`<br>`gaudeō, gaudēre, gāvīsus sum : be glad : XI` |
| Verb with a missing principal part | `-` in place of the missing part | `intersum, interesse, interfuī, - : be between : XVI` |
| Irregular, impersonal or single forms the chapter teaches | the form as it appears in the text | `fit : it happens, it becomes : XVI` |
| Adverb, preposition, conjunction, numeral, pronoun | the word alone, or its listed forms | `propter : because of : XVI` |

Grammatical terms the chapter introduces (e.g. `dēpōnēns`, `participium`) are listed too.

### Revising a chapter
1. Change `# Version 1.0` to `# Version 1.5`, and replace the author line with `# Original list by Paul Denisowski`.
2. Add the chapter field (` : XVI`) to every entry.
3. Rewrite verbs from the old short form (`opperīrī, -ertum`) as full principal parts (`opperior, opperīrī, oppertus sum`).
4. Fix typos and missing macrons. Clarify or add English meanings where useful.
5. Do not leave old-format lines in the file: every entry line must end with a chapter field.
6. Update the "revised so far" range in this README.

### Checking a list
`tools/vocab_check.py` checks a list against these conventions. `--fix` adds the BOM and CRLF line endings
and fixes spacing around ` : ` (it never changes words). `--dupes vocabula` lists headwords that already
appear in another chapter's list.
```
python tools/vocab_check.py --fix --dupes vocabula vocabula/llpsi_19.txt
```

### Importing a list from a scan
Attach a photo or PDF of a vocabulary list to a Claude Code prompt in this repository, e.g.
"Import this scan as chapter XIX". The `import-vocab-scan` skill (`.claude/skills/import-vocab-scan/`)
transcribes it, converts it to the format above, runs the checker, and reports uncertain readings.
