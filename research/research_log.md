# The research log — Auditable

A record of what was done, in the order it was done, with the numbers it
produced. The sources are in research/sources/; the identifiers are in
research/IDENTIFIERS.md.

---

## 13 December 2026

**The repository was created.** lordxmen2k/Auditable, public, empty. The
skeleton carries over the house machinery from the previous books — the
manuscript gate, the PDF gate, the figure builder, the cover build, the
palette and the fonts — so that the build is identical in kind. The DOI
written into source/identity.tex is the owner's reservation,
10.5281/zenodo.25080741, in one place and nowhere else.

**The code came first, because it is the argument in executable form.**
The reference implementation of the five criteria was written and tested
before the book: 23 selftest checks, each showing that a gate catches the
defect it exists for. Two runs produce byte-identical reports. The report
digest is 212afe94aa82000ca14c194d in the last run.

**The first experiment produced a negative result, which is the book's
most useful finding.** Three pipelines were built from one corpus and one
split. The plain pipeline fails the frame-independence gate with 53
violations. Augmenting the training set over the gauge group does not
repair it: the character-length weight is +0.4211 before augmentation and
+0.4174 after, because the feature is both predictive and gauge-variant,
and a feature carrying real signal cannot be averaged away. Only removing
the feature from the extractor and canonicalising the synonyms clears the
gate, with a drift of exactly zero.

**Two criteria were sharpened because the first version was wrong.**
The frame-independence gate originally used an absolute confidence
tolerance and passed a model with a 0.42 weight on formatting, because a
saturated model's reported confidence barely moves while its internal
geometry moves a great deal. The gate now measures drift relative to the
model's own distance from its decision boundary. Separately, the
interference audit originally compared arbitrary words; it now examines the
model's strongest beliefs, excludes function words, and probes with
in-domain sentences, and the discrimination rate it reports is 1.0 on the
reference model.

**The identifier check found three wrong identifiers and two wrong
DOIs.** arXiv:1807.02100 is a paper on cyclotomic integers, not the
adversarial-features paper, which is arXiv:1905.02175; arXiv:2207.06004
is a paper on Lippmann photography, not the minimum-Bayes-risk paper,
which is arXiv:2111.09388; arXiv:2010.11929 is the vision transformer,
not the reproducibility report, which is arXiv:2003.12206. The DOIs for
Einstein's 1916 paper and for Wilson's 1974 paper were both wrong, and
both are now right: 10.1002/andp.19163540702 and 10.1103/PhysRevD.10.2445.
The last of those resolves to a paper whose title is "Confinement of
quarks", which is the paper the book must cite.

**Thirty-four of thirty-five identifiers now resolve to the record the
book means**, and the verifier checks the title as well as the resolution,
so a wrong identifier that resolves cannot pass. Two hosts refuse
automated access and are recorded with the evidence of how they were
confirmed: the Internet Archive copy of Einstein's 1922 book and the
OECD's AI principles page.

**The AI Act is held from the Publications Office.** EUR-Lex answers
automated requests with a challenge and an empty body; the Cellar
resource at publications.europa.eu serves the official text when the
client asks for XHTML. Both the original 2024 text and the consolidated
text of 27 July 2026 are held, and eight articles are extracted into a
quotable file.

**The ledger was written with twelve findings**, each tied to a held
document and to the criterion it supports, and with nine open items that
have not yet been verified and therefore may not be used.

---

## Still open

The manuscript has not been written. The parts are specified and the
chapter list is fixed, but 44 chapters of prose do not yet exist, and the
figures do not exist either. The cover plates do not exist. The next work
is the writing phase, the figures, and then the build.
