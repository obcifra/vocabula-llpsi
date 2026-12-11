#!/usr/bin/env python3
"""Check (and optionally normalize) word lists in the vocabula/ format.

Usage:
    python tools/vocab_check.py FILE [FILE ...]        # report problems
    python tools/vocab_check.py --fix FILE [FILE ...]  # normalize, then report
    python tools/vocab_check.py --dupes vocabula FILE  # also list headwords
                                                       # already in other lists

--fix rewrites the file as UTF-8 with BOM and CRLF line endings, trims trailing
whitespace and normalizes the field separator to ' : '. It never changes words.
Exit status is 1 if any problem remains, so the script can gate a commit.
See README.md, "Conventions for word lists", for the format.
"""
import argparse
import re
import sys
import unicodedata
from pathlib import Path

BOM = b"\xef\xbb\xbf"
HEADER = [
    re.compile(r"# Lingua Latina Per Se Illustrata - Capitulum (\d+)$"),
    re.compile(r"# by Hans H\. Ørberg, ISBN 1585102385$"),
    re.compile(r"# Version 1\.5$"),
    re.compile(r"# Original list by Paul Denisowski$"),
]
ROMAN = re.compile(r"^M{0,3}(CM|CD|D?C{0,3})(XC|XL|L?X{0,3})(IX|IV|V?I{0,3})$")
GENDERS = {"m.", "f.", "n.", "mf.", "mpl.", "fpl.", "npl."}


def to_roman(n: int) -> str:
    out = ""
    for value, sym in [(1000, "M"), (900, "CM"), (500, "D"), (400, "CD"),
                       (100, "C"), (90, "XC"), (50, "L"), (40, "XL"),
                       (10, "X"), (9, "IX"), (5, "V"), (4, "IV"), (1, "I")]:
        while n >= value:
            out, n = out + sym, n - value
    return out


def strip_macrons(s: str) -> str:
    return "".join(c for c in unicodedata.normalize("NFD", s)
                   if unicodedata.category(c) != "Mn")


def key(headword: str) -> str:
    """Lookup key for a headword: first form, no macrons, lower case."""
    return strip_macrons(headword.split(",")[0].strip()).lower()


def normalize_line(line: str) -> str:
    line = line.rstrip()
    if line.startswith("#"):
        return line
    return re.sub(r"\s*:\s*", " : ", line.replace("\t", " ")).strip()


def fix(path: Path) -> None:
    text = path.read_bytes().removeprefix(BOM).decode("utf-8")
    lines = [normalize_line(l) for l in text.splitlines()]
    while lines and not lines[-1]:
        lines.pop()
    path.write_bytes(BOM + ("\r\n".join(lines) + "\r\n").encode("utf-8"))


def check(path: Path) -> list[str]:
    problems = []
    raw = path.read_bytes()
    if not raw.startswith(BOM):
        problems.append("no UTF-8 byte-order mark")
    text = raw.removeprefix(BOM).decode("utf-8")
    if "\n" in text.replace("\r\n", ""):
        problems.append("line endings are not all CRLF")
    lines = text.splitlines()

    for i, pattern in enumerate(HEADER):
        if i >= len(lines) or not pattern.match(lines[i].rstrip()):
            problems.append(f"line {i + 1}: header should match {pattern.pattern!r}")
    m = HEADER[0].match(lines[0].lstrip("﻿")) if lines else None
    chapter = to_roman(int(m.group(1))) if m else None
    if not lines or lines[-1].strip() != "# end":
        problems.append("last line is not '# end'")

    seen = {}
    for n, line in enumerate(lines, 1):
        if line.startswith("#") or not line.strip():
            if not line.strip():
                problems.append(f"line {n}: blank line")
            continue
        if line != normalize_line(line):
            problems.append(f"line {n}: spacing (run --fix): {line!r}")
        fields = [f.strip() for f in line.split(" : ")]
        if len(fields) != 3:
            problems.append(f"line {n}: expected 'Latin : English : chapter': {line!r}")
            continue
        latin, english, numeral = fields
        if not latin or not english:
            problems.append(f"line {n}: empty field: {line!r}")
        if not ROMAN.match(numeral) or not numeral:
            problems.append(f"line {n}: chapter field {numeral!r} is not a Roman numeral")
        elif chapter and numeral != chapter:
            problems.append(f"line {n}: chapter {numeral} differs from file's {chapter} "
                            "(fine only if the word was first taught earlier)")
        parts = [p.strip() for p in latin.split(",")]
        if len(parts) == 3 and parts[1].startswith("-") \
                and not parts[2].startswith("-") and parts[2] not in GENDERS:
            problems.append(f"line {n}: noun gender {parts[2]!r} not one of {sorted(GENDERS)}")
        if len(parts) == 2 and re.search(r"(āre|ēre|ere|īre|ī)$", parts[0]) \
                and parts[1].startswith("-"):
            problems.append(f"line {n}: old short verb form, write all principal parts: {latin!r}")
        k = key(latin)
        if k in seen:
            problems.append(f"line {n}: '{k}' already on line {seen[k]}")
        seen.setdefault(k, n)
    return problems


def index(directory: Path, exclude: set[Path]) -> dict[str, list[str]]:
    found: dict[str, list[str]] = {}
    for p in sorted(directory.glob("*.txt")):
        if p.resolve() in exclude:
            continue
        for line in p.read_text(encoding="utf-8-sig").splitlines():
            if line.startswith("#") or " : " not in line:
                continue
            found.setdefault(key(line.split(" : ")[0]), []).append(f"{p.name}: {line}")
    return found


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("files", nargs="+", type=Path)
    ap.add_argument("--fix", action="store_true", help="normalize encoding and spacing first")
    ap.add_argument("--dupes", type=Path, metavar="DIR",
                    help="list headwords that already appear in DIR's word lists")
    args = ap.parse_args()

    status = 0
    for path in args.files:
        if args.fix:
            fix(path)
        problems = check(path)
        print(f"{path}: {'OK' if not problems else f'{len(problems)} problem(s)'}")
        for p in problems:
            print(f"  {p}")
        status |= bool(problems)
        if args.dupes:
            known = index(args.dupes, {path.resolve()})
            for line in path.read_text(encoding="utf-8-sig").splitlines():
                if line.startswith("#") or " : " not in line:
                    continue
                for hit in known.get(key(line.split(" : ")[0]), []):
                    print(f"  seen before: {line.split(' : ')[0]!r} -> {hit}")
    return status


if __name__ == "__main__":
    sys.exit(main())
