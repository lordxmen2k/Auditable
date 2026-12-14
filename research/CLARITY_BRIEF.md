# The clarity revision - the brief

The complaint this revision answers: the book reads as a pile of references
to preprints that no reader will open, and it has lost its north. The two
decisions taken about it are recorded here, and this file is the brief the
revision is written against.

1. **A listing at every gate.** Each criterion chapter shows the function
   that decides it, Part IV shows the audit path end to end, and the
   closed regime shows the endpoint. The listings are generated from the
   reference implementation and the gate checks that every one of them is
   an ordered run of lines of that implementation. No writer may edit a
   listing or its caption.

2. **A preprint is provenance, not authority.** Every citation is kept.
   What changes is the load: the claim is stated in the book's own terms
   first, and the citation becomes the record of where the observation
   was reported. A reader who never opens any of the papers must be able
   to follow the argument and check it against the reference
   implementation.

---

## What a writer does to a chapter

### A. The plain-language note, at the first use of each paper

The first time a preprint is cited in the book, a note says in plain words
what the paper did and what the book takes from it. The note is a
`seamnote` environment, titled "In plain terms", and it goes immediately
after the sentence that first cites the paper. It is forty to sixty words.

The note is not a summary of an abstract and it is not an advertisement for
the paper. It says what was done, in language that does not require the
reader to know the paper's field, and then it says what the book uses the
result for. It must not repeat a quotation the chapter already gives, and
it must not claim anything the chapter does not claim.

Only the papers named in a writer's instructions get a note. A paper
cited again later does not get a second one.

### B. The claim, in the book's own terms

Where a citation is carrying the argument, the argument is taken back. The
sentence that makes the load-bearing claim states the claim in the book's
vocabulary, without the paper in it; the citation then attaches to the
claim as the record of where the observation was reported.

The pattern to break, and its replacement:

- a sentence that says a treatment or a paper or a programme *states the
  principle*, and then quotes it, and leaves the reader to conclude that
  the principle holds because the paper holds it;

- becomes a sentence that states the principle in the book's own words,
  with the reading that follows from it, and then the citation attached
  to that sentence as one published formulation of it.

The test of the change: take the citation away. If the chapter's claim
survives, the change has been made correctly. If the chapter collapses,
the citation is still doing the work, and the claim has to be written out
before the citation is attached to it.

Restating a claim is not the same as adding a claim. The direction of
every argument, every number and every quotation stays as it is.

---

## The rules that do not bend

- The house style is `research/HOUSE_STYLE.md` and the chapter brief is
  `research/WRITING_BRIEF.md`. Read both before writing.
- No identifier that is not in `research/IDENTIFIERS.md`. No quotation
  that is not verbatim from `research/sources/`. The gate checks both.
- No forbidden phrase: *obviously*, *clearly*, *it is easy to see*, *of
  course*, *simply*, *just note that*.
- No sentence that begins with a rhetorical question the chapter does not
  answer.
- The claim of the book is about auditability. Never that a released model
  is safe, never that a hosted model is dangerous.
- Every analogy must generate a claim that could be false.
- Do not touch the code listings, their captions, the part orientations,
  the file names, the labels, or the closing takeaways or myths.
- Every chapter must end between 1,700 and 2,100 words as the gate counts
  them. Where the additions push a chapter over, cut redundancy rather
  than evidence: a repeated restatement of a point already made, a
  sentence that repeats the one before it, a list item that says what its
  neighbour says.

## Checking the work

    python3 build/check_manuscript.py --chapters=1,2,3

checks only the chapters named. Several writers are working at the same
time, so a failure in a chapter that is not yours belongs to somebody
else and is to be left alone.

## A worked example

The chapter on frame-independence opens the section that gives the physics
its claim. Before the revision the sentence was:

    The structure of this test is the structure of a gauge theory, and the
    treatment of attention as a lattice gauge theory states the principle in
    its own terms: the quotation, with the citation. A gauge freedom is a way
    of describing the same thing twice; the physical quantities are the ones
    that do not change between the two descriptions. In that work the
    invariants are the closed loops, and everything that shares no cycle is
    redundancy.

After the revision it is:

    The structure of this test is the structure of a gauge theory. A gauge
    freedom is a way of describing the same thing twice, and the quantities
    that do not change between the two descriptions are the ones that carry
    the physics. The principle this chapter needs is that a redundancy in a
    description is not a property of the thing described: a system whose
    answer changes when the same question is written down is answering
    partly about the writing. One published treatment of attention as a
    lattice gauge theory puts the principle in its own terms: the
    quotation, with the citation. In that work the invariants are the closed
    loops, and everything that shares no cycle is redundancy.

The quotation and the citation are both still there, and the number of
words has gone up by about thirty. What has changed is that the principle
is now stated before the citation, in the book's own words, and the paper
is offered as one published formulation of it rather than as the reason it
holds. A reader who has never opened the paper can now follow the chapter,
and can check the claim against the reference implementation.

Note what did not change: the quotation is still quoted, the citation is
still there, and the sentence after it still says what the work calls its
invariants. The revision moves the load; it does not remove the source.
