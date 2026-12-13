# House style — Auditable

The prose rules of this house. They are not decoration: the manuscript gate
enforces the mechanical half of them, and the reader is owed the other
half.

## The voice

Plain declaratives. The book explains, it does not sell. No sentence
begins with a rhetorical question that the chapter does not answer. No
adverb does work that a number could do.

Forbidden, because they assert a conclusion the reader has not earned:
*obviously*, *clearly*, *it is easy to see*, *of course*, *simply*, *just
note that*. The gate fails the build if any of them appears.

Adjectives are earned by the evidence. If a thing is "dramatic" because it
is surprising, the surprise does the work and the adjective is cut.

## The argument

Every chapter makes one claim and supports it. A chapter that cannot state
its claim in a sentence has not found its argument yet, and no amount of
prose will fix it.

Evidence before conclusion. The order in a chapter is: the phenomenon, the
evidence, the derivation, the limit of the claim. Never the conclusion
first and the support afterwards.

Counter-evidence is not a caveat to be appended; it is part of the
chapter. The negative results in this book — that augmentation does not
repair a gauge-variant predictive feature, that a closed model can be
behaviourally tested but not otherwise audited — are load-bearing, and
they are stated where they belong rather than in a defensive paragraph.

Limits are stated in the same voice as the claims. "This does not show
that the model is safe" is not a disclaimer bolted on; it is part of what
the chapter found.

## The scope of the claim

The book's claim is about auditability. It is never that open-weight models
are safe, and never that closed-weight models are dangerous. Where the
text discusses either, it discusses what can be checked about them.

Every analogy must generate a claim that could be false. If a physics
analogy cannot be turned into a statement about the world that the
evidence could refuse, it does not go in the book, however elegant it is.
Part VII is the audit of this rule applied to the book's own analogies, and
the rule is applied to the rule.

## Quotation

Quotations are verbatim from a held document in research/sources/. The
gate checks every quoted string against the held files and fails the build
if it cannot find it. Quotations are short, they carry their attribution
in the sentence, and they are never used as a substitute for the argument
that follows.

Never quote a source the book has not read. Where a source is cited for a
claim it makes rather than for a sentence it contains, cite the source and
paraphrase it.

## Identifiers

An identifier appears in the manuscript only if it is on the verified list
in research/IDENTIFIERS.md, which is generated from the evidence of the
check. No identifier is written from memory. If an identifier is needed
that is not on the list, the fix is to verify it and regenerate the list,
not to type it in.

Identifiers are given in their ordinary scholarly form: arXiv:2209.10652,
10.1145/3287560.3287596, Regulation (EU) 2024/1689, Article 53(1)(a).

## Mathematics

Mathematics is in math mode, always. Symbols are introduced before they
are used, defined once and used consistently, and a displayed equation is
given a sentence of interpretation that would be false if the equation were
removed.

The mathematics in this book is small on purpose: a metric, a probability,
an index, a distance. It is there to make a claim checkable, not to
decorate one.

## Figures

Every figure is computed from something in the repository, and the code
that computes it is in the repository. A figure that could have been drawn
by hand is a figure that should have been drawn by hand, and one that
cannot be should not be in the book.

Figures are numbered by chapter. Captions describe the figure that is
printed, not the figure that was planned.

## What is not in the book

No production notes. No build pipeline. No tool names, no file names, no
repository layout. The reader is given the argument and the mathematics,
and the code is given separately in the repository that accompanies the
book.

No thanks to reviewers or institutions. The acknowledgments are brief and
are about people, not about process.

No reference to the other books in the series. Each book stands alone: it
states its own case from its own evidence, and a reader who has read none
of the others loses nothing.
