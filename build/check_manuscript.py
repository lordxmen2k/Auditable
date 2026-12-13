#!/usr/bin/env python3
"""
The manuscript gate.

The house rules say that a chapter may only cite an identifier that has been
verified, and that every quotation must be verbatim from a document that is
held. Both of those are checked here, mechanically, against the research
directory, rather than left to the eye of a reader.

Usage:  python3 build/check_manuscript.py [--quiet]

Exit status is non-zero if any check fails.
"""
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
CH = ROOT / "source" / "chapters"
SOURCES = ROOT / "research" / "sources"
RESEARCH = ROOT / "research"

PART_STARTS = {1: "The Question", 7: "The Physics of Measurement",
               13: "The Five Criteria", 19: "The Audit in Practice",
               26: "The Access Regime", 33: "The Rules",
               39: "The Discipline"}

TICK = chr(96)
LTQ = TICK + TICK
RTQ = TICK + chr(39) + chr(39)

results = []


def check(name, ok, detail=""):
    results.append((name, bool(ok), detail))
    print("[%s] %s%s" % ("ok" if ok else "FAIL", name,
                           ("  " + detail) if detail else ""))
    return bool(ok)


def norm(text):
    """Collapse every run of whitespace to one space."""
    text = text.replace("\u2014", " ").replace("\u2013", " ")
    text = text.replace("\u2019", "'").replace("\u201c", chr(34))
    text = text.replace("\u201d", chr(34))
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def strip_tex(text):
    """
    Remove what is not prose: comments, figure and table environments,
    display mathematics, and every LaTeX command with its argument.
    What is left is the running text, which is what the word count is of.
    """
    text = re.sub(r"(?<!\\)%.*", "", text)
    text = re.sub(r"\\begin\{figure\*?\}.*?\\end\{figure\*?\}",
                  " ", text, flags=re.S)
    text = re.sub(r"\\begin\{table\*?\}.*?\\end\{table\*?\}",
                  " ", text, flags=re.S)
    text = re.sub(r"\\begin\{(?:equation|align|gather|multline)\*?\}"
                  r".*?\\end\{(?:equation|align|gather|multline)\*?\}",
                  " ", text, flags=re.S)
    text = re.sub(r"\$\$.*?\$\$", " ", text, flags=re.S)
    text = re.sub(r"\\\[.*?\\\]", " ", text, flags=re.S)
    text = re.sub(r"\$[^$]*\$", " ", text)
    text = re.sub(r"\\[a-zA-Z@]+\*?(\[[^\]]*\])?(\{[^{}]*\})*",
                  " ", text)
    text = text.replace("&", " ").replace("~", " ")
    text = re.sub(r"\\[^a-zA-Z]", " ", text)
    return text


def words(text):
    return len([w for w in re.findall(r"[A-Za-z0-9][A-Za-z0-9'\-]*", text)])


def corpus_fragments():
    """The held documents as a list, so a failure can name its source."""
    docs = []
    for path in sorted(SOURCES.rglob("*")):
        if path.is_file() and path.suffix in (".txt", ".html", ".htm", ".md"):
            try:
                docs.append((path.name,
                             norm(path.read_text(encoding="utf-8",
                                                 errors="replace"))))
            except Exception:
                pass
    for name in ("IDENTIFIERS.md", "exposition.md", "source_ledger.md",
                 "research_log.md"):
        path = RESEARCH / name
        if path.exists():
            docs.append((name,
                         norm(path.read_text(encoding="utf-8",
                                             errors="replace"))))
    return docs


MATH_COMMANDS = [
    "sigma", "varepsilon", "vartheta", "varphi", "mathcal", "mathbb",
    "frac", "sum", "min", "max", "prod", "int", "infty", "neq", "leq",
    "geq", "approx", "equiv", "propto", "partial", "nabla", "lambda",
    "mu", "tau", "theta", "alpha", "beta", "gamma", "delta", "rho",
    "phi", "psi", "omega", "kappa", "epsilon", "hat", "bar", "tilde",
    "dot", "vec", "cdot", "times", "land", "lor", "oplus", "otimes",
    "subset", "cup", "cap", "in", "notin", "forall", "exists",
    "leftarrow", "rightarrow", "Rightarrow", "Leftarrow", "iff", "mid",
    "parallel", "perp", "Pr", "Tr", "negl", "Adv", "Prob",
]
TEXT_MATH = re.compile(r"\\(" + "|".join(MATH_COMMANDS) + r")(?![a-zA-Z])")
BAD_ACCENT = re.compile(r"\\\.|\\=")


def math_spans(text):
    """The character ranges of a file that are inside mathematics."""
    spans = []
    for m in re.finditer(r"\\\[.*?\\\]", text, flags=re.S):
        spans.append((m.start(), m.end()))
    for m in re.finditer(r"\$[^$]*\$", text):
        spans.append((m.start(), m.end()))
    for m in re.finditer(r"\\\((.*?)\\\)", text, flags=re.S):
        spans.append((m.start(), m.end()))
    for m in re.finditer(
            r"\\begin\{(equation|align|gather|multline|displaymath)\*?\}"
            r".*?\\end\{\1\*?\}", text, flags=re.S):
        spans.append((m.start(), m.end()))
    return spans


def math_defects(key, text):
    """
    Mathematics written in text mode, and accent commands used in math
    mode. Both are typesetting faults: a math symbol outside math mode
    asks the text font for a glyph it does not carry, and an accent in
    math mode is a command LaTeX refuses.
    """
    body = re.sub(r"(?<!\\)%.*", "", text)
    spans = math_spans(body)
    found = []
    offset = 0
    for number, line in enumerate(body.split("\n"), 1):
        for m in TEXT_MATH.finditer(line):
            if not any(a <= offset + m.start() < b for a, b in spans):
                found.append("%s:%d \\%s in text mode"
                             % (key, number, m.group(1)))
        for m in BAD_ACCENT.finditer(line):
            if any(a <= offset + m.start() < b for a, b in spans):
                found.append("%s:%d %s in math mode"
                             % (key, number, m.group(0)))
        offset += len(line) + 1
    return found



def main():
    files = sorted(CH.glob("ch*.tex"))
    check("44 chapter files present", len(files) == 44,
          "%d found" % len(files))
    if len(files) != 44 and "--partial" not in sys.argv:
        print("run again with --partial to check the chapters that exist")
        return 1

    texts = {}
    for path in files:
        texts[path.stem] = path.read_text(encoding="utf-8")

    # ---- the shape of the book -------------------------------------
    bad_labels = []
    for i in range(1, 45):
        key = "ch%02d" % i
        text = texts.get(key, "")
        if not re.search(r"\\label\{ch:%02d\}" % i, text):
            bad_labels.append(key)
    check("every chapter carries its label", not bad_labels,
          ", ".join(bad_labels))

    parts = []
    for key, text in texts.items():
        for m in re.finditer(r"\\part\{([^}]*)\}", text):
            parts.append((key, m.group(1)))
    expected = [("ch%02d" % n, t) for n, t in sorted(PART_STARTS.items())]
    check("seven parts, each at the head of its own part",
          parts == expected,
          "; ".join("%s=%s" % p for p in parts))

    bad_end = []
    for key, text in texts.items():
        tail = text.rstrip()
        if not (tail.endswith("\\end{keytakeaways}")
                or tail.endswith("\\end{commonmyths}")):
            bad_end.append(key)
    check("every chapter ends with takeaways or myths", not bad_end,
          ", ".join(bad_end))

    bad_open = []
    for key, text in texts.items():
        for env in ("keytakeaways", "commonmyths", "itemize", "enumerate",
                    "description", "takeaway", "mythbox", "deeper",
                    "seamnote", "notice", "theorem", "proof", "table",
                    "figure", "tabularx", "codeblock"):
            n_open = len(re.findall(r"\\begin\{%s\}" % env, text))
            n_close = len(re.findall(r"\\end\{%s\}" % env, text))
            if n_open != n_close:
                bad_open.append("%s:%s %d/%d" % (key, env, n_open, n_close))
    check("every environment is closed", not bad_open, "; ".join(bad_open))

    # ---- references and figures ------------------------------------
    all_labels = set()
    dupes = []
    for key, text in texts.items():
        for m in re.finditer(r"\\label\{([^}]*)\}", text):
            if m.group(1) in all_labels:
                dupes.append(m.group(1))
            all_labels.add(m.group(1))
    check("no duplicate labels", not dupes, ", ".join(dupes))

    bad_ref = []
    for key, text in texts.items():
        for m in re.finditer(
                r"\\(?:ref|eqref|figref|tabref|autoref)\{([^}]*)\}", text):
            if m.group(1) not in all_labels:
                bad_ref.append("%s -> %s" % (key, m.group(1)))
    check("every cross-reference resolves", not bad_ref, ", ".join(bad_ref))

    bad_fig = []
    for key, text in texts.items():
        for m in re.finditer(
                r"\\includegraphics(?:\[[^\]]*\])?\{([^}]*)\}", text):
            target = (ROOT / "source" / m.group(1)).resolve()
            if not target.exists():
                bad_fig.append("%s -> %s" % (key, m.group(1)))
    check("every figure file exists", not bad_fig, ", ".join(bad_fig))

    bad_figref = []
    for key, text in texts.items():
        for m in re.finditer(r"\\(?:figref|tabref)\{([^}]*)\}", text):
            if m.group(1) not in all_labels:
                bad_figref.append("%s -> %s" % (key, m.group(1)))
    check("every figure and table reference resolves", not bad_figref,
          ", ".join(bad_figref))

    # ---- the length ------------------------------------------------
    counts = {}
    for key, text in texts.items():
        counts[key] = words(strip_tex(text))
    short = [k for k in sorted(counts) if counts[k] < 1700]
    long_ = [k for k in sorted(counts) if counts[k] > 2100]
    detail = ""
    if short:
        detail += "short: " + ", ".join("%s(%d)" % (k, counts[k])
                                        for k in short)
    if long_:
        detail += ("; long: " if detail else "long: ") + ", ".join(
            "%s(%d)" % (k, counts[k]) for k in long_)
    check("every chapter is 1,700 to 2,100 words", not short and not long_,
          detail)

    # ---- the figures ------------------------------------------------
    mismatched = []
    for key, text in texts.items():
        for m in re.finditer(
                r"\\includegraphics(?:\[[^\]]*\])?\{([^}]*)\}(.*?)\\end\{figure\}",
                text, flags=re.S):
            target = m.group(1).split("/")[-1]
            lm = re.search(r"\\label\{([^}]*)\}", m.group(2))
            if not lm:
                mismatched.append("%s: a figure with no label" % key)
                continue
            expect = "fig_" + lm.group(1).replace("fig:", "") + ".pdf"
            if target != expect:
                mismatched.append("%s: %s labelled %s" % (key, target, lm.group(1)))
    check("every figure file and its label agree", not mismatched,
          " | ".join(mismatched[:8]))

    # ---- quotations ------------------------------------------------
    docs = corpus_fragments()
    corpus = norm(" \n ".join(d for _, d in docs))
    quotes = []
    for key, text in texts.items():
        for m in re.finditer(LTQ + r"(.+?)" + RTQ, text, flags=re.S):
            quotes.append((key, m.group(1)))
        for m in re.finditer(chr(34) + r"([^" + chr(34) + r"\\n]{12,})"
                             + chr(34), text):
            quotes.append((key, m.group(1)))
    unverified = []
    for key, raw in quotes:
        cleaned = strip_tex(raw)
        frags = re.split(r"\s*(?:\[\.\.\.\]|\.\.\.|"
                         r"\[\s*\.\.\.\s*\])\s*", cleaned)
        frags = [f for f in frags if len(f.strip()) >= 8]
        if not frags:
            continue
        for frag in frags:
            f = norm(frag)
            if not f or f in corpus:
                continue
            found = None
            for dname, dtext in docs:
                if f in dtext:
                    found = dname
                    break
            if found is None:
                unverified.append("%s: %s" % (key, f[:70]))
    check("every quotation is verbatim from a held document", not unverified,
          ("%d unverified: " % len(unverified))
          + " | ".join(unverified[:8]))

    # ---- identifiers ------------------------------------------------
    identifiers = (RESEARCH / "IDENTIFIERS.md").read_text(encoding="utf-8")
    patterns = [
        (r"\b\d{1,3} FR \d{3,6}\b", "Federal Register citation"),
        (r"\barXiv:\d{4}\.\d{4,5}\b", "arXiv identifier"),
        (r"\b10\.\d{4,9}/[A-Za-z0-9./_;:-]+", "DOI"),
        (r"\bCETS \d+\b", "treaty number"),
        (r"\b\d+ F\.3d \d+\b", "case citation"),
    ]
    bad_ids = []
    for key, text in texts.items():
        for pat, kind in patterns:
            for m in re.finditer(pat, text):
                token = m.group(0).rstrip(".,;")
                if token not in identifiers:
                    bad_ids.append("%s: %s (%s)" % (key, token, kind))
    check("every identifier is on the verified list", not bad_ids,
          " | ".join(bad_ids[:10]))

    # ---- mathematics ------------------------------------------------
    defects = []
    for key, text in texts.items():
        defects.extend(math_defects(key, text))
    check("mathematics is in math mode", not defects,
          " | ".join(defects[:10]))

    # ---- the forbidden ----------------------------------------------
    forbidden = ["obviously", "clearly", "it is easy to see",
                 "TO BE WRITTEN", "NOT YET WRITTEN",
                 "has not been written yet", "10^{26}", "1e26"]
    hits = []
    for key, text in texts.items():
        low = text.lower()
        for phrase in forbidden:
            if phrase.lower() in low:
                hits.append("%s: %s" % (key, phrase))
    check("no forbidden phrase or figure", not hits, "; ".join(hits))

    print()
    print("chapters: %d   words: %d   mean: %d"
          % (len(counts), sum(counts.values()),
             sum(counts.values()) // max(1, len(counts))))
    failed = [n for n, ok, _ in results if not ok]
    if failed:
        print("FAILED: %d check(s): %s" % (len(failed), "; ".join(failed)))
        return 1
    print("manuscript gate: all checks pass")
    return 0


if __name__ == "__main__":
    sys.exit(main())
