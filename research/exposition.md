# The exposition — Auditable

The argument of the book in prose, so that the chapters have something to
be written against. Where the ledger records evidence, this file records
the reasoning that connects it.

---

## 1. The question

Two axes are available for writing a rule about a machine-learning model.
One is the distribution form: released weights, or a hosted service. The
other is the verifiability: whether anybody outside the provider can check
the claims that are made about it.

Almost all of the existing law and standards choose the first axis, and
they choose it in one direction: released models carry duties that hosted
models do not. The Union's general-purpose obligations are excepted for
models "released under a free and open-source licence", and the exception
is voided only by the classification of the model as carrying systemic
risk (E12). The logic inside the classification is about capability. The
logic of the exception is about distribution. Those are different questions,
and the law answers the second one with a rule shaped by the first.

The book takes the other axis and asks what follows if the rule is written
against verifiability instead.

## 2. What the answer is

If the rule is written against verifiability, then the same criteria apply
to a released model and a hosted one, and the difference between them is
the cost of the audit rather than its content. That is a much better place
to put the law, because it is the only axis on which a provider can
improve its position by doing something real: by making its claims
checkable. A provider cannot become safer by opening its weights, and it
cannot become safer by claiming to be open. It can become auditable.

## 3. Where the criteria come from

The criteria are not invented. They are derived from the structure of
measurement, which quantum mechanics states more precisely than any other
field has managed to state anything about inference.

An experiment in quantum mechanics has three parts: a preparation, a
measurement, and a probability relating them. Take away the measurement
arrangement and the probability loses its meaning; take away the
preparation and the state is not a state. Two consequences follow, and they
are the first two criteria.

**A number without its arrangement is not a fact.** Born's 1926 paper is
where the probability interpretation enters the theory, and the point the
book needs is not the interpretation but its strictness: the number is a
statement about a preparation and a measurement, and it means nothing
outside them. A model's reported accuracy is a statement about a
checkpoint, a harness, a decoding setting, a scaffold and a population. If
the number travels without those, it travels as a promise (E1).

**The arrangement is part of the object.** There is no property of a
system that holds independently of how it is measured — the contextuality
of quantum mechanics says so, and the Union's own documentation duties
say so in the administrative register: the model is known through its
training, its testing and the results of its evaluation (E2). So the
audited object is a configuration, and the test is a hash.

Then two more, from two other places.

**Gauge freedom is a redundancy in the description.** A gauge theory is a
theory in which some of the freedom in the description is redundant, and
in which the physical quantities are invariant under that redundancy. The
same structure appears in the treatment of attention as a lattice gauge
theory, where the gauge-invariant quantities are the closed loops and the
relations that share no cycle cannot interact (E3). The engineering
translation is old and well-tested: metamorphic testing checks relations
among inputs and outputs rather than the correctness of each output. A
model's inputs have redundancies too — the tokeniser, the ordering of
independent items, the naming of variables, the formatting, the
paraphrase — and a model whose output depends on those is a model whose
output is partly a fact about the description.

**Superposition in a network is overcomplete coding, and interference is
where the fragility lives.** When a network packs many concepts into one
direction, the geometry of that packing is what a perturbation attacks, and
the toy-model analysis connects the phase change in the packing to the
geometry of polytopes and to adversarial examples (E4). The geometry is
computable from the weights, which means the fragility is auditable before
anybody attacks anything.

And the fifth comes from the one thing measurement does that nothing else
does: it leaves a record. Every measurement is irreversible and every
measurement is recorded, and a system that is audited has to be able to say
what it did, in order, and to replay it.

## 4. The third status

The gate reports PASS, FAIL, or UNVERIFIABLE. The third is the one that
carries the argument, and it is the one that the existing language of
audit does not have.

A closed provider can be tested behaviourally: an auditor may send it
anything at all and compare the answers, and the comparison is meaningful
because the redundancies in the description are the auditor's to choose.
That is criterion C1, and it passes in the closed regime.

The same auditor cannot obtain the configuration, cannot obtain the
protocol, cannot examine the representation, and cannot check the
provider's account of its own traffic. Those four criteria are not failed;
they are UNVERIFIABLE. The difference is the whole argument, because the
existing law treats a provider's self-description as evidence and this
book does not.

## 5. The negative result

The chapter that matters most practically is the one about what does not
work.

The obvious remedy for a model that is not blind to the description of its
input is to augment the training set over the group of redundancies. The
reference implementation does exactly this, and the gate still fails. The
reason is that the offending feature was predictive as well as
gauge-variant: it carried real signal about the label, and a real signal
cannot be averaged away by seeing the feature vary. Augmentation shrinks
the weight on a feature only when the feature is noise.

The remedy has to be at the level of the extractor, not the training loop:
remove the formatting-sensitive feature, and canonicalise the
meaning-preserving synonyms so that the vocabulary has one entry for the
thing rather than two words for it. The gate then passes with a drift of
exactly zero.

This is a general lesson and the book states it as one: when a model's
behaviour depends on a nuisance feature, the nuisance feature is usually
doing useful work, and the only honest fix is to take it out and lose what
it was carrying.

## 6. The access regime

Part V is where the book stops being a specification and becomes a
recommendation, and it is the part with the least settled literature, which
is why its open items are the largest.

The question is not "must the weights be published". It is who may reach
what, under what arrangement, at whose cost, and with what protection for
the thing being audited. The arrangements exist: verifiable evaluations by
zero-knowledge proof, enclave-based auditing, escrow, accredited third
parties operating inside a provider's perimeter. The countervailing risk
is equally real, and the honest accounting has to include it: an auditor
with access is an extraction risk, and the protections against that are
part of the cost of the audit.

The field scan of the audit ecosystem found that the question of who
audits the auditors is unresolved (E11). The book takes that as the reason
the access regime is the substance of any duty of auditability, and not
an annex to it.

## 7. The rules

A duty of auditability has to answer five questions: what must be
checkable; who checks it; what they are given; what it costs; and what
happens when it fails. A duty that answers only the first is a
recommendation. A duty that answers the first and the third and not the
second has produced the situation the field scan found.

The good news, which the book puts early because it is what makes the
recommendation adoptable, is that the law has already gone most of the way.
The Union already requires the documentation, the evaluation results and a
publicly available training-content summary, of every provider of a
general-purpose model. The standards already require measurement. What is
missing is not the idea of a protocol; it is the discipline of attaching a
reproduction to it, and the access regime that would let somebody else
check.

## 8. The discipline

Part VII is the book auditing itself.

Every analogy in the preceding parts must generate a claim that could be
false, and the book says which ones do. Gauge-group enumeration generates
one: a model that is blind to its own gauge group exists, and the audit
can find out which models are not. Interference geometry generates one:
there are directions in the representation space along which the output
flips, and the audit can compute them before anyone tries. The Born rule
generates one: a number without a protocol cannot be reproduced, and the
audit can refuse to accept it.

The quantum vocabulary does not generate one, and the book says so. The
reduction of quantum-flavoured supervised models to kernel methods is the
standing precedent (E7): when the structure is not there, the vocabulary
is a way of sounding certain. That is the reason the book is titled the way
it is. The physics supplies criteria; it does not supply the model.

## 9. The position

The rules that govern machine-learning models should be written against
verifiability, not against distribution form. The criteria are the same
for a released model and a hosted one: blind to the redundancies in the
description of its input, deployed in the configuration that was audited,
reported with the protocol that produced the number, examined in the
geometry in which its features interfere, and accompanied by a record of
what it did.

What the distribution form changes is the cost of the audit, and the law
should say who pays it and how. A released model can be audited by
anybody who downloads it, at the cost of one download. A hosted model can
be audited by an accredited auditor under an arrangement that protects both
sides, at a cost that has to be named and paid for. Both are auditable.
Neither is auditable for free.

And the claim that a model is safe is worth exactly as much as the
arrangement under which somebody else could have refused it. That is the
whole of the standard this book defends, and it is a standard that can be
checked.
