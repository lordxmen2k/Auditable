"""Write the listings into the manuscript.

The manuscript holds a marker where a listing belongs:

    % LISTING:c1
    \begin{codeblock}
    \end{codeblock}

and this script replaces the body of that environment with the block of
the reference implementation the marker names. Nothing is typed twice:
the code in the book is the code in the repository, and the manuscript
gate checks that every listing is an ordered run of lines from the
implementation.

Usage:  python3 build/insert_listings.py [--check]
"""

import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import listings as L

ROOT = pathlib.Path(__file__).resolve().parent.parent
CH = ROOT / "source" / "chapters"

MARKER = re.compile(r"^% LISTING:([a-z0-9]+)[ \t]*\n", re.M)
BODY = re.compile(r"(\\begin\{codeblock\})(.*?)(\\end\{codeblock\})", re.S)


def apply_all(text, codes):
    out = []
    pos = 0
    for m in MARKER.finditer(text):
        name = m.group(1)
        b = BODY.search(text, m.end())
        if not b:
            raise SystemExit("no codeblock after the marker %% LISTING:%s" % name)
        out.append(text[pos:m.start()])
        out.append(m.group(0))
        out.append(text[m.end():b.start(2)])
        out.append("\n" + codes[name] + "\n")
        pos = b.end(2)
    out.append(text[pos:])
    return "".join(out)


def main():
    check_only = "--check" in sys.argv
    codes = {name: L.listing(name) for name in L.names()}
    used = []
    changed = []
    for path in sorted(CH.glob("ch*.tex")):
        text = path.read_text(encoding="utf-8")
        names = MARKER.findall(text)
        if not names:
            continue
        used.extend(names)
        new = apply_all(text, codes)
        if new != text:
            changed.append(path.name)
            if not check_only:
                path.write_text(new, encoding="utf-8")
    missing = [n for n in L.names() if n not in used]
    print("listings placed: %d of %d" % (len(used), len(L.names())))
    if missing:
        print("not placed: %s" % ", ".join(missing))
    print("rewritten: %s" % (", ".join(sorted(set(changed))) or "none"))
    return 1 if (missing or changed) and not check_only else 0


if __name__ == "__main__":
    sys.exit(main())
