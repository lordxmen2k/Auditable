#!/usr/bin/env python3
"""Insert index marks into the chapter sources.

One mark per term per chapter: the first occurrence of the term in each
chapter file gets an index mark immediately after it.

The script is idempotent and safe to re-run: it removes every mark it has
placed before it places any, so a mark can never end up nested inside
another one. A nested index is a runaway recursion, and the build dies with
a TeX capacity error that explains nothing.

Marks are not placed inside a label, a heading, a caption or an item
argument, because those are written to an auxiliary file and read back,
where the index expands again. Nor inside a verbatim region, where the mark
would be printed as literal text.

Usage:  python3 build/add_index.py
"""
import glob
import os
import re
import sys

TERMS = [
    ("Access regime", r"access regime"),
    ("Arrangement", r"arrangement"),
    ("Audit access", r"audit access|audit right"),
    ("Auditability", r"auditab"),
    ("Augmentation", r"augment"),
    ("Born rule", r"Born rule|Born's rule"),
    ("Closed regime", r"closed regime|closed provider|closed model"),
    ("Configuration", r"configuration"),
    ("Contextuality", r"contextual"),
    ("Correlator", r"correlator"),
    ("Decision boundary", r"decision boundary"),
    ("Discriminability rate", r"discriminability rate"),
    ("Drift", r"drift"),
    ("Ensemble", r"ensemble"),
    ("FAIL", r"\bFAIL\b"),
    ("Frame-independence", r"frame-independence|frame independence"),
    ("Gauge group", r"gauge group"),
    ("Gauge invariance", r"gauge invariance|gauge-invariant"),
    ("Incident record", r"incident record"),
    ("Interference index", r"interference index"),
    ("Interference margin", r"interference margin"),
    ("Irreversibility of measurement", r"irreversib"),
    ("Metamorphic relation", r"metamorphic"),
    ("Open regime", r"open regime|open provider"),
    ("PASS", r"\bPASS\b"),
    ("Protocol attachment", r"protocol attachment"),
    ("Reproduction", r"reproduction|reproduce"),
    ("Self-report", r"self-report"),
    ("Superposition", r"superposition"),
    ("UNVERIFIABLE", r"UNVERIFIABLE|unverifiable"),
    ("Wilson loop", r"Wilson loop"),
]

BLOCKED = re.compile(
    r"\\(label|caption|texttt|code|chapter|section|subsection|part|title|item)\["
    r"|\\(label|caption|texttt|code|chapter|section|subsection|part|title|"
    r"ref|eqref|pageref)\{")
MARK = re.compile(r"\\idx\{[^{}]*\}")
VERB_START = re.compile(r"\\begin\{(codeblock|verbatim|leanquote)\}")
VERB_END = re.compile(r"\\end\{(codeblock|verbatim|leanquote)\}")


def bounded(pattern):
    out = []
    for part in pattern.split("|"):
        if part.startswith("\\b") or part.endswith("\\b"):
            out.append(part)
        else:
            out.append(r"\b%s\b" % part)
    return "|".join(out)


def strip_marks(text):
    previous = None
    while previous != text:
        previous = text
        text = MARK.sub("", text)
    return text


def main():
    root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    files = sorted(glob.glob(os.path.join(root, "source", "chapters", "ch*.tex")))
    total = 0
    for path in files:
        with open(path, "r", encoding="utf-8") as handle:
            text = handle.read()
        text = strip_marks(text)
        lines = text.split("\n")
        verbatim = False
        for entry, pattern in TERMS:
            placed = False
            for n, line in enumerate(lines):
                if verbatim:
                    if VERB_END.search(line):
                        verbatim = False
                    continue
                if VERB_START.search(line):
                    verbatim = True
                    continue
                if line.lstrip().startswith("%"):
                    continue
                if BLOCKED.search(line):
                    continue
                spans = [m.span() for m in MARK.finditer(line)]
                match = None
                for candidate in re.finditer(bounded(pattern), line):
                    if any(a <= candidate.start() < b for a, b in spans):
                        continue
                    match = candidate
                    break
                if not match:
                    continue
                lines[n] = (line[:match.end()] + ("\\idx{%s}" % entry)
                            + line[match.end():])
                placed = True
                break
            if placed:
                total += 1
        with open(path, "w", encoding="utf-8") as handle:
            handle.write("\n".join(lines))
    print("marks inserted:", total)
    return 0


if __name__ == "__main__":
    sys.exit(main())
