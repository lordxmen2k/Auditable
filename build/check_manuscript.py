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

# The house opens a quotation with two grave accents and closes it
# with two apostrophes. The closing token used to carry a grave accent as
# well, which is a pattern the manuscript never contains, so the check
# below never fired on anything.
TICK = chr(96)
LTQ = TICK + TICK
RTQ = chr(39) + chr(39)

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
    # A LaTeX command standing next to a piece of punctuation leaves a
    # space in front of it that the source does not have. Both sides of
    # the comparison are compared without it.
    text = re.sub(r" ([,.;:!?])", r"\1", text)
    return text.strip()


def strip_tex(text):
    """
    Remove what is not prose: comments, figure, table and code
    environments, display mathematics, and every LaTeX command with its
    argument.
    What is left is the running text, which is what the word count is of.
    """
    text = re.sub(r"(?<!\\)%.*", "", text)
    text = re.sub(r"\\begin\{figure\*?\}.*?\\end\{figure\*?\}",
                  " ", text, flags=re.S)
    text = re.sub(r"\\begin\{table\*?\}.*?\\end\{table\*?\}",
                  " ", text, flags=re.S)
    # A listing of code is not running text. The word count is the count
    # of the prose, so a listing does not lengthen a chapter.
    text = re.sub(r"\\begin\{codeblock\*?\}.*?\\end\{codeblock\*?\}",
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


def not_in_order(body, impl):
    """The first line of a listing that is not an ordered run of lines
    from the implementation, or None if the whole listing is. A listing
    has to be the code and not a paraphrase of the code."""
    pos = 0
    for line in body:
        found = -1
        for j in range(pos, len(impl)):
            if impl[j].rstrip() == line.rstrip():
                found = j
                break
        if found < 0:
            return line
        pos = found + 1
    return None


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



def selected(argv):
    """The chapters to check, from --chapters=1,4-9. None means all."""
    for i, arg in enumerate(argv):
        if arg.startswith("--chapters"):
            spec = arg.split("=", 1)[1] if "=" in arg else argv[i + 1]
            out = set()
            for part in spec.split(","):
                if "-" in part:
                    a, b = part.split("-")
                    out.update(range(int(a), int(b) + 1))
                else:
                    out.add(int(part))
            return out
    return None


def main():
    want = selected(sys.argv)
    files = sorted(CH.glob("ch*.tex"))
    if want:
        files = [p for p in files if int(p.stem[2:]) in want]
        print("checking chapters: %s" % ", ".join(p.stem for p in files))
    else:
        check("44 chapter files present", len(files) == 44,
              "%d found" % len(files))
    if len(files) != 44 and "--partial" not in sys.argv and not want:
        print("run again with --partial to check the chapters that exist")
        return 1

    texts = {}
    for path in files:
        texts[path.stem] = path.read_text(encoding="utf-8")

    # Every chapter, whether or not it is being checked. The labels and
    # the references are properties of the book, so a subset of the
    # chapters still resolves them against the whole.
    all_texts = {}
    for path in sorted(CH.glob("ch*.tex")):
        all_texts[path.stem] = path.read_text(encoding="utf-8")

    # The part orientations live outside the chapters: they are set on the
    # part page and are not the running text of any chapter. They are still
    # prose, so they are held to the same rules about quotations,
    # identifiers, mathematics and forbidden words.
    ORI = ROOT / "source" / "orientations"
    orientations = {}
    if ORI.is_dir():
        for path in sorted(ORI.glob("*.tex")):
            orientations[path.stem] = path.read_text(encoding="utf-8")

    # ---- the shape of the book -------------------------------------
    bad_labels = []
    for key in sorted(texts):
        i = int(key[2:])
        if not re.search(r"\\label\{ch:%02d\}" % i, texts[key]):
            bad_labels.append(key)
    check("every chapter carries its label", not bad_labels,
          ", ".join(bad_labels))

    parts = []
    for key, text in texts.items():
        for m in re.finditer(r"\\part\{([^}]*)\}", text):
            parts.append((key, m.group(1)))
    expected = [("ch%02d" % n, t) for n, t in sorted(PART_STARTS.items())]
    if not want:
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
            n_open = len(re.findall(r"\\begin\{%s\}(?![a-zA-Z])" % env, text))
            n_close = len(re.findall(r"\\end\{%s\}(?![a-zA-Z])" % env, text))
            if n_open != n_close:
                bad_open.append("%s:%s %d/%d" % (key, env, n_open, n_close))
    check("every environment is closed", not bad_open, "; ".join(bad_open))

    # ---- damaged LaTeX --------------------------------------------------
    #
    # A command that has lost its backslash is the commonest way a text
    # file is damaged, and it compiles into nonsense rather than into an
    # error. The check is that no LaTeX command appears without one, and
    # that the braces balance in every file.
    COMMANDS = ("begin", "end", "item", "textbf", "emph", "input", "label",
                "ref", "idx", "section", "subsection", "chapter", "part",
                "caption", "frac", "text", "boxed", "hfill", "vspace")
    BARE = re.compile(r"(?<![\\\\A-Za-z])(" + "|".join(COMMANDS) + r")\{")
    damaged = []
    for key, text in list(texts.items()) + list(orientations.items()):
        for number, line in enumerate(text.split("\n"), 1):
            if line.lstrip().startswith("%"):
                continue
            m = BARE.search(line)
            if m:
                damaged.append("%s:%d %s" % (key, number, m.group(0)))
        if text.count("{") != text.count("}"):
            damaged.append("%s: braces do not balance" % key)
    check("no damaged LaTeX", not damaged, "; ".join(damaged[:8]))

    # ---- the plain-language notes ---------------------------------------
    #
    # A reader who has never opened any of the papers must be able to
    # follow the argument. The check is that every paper the book cites
    # for the first time is explained in plain words within a short
    # distance of that first use.
    PAPERS = [
        "1905.02175", "2608.27954", "2610.37656", "1706.04599",
        "2210.15097", "2101.11020", "2111.09388", "2608.25055",
        "1904.09751", "2602.10209", "2305.13673", "2309.14402",
        "2404.05405", "2003.12206", "2203.11171", "2209.10652",
        "2508.17456", "2402.02675", "1706.03762",
    ]
    NOTE = "\\begin{seamnote}{In plain terms}"
    order = []
    for key in sorted(texts):
        order.append((key, texts[key]))
    if not want:
        unexplained = []
        for paper in PAPERS:
            where = None
            for key, text in order:
                at = text.find("arXiv:" + paper)
                if at >= 0:
                    where = (key, text, at)
                    break
            if where is None:
                unexplained.append("arXiv:%s is cited nowhere" % paper)
                continue
            key, text, at = where
            note = text.find(NOTE, at)
            limit = text.find("\n\n", at)
            if note < 0 or (limit >= 0 and note > limit + 40):
                unexplained.append("arXiv:%s at %s has no note" % (paper, key))
        check("every paper cited is explained in plain terms at its first use",
              not unexplained, "; ".join(unexplained[:8]))
        n_notes = sum(t.count(NOTE) for t in texts.values())
        check("no paper is explained twice", n_notes == len(PAPERS),
              "%d notes for %d papers" % (n_notes, len(PAPERS)))

    # ---- the part orientations -----------------------------------------
    #
    # Each part opens with a plain account of what the part is for and
    # what it will establish. It is short, it is in running text, and it
    # is not the running text of any chapter, so it is counted on its own.
    check("seven part orientations", len(orientations) == 7,
          "%d found" % len(orientations))
    bad_ori = []
    for key in sorted(orientations):
        w = words(strip_tex(orientations[key]))
        if not (110 <= w <= 300):
            bad_ori.append("%s(%d)" % (key, w))
    check("each orientation is a short plain account of its part",
          not bad_ori, ", ".join(bad_ori))

    # ---- the listings ---------------------------------------------------
    #
    # A listing in the book is code from the reference implementation and
    # nothing else. The check is mechanical: the lines of every listing
    # must be an ordered run of lines of the implementation, so a listing
    # cannot be a paraphrase of the code or a fragment that the code does
    # not contain.
    impl = (ROOT / "code" / "audit_lab.py").read_text(
        encoding="utf-8").split("\n")
    bad_listing = []
    n_listings = 0
    for key, text in texts.items():
        for m in re.finditer(r"\\begin\{codeblock\}(.*?)\\end\{codeblock\}",
                             text, flags=re.S):
            n_listings += 1
            body = m.group(1).split("\n")
            if body and not body[0].strip():
                body = body[1:]
            if body and not body[-1].strip():
                body = body[:-1]
            defect = not_in_order(body, impl)
            if defect is not None:
                bad_listing.append("%s: %s" % (key, defect[:60]))
    check("every listing is code from the reference implementation, in order",
          not bad_listing, " | ".join(bad_listing[:6]))
    if not want:
        check("a listing stands at every gate", n_listings >= 15,
              "%d listings" % n_listings)

    # ---- references and figures ------------------------------------
    all_labels = set()
    dupes = []
    for key, text in all_texts.items():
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
    scan = dict(texts)
    scan.update(orientations)
    for key, text in scan.items():
        # A listing of code is not prose, and a string literal inside one
        # is not a quotation from a source.
        prose = re.sub(r"\\begin\{codeblock\}.*?\\end\{codeblock\}",
                       " ", text, flags=re.S)
        for m in re.finditer(LTQ + r"(.+?)" + RTQ, prose, flags=re.S):
            quotes.append((key, m.group(1)))
        for m in re.finditer(chr(34) + r"([^" + chr(34) + r"\\n]{12,})"
                             + chr(34), prose):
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
    for key, text in scan.items():
        for pat, kind in patterns:
            for m in re.finditer(pat, text):
                token = m.group(0).rstrip(".,;")
                if token not in identifiers:
                    bad_ids.append("%s: %s (%s)" % (key, token, kind))
    check("every identifier is on the verified list", not bad_ids,
          " | ".join(bad_ids[:10]))

    # ---- mathematics ------------------------------------------------
    defects = []
    for key, text in scan.items():
        defects.extend(math_defects(key, text))
    check("mathematics is in math mode", not defects,
          " | ".join(defects[:10]))

    # ---- the forbidden ----------------------------------------------
    forbidden = ["obviously", "clearly", "it is easy to see",
                 "of course", "simply", "just note that",
                 "TO BE WRITTEN", "NOT YET WRITTEN",
                 "has not been written yet", "10^{26}", "1e26"]
    hits = []
    for key, text in scan.items():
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
