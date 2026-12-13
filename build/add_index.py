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
    ("Access layer", r"access layer"),
    ("Access profile", r"access profile"),
    ("Addressee", r"addressee"),
    ("Algorithm filing", r"algorithm filing"),
    ("Annotation rules", r"annotation rules"),
    ("Audit right", r"audit right"),
    ("Bernstein", r"Bernstein"),
    ("Blaze", r"Blaze"),
    ("Chokepoint", r"chokepoint"),
    ("Closed-weight model", r"closed-weight model|closed model"),
    ("Compliance cost", r"compliance cost"),
    ("Compelled access", r"compelled access"),
    ("Compute layer", r"compute layer"),
    ("Compute tracking", r"compute tracking"),
    ("Council of Europe", r"Council of Europe"),
    ("Derivatives layer", r"derivatives layer"),
    ("Digital Omnibus", r"Digital Omnibus"),
    ("Duty stack", r"duty stack"),
    ("Enforcement Decree, Korea", r"Enforcement Decree"),
    ("Energy-use signature", r"energy-use signature"),
    ("Escrowed Encryption Standard", r"Escrowed Encryption Standard|FIPS 185"),
    ("Fine-tuning integrity", r"fine-tuning integrity|model difference proof"),
    ("FLOPs threshold", r"FLOPs"),
    ("Framework Convention", r"Framework Convention"),
    ("Free and open-source licence", r"free and open-source licence"),
    ("Gate index", r"gate index"),
    ("General-purpose AI model", r"general-purpose AI model"),
    ("Hosted endpoint", r"hosted endpoint|hosted service|hosted provider"),
    ("Incidence", r"incidence"),
    ("Information layer", r"information layer"),
    ("Irreversibility", r"irreversib"),
    ("Key escrow", r"key escrow|escrow"),
    ("Keys under doormats", r"[Kk]eys under doormats"),
    ("Model Openness Framework", r"Model Openness Framework"),
    ("Open Source AI Definition", r"Open Source AI Definition"),
    ("Open-weight release", r"open-weight release|open weight"),
    ("Openness index", r"[Oo]penness [Ii]ndex"),
    ("Partial order", r"partial order"),
    ("Provider", r"\bprovider"),
    ("Provenance", r"provenance"),
    ("RAISE Act", r"RAISE Act"),
    ("Revocability", r"revocab"),
    ("SAFE AI Act", r"SAFE AI Act"),
    ("Serious incident", r"serious incident|critical incident"),
    ("Service layer", r"service layer"),
    ("Six-tuple", r"six-tuple"),
    ("Systemic risk", r"systemic risk"),
    ("Texas TRAIGA", r"TRAIGA"),
    ("Transparency index", r"[Tt]ransparency [Ii]ndex"),
    ("Verifiability duty", r"verifiability duty"),
    ("Verifiability gap", r"verifiability gap"),
    ("Weights layer", r"weights layer"),
    ("Zero-knowledge proof", r"zero-knowledge proof"),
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
