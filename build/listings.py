"""The listings that appear in the book.

A listing in the book is code from the reference implementation and
nothing else. Each entry below names a block of the implementation by
the regular expression its first line matches and the regular expression
its first line after it matches, so that a listing cannot drift away
from the code it claims to be: the book is generated from the
implementation, and the manuscript gate checks the result.

The names are used in the manuscript as markers:

    % LISTING:c1
    \begin{codeblock}
    \end{codeblock}

build/insert_listings.py replaces the body of the environment with the
block named by the marker.
"""

import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
IMPL = ROOT / "code" / "audit_lab.py"

# name -> list of (start, end). The end is exclusive.
BLOCKS = {
    "criterion":  [(r"^PASS, FAIL, UNVERIFIABLE", r"^def audit_frame_independence")],
    "c1":         [(r"^def audit_frame_independence", r"^def audit_configuration_fidelity")],
    "c2":         [(r"^def audit_configuration_fidelity", r"^def audit_protocol_attachment")],
    "c3":         [(r"^def audit_protocol_attachment", r"^def probe_for")],
    "c4a":        [(r"^def audit_interference", r"^    # \(b\) distance to the decision boundary")],
    "c4b":        [(r"^    # \(b\) distance to the decision boundary", r"^    return criterion\(")],
    "c5":         [(r"^def audit_incident_record", r"^def split_docs")],
    "generators": [(r"^def t_case", r"^TRANSFORMS")],
    "group":      [(r"^TRANSFORMS = ", r"^def apply_fns")],
    "train":      [(r"^def train_pipeline", r"^def measure")],
    "features":   [(r"^def probe_for", r"^def _cosine")],
    "protocol":   [(r"^def make_protocol", r"^class Deployment")],
    "deploy":     [(r"^class Deployment", r"^class SealedEndpoint")],
    "sealed":     [(r"^class SealedEndpoint", r"^# =+")],
    "digest":     [(r"^def canonical", r"^def report_digest")],
    "auditpath":  [(r"^    results = \{\}$", r"^    # -- stage 7")],
    "regimes":    [(r"^    regimes = \{\}$", r"^    say\(\)$")],
}

SOURCE = IMPL.read_text(encoding="utf-8").split("\n")


def block(start, end):
    """The lines from the first line matching start up to the first line
    after it matching end."""
    i = next(j for j, l in enumerate(SOURCE) if re.match(start, l))
    j = next((k for k, l in enumerate(SOURCE[i + 1:], i + 1)
              if re.match(end, l)), len(SOURCE))
    return SOURCE[i:j]


def listing(name):
    """The text of a listing: one or more blocks, in the order given."""
    if name not in BLOCKS:
        raise KeyError("no such listing: %s" % name)
    out = []
    for start, end in BLOCKS[name]:
        out.extend(block(start, end))
    while out and out[-1] == "":
        out.pop()
    return "\n".join(out)


def names():
    return sorted(BLOCKS)


if __name__ == "__main__":
    for name in names():
        text = listing(name)
        bad = sorted({c for c in text if ord(c) > 127})
        print("%-11s %3d lines  non-ascii:%s"
              % (name, text.count("\n") + 1, "".join(bad) or "none"))
