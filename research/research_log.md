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

## 14 December 2026

**The manuscript was written in seven parts, and it is finished.** Forty-four
chapters, seven part heads at chapters 1, 7, 13, 19, 26, 33 and 39. The
gate counts a mean of 1,848 words a chapter, with the shortest at 1,700 and
the longest at 2,100. Every quotation in the manuscript was found verbatim
in a held document and every identifier was found on the list that the
machine check generates, so the gate passes with nothing left unverified.

**The figures were computed and then laid out again.** Eight figures, each
computed from the reference implementation or from the ledger. The first
build of the collision detector found twenty-two collisions: column text
running off the canvas in two figures, overlapping cell labels in two more,
and a caption sitting on top of the last row in a fifth. Three things were
wrong underneath them. The axes did not fill the canvas, so a position
computed in inches was not the position on the page. The canvas was being
cropped to its tight bounding box, which silently changed the width of
every figure and with it the size of every label in it. And the box helper
drew no text at all unless it was asked to wrap, which had left the
criterion codes out of three figures. With the axes filling the canvas and
the canvas saved whole, the detector now reports no collisions.

**Two covers were drawn for this title.** The front plate is a field of
fine parallel rails with one closed rectangle among them. The back plate
is a short upright hairline beside a row of twelve small points. The back
plate was drawn three times: the first version stood too high and too far
left and ran across the imprint, the second ran off the foot of the page,
and the third was composed as a short horizontal group in the bottom sixth.
The record is in research/cover_draw.json.

**The book builds.** 321 numbered pages, 323 with the covers, a body of
87,793 words. The verification gate passes eleven checks of eleven after
two corrections. The first was a stray bracket in the fifth of the six
entries of the reading guide, which cost the build a paragraph and
produced the only LaTeX error in the book. The second was in the
reference list, and it was a finding about the sources rather than about
the manuscript.

**The indexing service has mangled the characters of Born's title.** The
record for 10.1007/BF01397477 carries "Zur Quantenmechanik der
Stoßvorgänge" where the sharp s and the umlaut belong, and the
same damage in the name of the journal. The verifier had recorded it
faithfully, because the verifier's job is to record what the record
says, and the fragment check passed because the damage falls after the
fragment. The book would have printed three replacement characters.

The publisher's own page carries the right characters, and it is the
primary record: its citation metadata gives the article title, the
journal title, the volume, the issue and the page range. The verifier
now notices a mangled title and takes the record from the publisher,
keeping the index's copy beside it, so the ledger holds both and the
reference is written from the publisher. The reference list now reads
"Zur Quantenmechanik der Stoßvorgänge. Zeitschrift für Physik,
1926."

**The Union's law needed a manual confirmation, and now has one.** EUR-Lex
answers an automated request with a 202 challenge and an empty body, and
the checker cannot read the instrument there. The official text was
fetched instead from the Publications Office's Cellar resource, both the
original of 2024 and the consolidated text of 27 July 2026, and both are
held; the fetcher re-ran on this day and holds eighteen documents with
none failed. The verifier records that as a manual confirmation with the
evidence of how it was confirmed, in the same form as the two other
hosts that refuse automated access.

---

## 15 December 2026

**The book was read by somebody who does not read preprints, and it was
found to be a pile of references.** The complaint was that it looks like
mumbo jumbo, that the citations are to arxiv articles nobody will ever
open, and that the book has lost its north. Two decisions were taken
about it and are written down in research/CLARITY_BRIEF.md.

**A listing stands at every gate.** Seventeen listings now appear in the
text: the function that decides each of the five criteria, the five
generators of the redundancy group, the enumeration of the group, the
training function, the choice of features to examine, the protocol and
the deployment configuration, the deployed configuration, the whole
audit path, the closed deployment, the three regimes, and the way an
object is pinned. The listings are not typed into the manuscript. They
are generated from code/audit_lab.py by build/listings.py and written in
by build/insert_listings.py, and the gate checks that every one of them
is an ordered run of lines of the implementation, so a listing cannot
drift away from the code it claims to be. The gate counts prose only: a
listing is not running text and does not lengthen a chapter.

**Every part opens with a plain account of what it is for.** Seven
orientations of 170 to 220 words, held in source/orientations/ and set
on the part page under the rule, so that a reader who opens the book at
a part knows where they are before the first chapter begins.

**Every paper the book cites is explained in plain words at its first
use.** Nineteen notes, one for each of the nineteen preprints, each in
a box headed In plain terms, each saying what the paper did and what
the book takes from it. Four citations were added where a paper is the
provenance for a claim the book already makes, so that the bibliography
carries nothing that the text does not use.

**The claims were taken back from the citations.** The rule of the
revision is that the claim is stated in the book's own words first and
the citation is attached afterwards as the record of where the
observation was reported. Every quotation and every number was kept.

**Two defects in the gate were found while the revision was being
checked, and one of them mattered.** The quotation check had never
fired: its closing token was a grave accent followed by two apostrophes,
and the manuscript closes a quotation with two apostrophes. The check
now runs, and it verifies all 109 quotations against the held
documents, and it passes. The forbidden-phrase list was short by three
phrases the house style forbids; it is now complete. The gate gained
three more checks: for damaged LaTeX, for a note at the first use of
every paper, and for the listings and the orientations. It can also be
run on a subset of the chapters, which is how the six writers of the
revision worked without colliding.

**Three defects in the manuscript were found and fixed.** A corrupted
cross-reference in chapter 43, which would have printed as Part~ef
{ch:26}, was in the committed book and had never been caught. A merged
paragraph at the end of a listing in chapter 22 broke the environment.
Three quotations in chapter 30 carried a period inside the closing
quotes, which made them not verbatim. And the limits section of
chapter 21 said four limits and gave five.

---

## Still open

The book builds and it is verified, and it is not published. The DOI
written into the book, 10.5281/zenodo.25080741, is reserved and does not
resolve; publishing it is the owner's action, because only the account that
holds the reservation can activate it. The deposit metadata is drafted and
waiting in the repository.

The access-arrangement literature is still not verified: confidential
computing, attestation and the model-extraction risk. Part V was written
from the ledger and from the code, and it says so rather than citing
identifiers that have not been checked. The same is true of the conformity
assessment article number, of ISO/IEC 42001:2023, of the general-purpose
AI Code of Practice, and of the primary statement of contextuality. Those
remain open items, and they remain open because an identifier that has not
been verified may not be printed.

**The book was rebuilt and verified.** 349 pages including the two cover
leaves, 347 numbered. The PDF gate passes eleven checks of eleven: no LaTeX
error, no undefined reference, no overfull box above 25 points, no missing
character, no warning, every font embedded, no blank page, and the outline
matching the contents. Two independent builds are byte-identical, at
sha256 4fd7914d8fe581e0d9cc2c5902c8b9b3b6dffc87dcd35edd3f82fe9469d07bda.
The manuscript gate passes on 44 chapters and 84,665 words of running text,
a mean of 1,924 a chapter.
