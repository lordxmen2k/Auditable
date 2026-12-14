# The source ledger — Auditable

This file is the only source of truth for the book. Every claim the
manuscript makes traces to a row here, and every row here traces to a
held document and a verified identifier.

Two rules govern it.

**Nothing is printed in the book until it resolves.** The identifiers were
checked mechanically by research/verify_identifiers.py, which resolves each
one against its primary record and confirms that the record carries the
title the author means. The evidence is in research/sources/identifiers.json;
the list that the manuscript gate enforces is in research/IDENTIFIERS.md,
generated from that evidence by research/write_identifiers.py.

**Nothing is quoted that is not held.** The documents quoted in the
manuscript are held in research/sources/ and were fetched by
research/fetch_sources.py. The gate checks every quotation in the
manuscript against these files, so a quotation that is not held fails the
build.

---

## E1. A safety claim is a statement about a distribution, and a distribution means nothing without the arrangement that produced it

**Evidence.** Born's 1926 paper gives the probability interpretation
(10.1007/BF01397477). On the machine-learning side, the calibration
literature shows that a model's confidence is a property of a scaling
choice (arXiv:1706.04599); the model-card and datasheet literature makes
the same point about evaluation practice (10.1145/3287560.3287596,
10.1145/3458723); the reproducibility programme documents how far the
field's published numbers drift when the arrangement is not fixed
(arXiv:2003.12206).

**Consequence.** The audited object is a tuple — weights, harness, decoding
parameters, scaffold, and population — and not a checkpoint. A safety
number that does not carry that tuple is not a fact about a model; it is a
fact about a lab. This is the whole of criterion C3.

## E2. The measurement arrangement is part of the object, not a detail about it

**Evidence.** The AI Act's own general-purpose obligations are addressed to
the provider and describe the model through its documentation and
evaluation: "draw up and keep up-to-date the technical documentation of the
model, including its training and testing process and the results of its
evaluation" (Regulation (EU) 2024/1689, Article 53(1)(a), held at
research/sources/ai_act_articles.txt). The Act also requires the training
summary to be drawn up and published: "draw up and make publicly available
a sufficiently detailed summary about the content used for training of the
general-purpose AI model, according to a template provided by the AI Office"
(Article 53(1)(d)).

**Consequence.** A deployment is a configuration, and the configuration has
to be hashed and compared with what was audited. A provider that asserts
its own configuration has not been audited, it has been described. This is
criterion C2, and the distinction between PASS and UNVERIFIABLE is the
whole content of it.

## E3. Gauge freedom is a redundancy in the description, and observables are invariant under it

**Evidence.** The lattice-gauge treatment of attention states the principle
in its own terms: if each entity's coordinate frame may be rotated
independently, then in the pure-gauge sector relations that share no cycle
cannot interact at all, and only the gauge-invariant quantities — the loops
— carry interaction (arXiv:2610.37656). In software testing the same
discipline has a name and a literature: metamorphic testing tests relations
among inputs and outputs rather than the correctness of each output
(10.1109/TSE.2018.2876433; the NIST publication at
tsapps.nist.gov/publication/get_pdf.cfm?pub_id=920197).

**Consequence.** The redundancies in the description of an input can be
enumerated, and the model must be blind to them. The test is behavioural,
so it can be run against a closed endpoint by anybody who can send it a
request. This is criterion C1, and it is the one criterion that the closed
regime can satisfy.

## E4. Superposition in a neural network is overcomplete coding, and the geometry is where fragility lives

**Evidence.** The toy-model analysis of polysemanticity shows where
interference comes from: "We demonstrate the existence of a phase change, a
surprising connection to the geometry of uniform polytopes, and evidence of
a link to adversarial examples" (arXiv:2209.10652). A later paper states
the thesis in its title — adversarial examples are superposition
(arXiv:2508.17456). The empirical counterpart: "We demonstrate that
adversarial examples can be directly attributed to the presence of
non-robust features: features derived from patterns in the data
distribution that are highly predictive, yet brittle and incomprehensible to
humans" (arXiv:1905.02175).

**Consequence.** The representation's geometry is an audit target that no
benchmark touches, and the audit can compute it from the weights: the
interference between features that ought to be distinct, the distance from
the decision boundary, and the smallest edit that flips a prediction. This
is criterion C4.

## E5. The deep limit of the transformer is a flow, and it is dissipative rather than unitary

**Evidence.** The mean-field theory of transformers takes the number of
layers to infinity and obtains a continuous formulation: "It further
considers an infinite number of layers leading to a time-continuous
formulation" (arXiv:2608.25055). What evolves is a distribution and not a
vector: "a token distribution $\mu_t\in\mathcal P(\mathbb R^d)$, which
evolves through network depth $t\in[0,T]$ according to a McKean--Vlasov
transport equation, and the attention-parameter distribution $\rho_s\in
\mathcal P(\Theta)$, that evolves through training time $s\ge0$ according to
a Wasserstein gradient flow of the empirical risk" (arXiv:2608.25055).

**Consequence.** The depth dynamics is a semigroup, not a unitary
evolution, which places it nearer a heat equation than a wave function.
This matters for the discipline of the analogies: the techniques that
depend on genuine unitarity have no purchase here.

## E6. The quantum framing that fits is Euclidean, and its object is the correlator

**Evidence.** Attention heads can be used to construct Euclidean scalar
field theories: "We propose a neural-network construction of Euclidean
scalar quantum field theories from transformer attention heads, defining
$n$-point correlators by averaging over random network parameters in the
NN-QFT framework" (arXiv:2602.10209). The statistics are not trivial:
shared random softmax weights "induce non-Gaussian field statistics that
persist in the infinite-width limit $d_k\to\infty$" (arXiv:2602.10209).

**Consequence.** Two things follow. First, the meaningful object is a
correlator — an observable — rather than a state; which is to say that the
auditable thing about a model is its behaviour under a stated arrangement,
not its internals. Second, the theory is defined by an ensemble of
parameters rather than by one network, which is the same move the
access regime makes.

## E7. The quantum vocabulary can be decorative, and the precedent is documented

**Evidence.** The reduction of quantum-flavoured supervised models to
kernel methods is the standing counter-example: such models "are
repeatedly noted" to be mathematically much closer to kernel methods,
analysing data in high-dimensional Hilbert spaces accessible only through
inner products revealed by measurements (arXiv:2101.11020).

**Consequence.** The discipline the book adopts: an analogy earns its place
only if it generates a claim that could be false and that the evidence
could refuse. "AI is quantum" is not load-bearing. Gauge-group
enumeration and interference geometry are.

## E8. Decoding randomness is sampling noise, and the distribution is worth keeping

**Evidence.** The pathology of greedy and beam decoding, and the fix that
samples from the truncated distribution, are documented at arXiv:1904.09751.
Keeping the distribution improves answers: self-consistency "significantly
improves the reasoning accuracy of large language models" by sampling a
diverse set of outputs and returning the most consistent answer
(arXiv:2203.11171). The decision-theoretic version is minimum Bayes risk
decoding (arXiv:2111.09388), and the sharpest version keeps the
alternatives alive deliberately (arXiv:2210.15097).

**Consequence.** The randomness in a served model is a design choice, not
an irreducible contingency, and an audit that samples once audits less
than an audit that samples the distribution. This bears directly on the
confidence a provider publishes, which is the quantity every safety
threshold is applied to.

## E9. Verification can be made cryptographic, and it has been

**Evidence.** Verifiable evaluations of machine-learning models using
zkSNARKs are a worked construction, not a proposal (arXiv:2402.02675).
And the verification itself can be attacked and tested: adversarial probes
for privacy-preserving LLM verification are the subject of arXiv:2608.27954.

**Consequence.** "Transparency" is not a fog. There is a technical
literature on the arrangements that make a claim checkable without
disclosing the thing being checked, and a verifier is itself a system
that has to be probed.

## E10. The law already asks for the protocol, in the model's own terms

**Evidence.** The Union's general-purpose obligations require technical
documentation including training, testing and evaluation results
(Article 53(1)(a), held); a publicly available training-content summary
(Article 53(1)(d), held); and cooperation with the authorities (Article
53(3), held). Outside the Union, the risk-management framework of the
National Institute of Standards and Technology is built on measurement and
documentation (10.6028/NIST.AI.100-1), and its companion on adversarial
machine learning treats the attack surface of a model as a matter of
engineering (10.6028/NIST.AI.100-2e2023). The OECD principles are the
intergovernmental statement of the same requirements (oecd.org AI
principles, adopted 2019 and updated 2024).

**Consequence.** The five criteria are a sharpening of duties that already
exist, not an invention. That is what makes them adoptable: the book does
not ask a legislature to start from nothing.

## E11. The audit ecosystem has a known gap, and the gap is at the access

**Evidence.** The field scan of the audit ecosystem is explicit that the
question of who audits the auditors is unresolved, and it is the subject of
a conference paper with that title (10.1145/3531146.3533213). The
accountability literature had already made the related point that closing
the accountability gap requires more than auditing (10.1145/3351095.3372873).

**Consequence.** A duty of auditability that does not say who may audit,
under what arrangement, at whose cost, and with what protection for the
thing audited is not a duty. The access regime is the substance, and it
is where the book spends Part V.

## E12. The law's own classification turns on capability, not on openness

**Evidence.** A general-purpose model is classified as carrying systemic
risk when it has "high impact capabilities evaluated on the basis of
appropriate technical tools and methodologies, including indicators and
benchmarks" (Article 51(1)(a), held). There is no openness test in that
classification. The exception in Article 53(2) is a different thing: it
removes the documentation duties for models "released under a free and
open-source licence that allows for the access, usage, modification, and
distribution of the model", and it is voided by the classification, not by
the openness. The text: "This exception shall not apply to general-purpose
AI models with systemic risks" (Article 53(2), held).

**Consequence.** The book's question is not a challenge to the law's
logic; it is a question the law's own logic opens. If openness is not a
risk signal, then the difference the exception makes is a difference in
who can check.

---

## Open items — to verify before the manuscript uses them

| item | why it matters | status |
|---|---|---|
| GPAI Code of Practice, final version, official identifier | the transparency chapter is the closest existing statement of a documentation duty; the identifier has not been pinned | open |
| "Analogy and Parity", Ruth Chang, Ethics 109 (1999) | the best short statement that an analogy can bear a conclusion without an identity; the article identifier is not yet confirmed | open |
| Hesse, Models and Analogies in Science (1966) | the classical account of the positive and negative analogy | open |
| Kochen–Specker contextuality, primary statement | E2 rests on the contextuality argument; the reference must be a primary text | open |
| Von Neumann, Mathematische Grundlagen der Quantenmechanik (1932) | the measurement chain and the density matrix | open |
| Access-arrangement literature: confidential computing, attestation services, model-extraction risk | Part V cannot be written from first principles; it needs the extraction and TEEs literature | open |
| ISO/IEC 42001:2023 | the management-system standard; the identifier must be confirmed against ISO's own catalogue | open |
| The AI Act's conformity-assessment articles (9 to 17) as held | the excerpt file holds Articles 9, 11, 12, 14, 17, 43, 51 and 53; the conformity-assessment article number is to be confirmed | open |
| NIST AI RMF 1.0, the measurement and documentation functions | quoted only after the text is held | open |

## E13. The architecture being audited, and the shape of what a model stores

**Evidence.** The attention architecture the book audits is the one
introduced in arXiv:1706.03762. The studies of what a trained model
stores are in the same line: in experiments with grammars whose rules
nest, the hidden states of a trained model captured the levels of the
hierarchy and the attention patterns passed information the way a
parsing procedure does (arXiv:2305.13673); a model retrieved a stored
fact on demand but could not classify or compare stored attributes
unless it was trained and queried with a written-out chain of
reasoning, and an inverse search succeeded at a rate of virtually zero
percent (arXiv:2309.14402); and the capacity of the store is
measured at two bits of knowledge per parameter (arXiv:2404.05405).
None of the three is quoted in the book, because no full text of them
is held: they are cited for the claims they make, and the identifiers
were checked against their records.

**Consequence.** The object an audit holds is a structured store with a
measured capacity rather than a set of parameters, and the behaviour of
a model under a stated arrangement is a function of that store. This
is why the correlator, and not the checkpoint, is the object of an
audit of an ensemble, and why the ensemble is not a metaphor: the
parameters of a trained model are already a distribution over
structures.

---

## The rules that follow from the findings

1. The claim of the book is about auditability, never about the safety of
   open-weight models and never about the danger of closed-weight models.
2. Every analogy in the book must generate a claim that could be false.
   The gate on that is the list in Part VII: load-bearing or decorative.
3. Every quotation is verbatim from a held document.
4. Every identifier is on the verified list, and the list is generated from
   the check rather than kept by hand.
5. The book does not claim that auditing makes a model safe. It claims that
   a claim which cannot be checked is not a safety claim, and it says what
   checking costs.
6. The code in this repository is the proof of the specification, and it is
   written to the same standard: every gate has a test that shows it
   catches the defect it exists for.
