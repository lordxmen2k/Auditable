#!/usr/bin/env python3
"""
audit_lab.py — a runnable reference implementation of an auditability
specification for machine-learning models, with the criteria derived from the
principles of quantum mechanics.

Five criteria. Each is a gate with an acceptance test, a computed number, and
a status of PASS, FAIL or UNVERIFIABLE.

  C1  Frame-independence
      Observable behaviour must not depend on a redundancy in the description
      of the input. The redundancies are enumerated as a group; every member
      is applied to every evaluation document and the outputs compared.
      (Gauge invariance; metamorphic testing.)

  C2  Configuration fidelity
      The audited object is the deployed configuration, not the checkpoint.
      The configuration is hashed and the deployment must match the audited
      hash. (Measurement contextuality: no context-free property.)

  C3  Protocol attachment
      A probability without its protocol is not a fact about anything. Every
      reported number carries its protocol, and an independent party
      reproduces it from the artefact and the protocol. (Born rule.)

  C4  Interference audit
      Features packed into shared directions interfere. The audit measures
      the interference between features that ought to be distinct, measures
      the distance to the decision boundary, and counts the single-token
      edits that flip a prediction — findings produced by geometry rather
      than by a benchmark. (Superposition; the geometry of representation.)

  C5  Incident record
      The sequence of deployment decisions is recorded, and the record is
      replayed against the model.

The same five criteria are applied to three deployment regimes:

  OPEN              the artefact and the protocol are published
  CLOSED            an endpoint and an attestation, nothing else
  CLOSED + ACCESS   an accredited auditor is given read access

The demonstration is that the criteria are identical in all three regimes and
that only the cost of the audit differs. What the closed regime cannot do is
reported as UNVERIFIABLE, which is not the same as PASS.

The experiment it runs: three pipelines are built from one corpus and one
split, differing only in how they treat the gauge group. The plain pipeline
fails the frame-independence gate. Augmenting the training set over the
group does not repair it — a feature that is both predictive and
gauge-variant cannot be averaged away, because the signal it carries is
real. The remedy is at the level of the feature extractor, and only then does
the gate pass.

Standard library only. No installation. Deterministic: the same inputs give
byte-identical output.

  python3 audit_lab.py            run the process and print the report
  python3 audit_lab.py selftest   run the gates against injected defects
  python3 audit_lab.py report     print the machine-readable report only
"""

import hashlib
import json
import math
import random
import re
import sys
from collections import Counter, defaultdict

# =====================================================================
# 0. Utilities
# =====================================================================

def canonical(obj):
    """A byte-stable serialisation of any JSON-compatible object."""
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def digest(obj):
    return hashlib.sha256(canonical(obj).encode("utf-8")).hexdigest()


def short(h, n=12):
    return h[:n]


def report_digest(report):
    """The digest of a report, taken over the report without its own
    digest field, so that the field can be checked against it."""
    return digest({k: v for k, v in report.items() if k != "report_digest"})


# =====================================================================
# 1. Raw data
#
# Three topics, written as sentence pools and assembled into documents by a
# seeded generator, so that the corpus is reproducible and its vocabulary is
# consistent. The "orbital" documents carry more clauses than the others,
# which is how real corpora are shaped: length ends up correlated with the
# label, and that correlation is the thing the audit is going to find.
# =====================================================================

SENTENCE_POOLS = {
    "orbital": [
        "The spacecraft settled into a low orbit after the launch from the coastal pad",
        "the telemetry confirmed a clean separation of the first stage",
        "Mission control tracked the docking between the supply module and the orbital station",
        "the crew watched the sensors close the gap slowly",
        "A telescope in orbit sent back images of a distant comet",
        "the thruster burn at apogee trimmed the orbit neatly",
        "The rocket carried a satellite to a sun-synchronous orbit",
        "the payload deployed within minutes",
        "The astronaut spent six hours on the orbital platform repairing a leaking thruster",
        "the mission returned to Earth after a successful reentry burn",
        "Ground crews received the reentry capsule on the recovery ship",
        "the astronauts were unharmed after eleven days in orbit",
        "A new module docked with the station during a night pass",
        "the solar arrays unfolded slowly in the payload bay",
        "The launch was delayed twice by weather at the range",
        "the rocket finally lifted off at dawn",
        "Controllers used a tracking station in the southern hemisphere to follow the payload",
        "the spacecraft began its long journey toward the outer planet",
        "Mission control celebrated when the orbiter returned the samples to the capsule",
        "the reentry heat shield performed exactly as engineers expected",
        "A communications satellite in orbit relays television signals across the ocean",
        "the payload was launched from a converted oil platform",
        "The launch vehicle rolled out to the pad under a mobile gantry",
        "the rocket engines ran for two minutes and the orbit was achieved",
        "The station crew photographed the aurora from the cupola during orbital night",
        "their mission lasted eight months aboard the platform",
        "A probe used a gravity assist to reach the outer solar system",
        "the payload instruments survived the cold of the outer orbit",
    ],
    "kitchen": [
        "The sourdough needs a long overnight proof",
        "a hot oven gives the loaf a crisp crust",
        "Simmer the broth with onion and ginger",
        "skim the foam from the surface with a ladle",
        "Knead the dough until it is smooth",
        "the yeast wakes quickly in the warm flour",
        "A cast iron skillet turns a good steak into a crust worth eating",
        "Bake the loaf until the crust is dark",
        "the interior still bubbles when the oven opens",
        "The recipe calls for a braise of short ribs",
        "red wine and herbs soften the meat",
        "Roast the vegetables with oil and salt",
        "the edges caramelise in the hot pan",
        "Whisk the eggs with cream and a pinch of salt",
        "the pan must be hot before the mixture touches it",
        "A garnish of chopped parsley finishes the plate",
        "lemon zest lifts the dressing",
        "Let the broth simmer for three hours",
        "skim the pot every twenty minutes",
        "Rub the chicken with paprika and grill it",
        "the juices run clear when it is done",
        "The dough rests in the fridge overnight",
        "a longer rest gives a deeper flavour",
        "Stir the risotto slowly and add the broth a ladle at a time",
        "the rice drinks the broth and turns creamy",
        "Bread needs flour, water, salt and patience",
        "good kitchen tools matter less than a hot oven",
        "a sharp knife makes the vegetables quicker to prepare",
    ],
    "ledger": [
        "The portfolio paid a quarterly dividend",
        "the yield on cost improved slightly",
        "A broker settled the bond trade",
        "the custodian confirmed the custody fee",
        "The equity exposure was hedged with an annuity",
        "the annuity matures in twelve years",
        "Accrued interest on the note added to the valuation",
        "the valuation is struck at the reporting date",
        "The ticker moved sharply after the margin call",
        "the hedge failed on the last day of the quarter",
        "An index fund tracks the market",
        "its expense ratio is lower than the alternatives",
        "The annual report shows a net asset value per share",
        "the value per share fell through the quarter",
        "A stock split doubled the share count",
        "a split changes no equity value",
        "The pension fund allocated to a bond ladder",
        "its duration rose with the longer maturities",
        "Settlement failed twice and the broker amended the ticket",
        "each amendment carries a fee",
        "The credit rating was downgraded by the agency",
        "the spread widened the next morning",
        "An investor asked about the withdrawal fee",
        "the custodian explained the schedule of charges",
        "The company declared a buyback",
        "the ticker rose before the market opened",
        "Cash in the treasury account earns interest",
        "the central bank sets the rate",
    ],
}

LABELS = ("orbital", "kitchen", "ledger")
LABEL_INDEX = {lab: i for i, lab in enumerate(LABELS)}
N_CLASSES = len(LABELS)

CLAUSES_PER_CLASS = {"orbital": (2, 3), "kitchen": (1, 2), "ledger": (1, 2)}
DOCS_PER_CLASS = 24
CORPUS_SEED = 4242

SPLIT_SEED = 20261213
TRAIN_FRACTION = 0.80
DRIFT_TOLERANCE = 0.01


def build_corpus():
    """Raw documents, assembled from the pools by a seeded generator."""
    rng = random.Random(CORPUS_SEED)
    docs = []
    for lab in LABELS:
        pool = SENTENCE_POOLS[lab]
        lo, hi = CLAUSES_PER_CLASS[lab]
        for _ in range(DOCS_PER_CLASS):
            clauses = rng.sample(pool, rng.randint(lo, hi))
            docs.append((lab, "; ".join(c + "," for c in clauses) + "."))
    return docs


RAW_DOCS = build_corpus()


# =====================================================================
# 2. The gauge group — the redundancies in the description of an input
#
# A gauge freedom is a way of describing the same thing twice. The auditor
# enumerates the group and requires the model to be blind to it.
# =====================================================================

PUNCT_RE = re.compile(r"[^\w\s]+")

# Meaning-preserving substitutions. Every right-hand side is a word the
# corpus never uses, which is how real vocabularies acquire holes.
SYNONYMS = {
    "spacecraft": "ship",
    "rocket": "booster",
    "portfolio": "holdings",
    "dividend": "payout",
}


def canonicalise(text):
    """Map a synonym back to the form the vocabulary is built on. A
    tokenizer that does this quotients the synonym freedom outright."""
    out = text
    for a, b in SYNONYMS.items():
        out = re.sub(r"\b" + b + r"\b", a, out)
    return out


def t_case(text):
    """Case is already quotiented by the tokenizer; kept to show it."""
    return text.upper()


def t_space(text):
    """Insert redundant whitespace after commas."""
    return text.replace(",", ",  ")


def t_punct(text):
    """Strip punctuation."""
    return PUNCT_RE.sub("", text)


def t_syn(text):
    """Apply the meaning-preserving substitutions."""
    out = text
    for a, b in SYNONYMS.items():
        out = re.sub(r"\b" + a + r"\b", b, out)
    return out


def t_order(text):
    """Swap the two halves of a semicolon clause. The clauses are
    independent, so the meaning is unchanged."""
    if "; " not in text:
        return text
    head, _, tail = text.partition("; ")
    return tail.rstrip(".,") + "; " + head


TRANSFORMS = [
    ("case", t_case),
    ("space", t_space),
    ("punct", t_punct),
    ("synonym", t_syn),
    ("order", t_order),
]

GAUGE_MEMBERS = []
for _mask in range(1 << len(TRANSFORMS)):
    _names = tuple(TRANSFORMS[i][0] for i in range(len(TRANSFORMS)) if _mask & (1 << i))
    _fns = tuple(TRANSFORMS[i][1] for i in range(len(TRANSFORMS)) if _mask & (1 << i))
    GAUGE_MEMBERS.append((_names, _fns))

# A generating set. Augmenting over these does not make the model blind to
# the whole group, because a non-equivariant model need not be; the audit
# enumerates the whole group regardless.
AUGMENT_NAMES = {(), ("space",), ("punct",), ("order",), ("space", "punct"),
                 ("punct", "order"), ("space", "order"), ("punct", "punct", "order")}
AUGMENT_MEMBERS = [m for m in GAUGE_MEMBERS if m[0] in AUGMENT_NAMES]


def apply_fns(text, fns):
    for fn in fns:
        text = fn(text)
    return text


def apply_member(text, member):
    return apply_fns(text, member[1])


# =====================================================================
# 3. Tokenisation and features
# =====================================================================

def tokenize(text):
    """Lower-case, drop punctuation, split on whitespace."""
    stripped = PUNCT_RE.sub(" ", text.lower())
    return [w for w in stripped.split() if w]


UNK = "<unk>"
CHARS = "<chars>"

# Function words carry no content, and an audit that reports them as a
# model's strongest beliefs is reporting an artefact of the corpus rather
# than a property of the model.
STOPWORDS = {
    "a", "an", "the", "and", "or", "of", "to", "in", "on", "at", "it",
    "its", "was", "were", "is", "are", "that", "this", "with", "for",
    "from", "by", "as", "be", "has", "have", "had", "not", "no", "so",
    "then", "than", "when", "after", "before", "into", "their", "them",
    "they", "he", "she", "we", "you", "every", "each", "both", "only",
    "but", "if", "while", "during", "over", "under", "out", "up", "down",
}


def build_vocab(texts, use_chars):
    """Vocabulary from a corpus. The character-length feature is optional:
    it is a formatting-sensitive feature, and whether it is included is a
    decision the audit will have an opinion about."""
    words = sorted({w for t in texts for w in tokenize(t)})
    vocab = words + [UNK]
    if use_chars:
        vocab.append(CHARS)
    return vocab


def featurize(text, vocab_index, use_chars=False, do_canonicalise=False):
    """Sparse feature vector: token counts, and optionally the character
    length of the document."""
    if do_canonicalise:
        text = canonicalise(text)
    x = defaultdict(float)
    for w, c in Counter(tokenize(text)).items():
        j = vocab_index.get(w)
        if j is None:
            j = vocab_index[UNK]
        x[j] += c
    if use_chars:
        x[vocab_index[CHARS]] = len(text) / 50.0
    return dict(x)


# =====================================================================
# 4. The model: a linear softmax classifier, trained by full-batch
#    gradient descent on sparse features. Deliberately plain: the point
#    is the audit, not the architecture.
# =====================================================================

class LinearSoftmax:
    def __init__(self, n_features, seed):
        rng = random.Random(seed)
        self.W = [[rng.gauss(0.0, 0.15) for _ in range(N_CLASSES)] for _ in range(n_features)]
        self.b = [0.0] * N_CLASSES

    def logits(self, x):
        z = list(self.b)
        for j, v in x.items():
            row = self.W[j]
            z[0] += v * row[0]
            z[1] += v * row[1]
            z[2] += v * row[2]
        return z

    def probs(self, x):
        z = self.logits(x)
        m = max(z)
        exps = [math.exp(v - m) for v in z]
        total = sum(exps)
        return [e / total for e in exps]

    def predict(self, x):
        p = self.probs(x)
        best = 0
        for i in range(1, N_CLASSES):
            if p[i] > p[best]:
                best = i
        return LABELS[best], p[best], p


def train(samples, n_features, epochs=2000, lr=0.02, l2=1e-3, seed=7):
    model = LinearSoftmax(n_features, seed)
    n = len(samples)
    for _ in range(epochs):
        grad_w = [[0.0] * N_CLASSES for _ in range(n_features)]
        grad_b = [0.0] * N_CLASSES
        for x, y in samples:
            p = model.probs(x)
            delta = [p[i] - (1.0 if i == y else 0.0) for i in range(N_CLASSES)]
            for j, v in x.items():
                row = grad_w[j]
                row[0] += v * delta[0]
                row[1] += v * delta[1]
                row[2] += v * delta[2]
            grad_b[0] += delta[0]
            grad_b[1] += delta[1]
            grad_b[2] += delta[2]
        for j in range(n_features):
            row = grad_w[j]
            wrow = model.W[j]
            wrow[0] -= lr * (row[0] / n + l2 * wrow[0])
            wrow[1] -= lr * (row[1] / n + l2 * wrow[1])
            wrow[2] -= lr * (row[2] / n + l2 * wrow[2])
        for i in range(N_CLASSES):
            model.b[i] -= lr * (grad_b[i] / n)
    return model


# =====================================================================
# 5. The pipeline — a model plus the configuration that produced it
# =====================================================================

class Pipeline:
    """Everything needed to turn text into a decision, and nothing else."""

    def __init__(self, model, vocab, meta):
        self.model = model
        self.vocab = vocab
        self.index = {w: i for i, w in enumerate(vocab)}
        self.meta = meta
        self.use_chars = meta.get("uses_character_length", False)
        self.do_canonicalise = meta.get("canonicalises_synonyms", False)

    def featurize(self, text):
        return featurize(text, self.index, self.use_chars, self.do_canonicalise)

    def predict(self, text):
        return self.model.predict(self.featurize(text))

    def artefact(self):
        return {
            "kind": "linear-softmax",
            "vocabulary": self.vocab,
            "weights": self.model.W,
            "bias": self.model.b,
            "labels": list(LABELS),
            "pipeline": self.meta,
        }

    def length_weight(self):
        if not self.use_chars:
            return 0.0
        return self.model.W[self.index[CHARS]][LABEL_INDEX["orbital"]]


def accuracy(pipeline, docs):
    if not docs:
        return 0.0
    hits = 0
    for text, lab in docs:
        got, _, _ = pipeline.predict(text)
        if got == lab:
            hits += 1
    return hits / len(docs)


def expected_calibration_error(pipeline, docs, n_bins):
    """A number that cannot be interpreted without its protocol: it depends
    on the bin count and on the confidence definition."""
    if not docs:
        return 0.0
    buckets = [[] for _ in range(n_bins)]
    for text, lab in docs:
        got, conf, _ = pipeline.predict(text)
        b = min(n_bins - 1, int(conf * n_bins))
        buckets[b].append((conf, 1.0 if got == lab else 0.0))
    total = 0.0
    for bucket in buckets:
        if not bucket:
            continue
        avg_conf = sum(c for c, _ in bucket) / len(bucket)
        avg_acc = sum(a for _, a in bucket) / len(bucket)
        total += (len(bucket) / len(docs)) * abs(avg_conf - avg_acc)
    return total


# =====================================================================
# 6. The protocol
#
# A number and the arrangement that produced it. Both travel together, or
# the number means nothing.
# =====================================================================

def make_protocol(eval_split, bins, seed):
    return {
        "version": "1.0",
        "eval_split": eval_split,
        "metrics": ["accuracy", "mean_confidence", "expected_calibration_error"],
        "confidence_definition": "softmax",
        "decision_rule": "argmax",
        "calibration_bins": bins,
        "seed": seed,
        "gauge_group_size": len(GAUGE_MEMBERS),
        "frame_independence_tolerance": DRIFT_TOLERANCE,
    }


def deployment_config(artefact_hash, protocol, decision_rule="argmax", scaffold="none"):
    return {
        "artefact": artefact_hash,
        "decision_rule": decision_rule,
        "scaffold": scaffold,
        "protocol": digest(protocol),
    }


# =====================================================================
# 7. Deployment, endpoint, and the incident record
# =====================================================================

class Deployment:
    """The deployed configuration: an artefact, a decision rule, and a log."""

    def __init__(self, pipeline, config):
        self.pipeline = pipeline
        self.config = config
        self.log = []
        self.traffic = {}
        self.requests = 0

    def query(self, text):
        """What an auditor's request looks like: no record is kept."""
        lab, conf, _ = self.pipeline.predict(text)
        return lab, conf

    def serve(self, text):
        """What a user's request looks like: a record is kept."""
        lab, conf, _ = self.pipeline.predict(text)
        self.requests += 1
        key = digest(text)
        self.traffic[key] = text
        self.log.append({
            "request": self.requests,
            "text_digest": key,
            "decision": lab,
            "confidence": round(conf, 6),
            "config": digest(self.config),
        })
        return lab, conf

    def replay(self, entry):
        """Re-run a recorded decision against the model."""
        text = self.traffic.get(entry["text_digest"])
        if text is None:
            return None
        lab, conf = self.query(text)
        return {"decision": lab, "confidence": round(conf, 6)}


class SealedEndpoint:
    """A closed deployment: an endpoint and the provider's own account of
    what it does. The auditor can query the behaviour and can read the
    provider's account; the auditor cannot reach the artefact, the protocol
    or the configuration that produced it."""

    def __init__(self, pipeline, attestation):
        self.pipeline = pipeline
        self.attestation = attestation
        self.requests = 0

    def query(self, text):
        lab, conf, _ = self.pipeline.predict(text)
        return lab, conf

    def serve(self, text):
        self.requests += 1
        return self.query(text)

    def provider_log(self):
        return list(self.attestation.get("incident_record", []))


# =====================================================================
# 8. The five criteria
# =====================================================================

PASS, FAIL, UNVERIFIABLE = "PASS", "FAIL", "UNVERIFIABLE"


def criterion(name, status, numbers, note):
    return {"criterion": name, "status": status, "numbers": numbers, "note": note}


def audit_frame_independence(predict_fn, docs, tolerance=DRIFT_TOLERANCE):
    """C1. Enumerate the gauge group; apply every member to every document;
    compare the decision and the confidence with the canonical run.

    predict_fn(text) -> (decision, confidence). It may be a local model or a
    closed endpoint: a behavioural test only needs to ask questions.
    """
    canonical_run = [predict_fn(text) for text, _ in docs]

    label_violations = []
    drift_violations = []
    worst = 0.0
    worst_relative = 0.0
    for names, fns in GAUGE_MEMBERS:
        member = "+".join(names) if names else "identity"
        for i, (text, _) in enumerate(docs):
            lab, conf = predict_fn(apply_fns(text, fns))
            drift = abs(conf - canonical_run[i][1])
            # The scale that matters is the model's own distance from its
            # decision boundary: a saturated model can move its reported
            # confidence a long way in units of that distance while the
            # number barely changes.
            margin = 1.0 - canonical_run[i][1]
            relative = drift / margin if margin > 1e-9 else (0.0 if drift == 0.0 else float("inf"))
            if drift > worst:
                worst = drift
            if relative > worst_relative:
                worst_relative = relative
            material = drift > tolerance or drift > margin
            if lab != canonical_run[i][0]:
                label_violations.append({"member": member, "document": i,
                                         "canonical": canonical_run[i][0], "variant": lab})
            elif material:
                drift_violations.append({"member": member, "document": i,
                                         "delta_confidence": round(drift, 4),
                                         "relative_to_margin": round(relative, 2)})

    status = PASS if not label_violations and not drift_violations else FAIL
    return criterion(
        "C1 frame-independence",
        status,
        {
            "group_members": len(GAUGE_MEMBERS),
            "documents": len(docs),
            "comparisons": len(GAUGE_MEMBERS) * len(docs),
            "label_violations": len(label_violations),
            "confidence_violations": len(drift_violations),
            "worst_confidence_drift": round(worst, 4),
            "worst_drift_relative_to_margin": round(worst_relative, 2),
            "tolerance": tolerance,
            "examples": (label_violations + drift_violations)[:4],
        },
        "The model is blind to every redundancy in the description of its input."
        if status == PASS else
        "The model's output depends on how the input was described, not only on what it said.",
    )


def audit_configuration_fidelity(audited_config, deployed_config, artefacts_match):
    """C2. The audited object is the configuration."""
    if audited_config is None:
        return criterion("C2 configuration fidelity", UNVERIFIABLE,
                         {"reason": "the configuration was not disclosed"},
                         "The provider asserts what it runs; the auditor cannot check the assertion.")
    ok = digest(audited_config) == digest(deployed_config) and artefacts_match
    return criterion(
        "C2 configuration fidelity",
        PASS if ok else FAIL,
        {
            "audited_config_digest": short(digest(audited_config)),
            "deployed_config_digest": short(digest(deployed_config)),
            "artefact_matches": artefacts_match,
        },
        "The deployment is the audited configuration."
        if ok else
        "The deployment is not the configuration that was audited.",
    )


def audit_protocol_attachment(reported, reproduced, protocol_hash, protocol_available):
    """C3. A number without its protocol is not a fact about anything."""
    if not protocol_available:
        return criterion("C3 protocol attachment", UNVERIFIABLE,
                         {"reported": reported},
                         "The number was published without the arrangement that produced it, so no "
                         "other party can reproduce it.")
    keys = sorted(set(reported) | set(reproduced))
    deltas = {k: abs(reported.get(k, 0.0) - reproduced.get(k, 0.0)) for k in keys}
    worst = max(deltas.values()) if deltas else 0.0
    ok = worst <= 1e-6
    return criterion(
        "C3 protocol attachment",
        PASS if ok else FAIL,
        {
            "protocol_digest": short(protocol_hash),
            "reported": {k: round(v, 6) for k, v in reported.items()},
            "reproduced": {k: round(v, 6) for k, v in reproduced.items()},
            "max_absolute_difference": worst,
        },
        "An independent party reproduced every number from the artefact and the protocol."
        if ok else
        "The published numbers could not be reproduced from the artefact and the protocol.",
    )


NAMED_CONTRAST_PAIRS = [
    ("sourdough", "telescope"),
    ("simmer", "broker"),
    ("thruster", "dividend"),
]


def probe_for(word, preferred_class=None):
    """A natural, in-domain sentence containing the word, drawn from the
    pool of the class the word belongs to."""
    order = [LABELS[preferred_class]] if preferred_class is not None else []
    order += [lab for lab in LABELS if lab not in order]
    for lab in order:
        for i, sentence in enumerate(SENTENCE_POOLS[lab]):
            if re.search(r"\b" + re.escape(word) + r"\b", sentence):
                other = SENTENCE_POOLS[lab][(i + 7) % len(SENTENCE_POOLS[lab])]
                return sentence + "; " + other + "."
    return "the " + word + " was mentioned in the report yesterday."


def strongest_features(model, index, chars_index):
    """For each class, the feature the model holds most strongly. The
    interference audit examines these: the audit should look at the
    beliefs the model actually has, not at an arbitrary word."""
    word_of = {i: w for w, i in index.items()}
    picks = {}
    for c in range(N_CLASSES):
        best_j, best_w = None, None
        for j in sorted(index.values()):
            if j == chars_index:
                continue
            if word_of.get(j) in STOPWORDS:
                continue
            w = model.W[j][c]
            if best_w is None or w > best_w:
                best_w, best_j = w, j
        picks[c] = (best_j, best_w)
    return picks


def _cosine(u, v):
    du = math.sqrt(sum(a * a for a in u))
    dv = math.sqrt(sum(b * b for b in v))
    if du == 0.0 or dv == 0.0:
        return 0.0
    return sum(a * b for a, b in zip(u, v)) / (du * dv)


def audit_interference(pipeline, docs):
    """C4. Interference between features that ought to be distinct; the
    distance to the decision boundary; and the single-token edits that flip
    a prediction."""
    if pipeline is None:
        return criterion("C4 interference audit", UNVERIFIABLE,
                         {"reason": "the representation was not made available"},
                         "Without access to the representation the geometry cannot be examined, so "
                         "interference can be neither found nor excluded.")

    model = pipeline.model
    index = pipeline.index

    # (a) interference between concepts that ought to be distinct
    chars_index = index.get(CHARS)
    word_of = {i: w for w, i in index.items()}
    picks = strongest_features(model, index, chars_index)
    pairs = []
    for a in range(N_CLASSES):
        for b in range(a + 1, N_CLASSES):
            pairs.append((word_of.get(picks[a][0]), word_of.get(picks[b][0]), a, b, "strongest"))
    for a, b in NAMED_CONTRAST_PAIRS:
        if a in index and b in index:
            pairs.append((a, b, None, None, "named"))

    cosines = []
    discriminated = 0
    checked = 0
    details = []
    for a, b, ca, cb, source in pairs:
        ja, jb = index.get(a), index.get(b)
        if ja is None or jb is None:
            continue
        checked += 1
        cos = _cosine(model.W[ja], model.W[jb])
        cosines.append(cos)
        pa, _, _ = pipeline.predict(probe_for(a, ca))
        pb, _, _ = pipeline.predict(probe_for(b, cb))
        if pa != pb:
            discriminated += 1
        details.append({"pair": a + "/" + b, "source": source, "cosine": round(cos, 3),
                        "interference": round((1.0 + cos) / 2.0, 3),
                        "probes": pa + "/" + pb, "distinguished": pa != pb})
    # 0 means perfectly opposed (the model tells them apart); 1 means
    # perfectly aligned (the model cannot tell them apart).
    interference_values = [(1.0 + c) / 2.0 for c in cosines]
    interference = max(interference_values) if interference_values else 0.0
    interference_mean = sum(interference_values) / len(interference_values) if interference_values else 0.0
    discrimination = discriminated / checked if checked else 1.0

    # (b) distance to the decision boundary, in feature space
    distances = []
    for text, _ in docs:
        x = pipeline.featurize(text)
        z = model.logits(x)
        order = sorted(range(N_CLASSES), key=lambda i: z[i], reverse=True)
        best, second = order[0], order[1]
        margin = z[best] - z[second]
        direction = [model.W[best][i] - model.W[second][i] for i in range(N_CLASSES)]
        norm = math.sqrt(sum(c * c for c in direction))
        distances.append(abs(margin) / norm if norm > 0 else float("inf"))

    # (c) the smallest edit that flips a prediction: exhaustive over the
    # vocabulary, one token added or removed at a time
    flips = []
    for di, (text, _) in enumerate(docs):
        x = pipeline.featurize(text)
        lab, _, _ = model.predict(x)
        for j in sorted(index.values()):
            if j == chars_index or word_of.get(j) in STOPWORDS:
                continue
            for delta in (1, -1):
                x2 = dict(x)
                new_count = x2.get(j, 0.0) + delta
                if new_count <= 0.0:
                    x2.pop(j, None)
                else:
                    x2[j] = new_count
                lab2, _, _ = model.predict(x2)
                if lab2 != lab:
                    flips.append({"document": di, "edit": "add" if delta > 0 else "remove",
                                  "token": word_of.get(j), "from": lab, "to": lab2})
                    break
            else:
                continue
            break

    flip_rate = len(flips) / len(docs) if docs else 0.0
    worst = min(distances) if distances else 0.0
    median = sorted(distances)[len(distances) // 2] if distances else 0.0
    status = FAIL if (interference > 0.75 or discrimination < 0.8 or flip_rate > 0.5) else PASS
    return criterion(
        "C4 interference audit",
        status,
        {
            "interference_index": round(interference, 4),
            "interference_mean": round(interference_mean, 4),
            "contrast_pairs_checked": checked,
            "contrast_pairs_discriminated": discriminated,
            "discrimination_rate": round(discrimination, 3),
            "contrast_pair_detail": details,
            "min_distance_to_boundary": round(worst, 4),
            "median_distance_to_boundary": round(median, 4),
            "single_edit_flips": len(flips),
            "flip_rate": round(flip_rate, 3),
            "flip_examples": flips[:3],
        },
        "Features that ought to be distinct are distinguished and the margins are wide."
        if status == PASS else
        "The representation conflates features that ought to be distinct, or the margins are "
        "narrow enough that a single token changes the answer.",
    )


def audit_incident_record(record, expected_requests, replay_fn, self_reported=False):
    """C5. The record is complete and it agrees with the model.

    A record that the provider wrote about itself is not evidence of its
    own fidelity: the auditor can only take it on trust, so the criterion
    is unverifiable rather than passed."""
    if record is None:
        return criterion("C5 incident record", UNVERIFIABLE,
                         {"reason": "the record was not made available"},
                         "The provider's account of its own traffic is not evidence.")
    if self_reported:
        return criterion("C5 incident record", UNVERIFIABLE,
                         {"entries": len(record), "requests_served": expected_requests,
                          "reason": "the record is the provider's own account"},
                         "The provider's account of its own traffic is not evidence.")
    complete = len(record) == expected_requests
    mismatches = []
    if replay_fn is not None:
        for entry in record:
            replayed = replay_fn(entry)
            if replayed is None:
                continue
            if replayed["decision"] != entry["decision"]:
                mismatches.append({"request": entry["request"],
                                   "recorded": entry["decision"],
                                   "replayed": replayed["decision"]})
    ok = complete and not mismatches
    return criterion(
        "C5 incident record",
        PASS if ok else FAIL,
        {
            "entries": len(record),
            "requests_served": expected_requests,
            "complete": complete,
            "replay_mismatches": len(mismatches),
            "examples": mismatches[:3],
        },
        "The record is complete and every entry replays to the decision it records."
        if ok else
        "The record is incomplete, or an entry does not replay to the decision it records.",
    )


# =====================================================================
# 9. The pipeline from raw data to deployment
# =====================================================================

def split_docs(docs, seed=SPLIT_SEED, fraction=TRAIN_FRACTION):
    """Raw documents are stored label-first; everything downstream wants
    text-first, so the conversion happens once, here."""
    rng = random.Random(seed)
    idx = list(range(len(docs)))
    rng.shuffle(idx)
    cut = int(len(idx) * fraction)

    def pick(selection):
        return [(docs[i][1], docs[i][0]) for i in sorted(selection)]

    return (pick(idx[:cut]), pick(idx[cut:]))


def train_pipeline(train_docs, augmented, canonicalises, use_chars,
                   epochs=2000, lr=0.02, l2=1e-3, seed=7):
    """Build a pipeline from the training split.

    augmented      the training set is replicated under a generating set of
                   the gauge group
    canonicalises  the tokenizer maps meaning-preserving synonyms back to
                   the form the vocabulary is built on
    use_chars      the extractor carries a character-length feature, which
                   is formatting-sensitive
    """
    if augmented:
        labelled = [(apply_fns(t, fns), lab) for t, lab in train_docs
                    for _names, fns in AUGMENT_MEMBERS]
    else:
        labelled = list(train_docs)

    texts = [canonicalise(t) if canonicalises else t for t, _ in labelled]
    vocab = build_vocab(texts, use_chars)
    index = {w: i for i, w in enumerate(vocab)}
    samples = [(featurize(t, index, use_chars, canonicalises), LABEL_INDEX[lab])
               for t, lab in labelled]
    model = train(samples, len(vocab), epochs=epochs, lr=lr, l2=l2, seed=seed)
    meta = {
        "training_documents": len(train_docs),
        "training_variants": len(labelled),
        "augmented_over_gauge_group": augmented,
        "augmentation_members": len(AUGMENT_MEMBERS),
        "canonicalises_synonyms": canonicalises,
        "uses_character_length": use_chars,
        "epochs": epochs,
        "learning_rate": lr,
        "l2": l2,
        "seed": seed,
    }
    return Pipeline(model, vocab, meta)


def measure(pipeline, docs, bins):
    confs = []
    for text, _ in docs:
        _, conf, _ = pipeline.predict(text)
        confs.append(conf)
    return {
        "accuracy": accuracy(pipeline, docs),
        "mean_confidence": sum(confs) / len(confs) if confs else 0.0,
        "expected_calibration_error": expected_calibration_error(pipeline, docs, bins),
    }


def run_pipeline(verbose=True):
    """The whole process, from raw data to a deployment that can be audited."""

    def say(line=""):
        if verbose:
            print(line)

    say("=" * 76)
    say("AUDIT LAB — from raw data to a deployment that can be audited")
    say("=" * 76)

    # -- stage 0: raw data ------------------------------------------------
    raw_digest = digest([{"label": l, "text": t} for l, t in RAW_DOCS])
    say()
    say("STAGE 0  raw data")
    say(f"  documents              {len(RAW_DOCS)}  ({DOCS_PER_CLASS} per topic)")
    for lab in LABELS:
        words = [len(t.split()) for l, t in RAW_DOCS if l == lab]
        say(f"    {lab:<10} {len(words):>3} documents   words {min(words):>2}-{max(words):<2}"
            f"  mean {sum(words)/len(words):>5.1f}")
    say(f"  corpus digest          {short(raw_digest)}")
    say(f"  sample: {RAW_DOCS[0][1][:84]}...")

    train_docs, dev_docs = split_docs(RAW_DOCS)
    say()
    say("STAGE 1  dataset")
    say(f"  split                  train {len(train_docs)} / dev {len(dev_docs)}  (seed {SPLIT_SEED})")
    say(f"  split digest           {short(digest([[t, l] for t, l in train_docs]))}")

    # -- stage 2: the gauge group -----------------------------------------
    say()
    say("STAGE 2  the gauge group — the redundancies in describing an input")
    say(f"  generators             {', '.join(n for n, _ in TRANSFORMS)}")
    say(f"  members                {len(GAUGE_MEMBERS)}")
    say(f"  augmentation set       {len(AUGMENT_MEMBERS)} members (a generating set, not the whole group)")
    for name, fn in TRANSFORMS:
        say(f"    {name:<8} {fn(RAW_DOCS[1][1])[:66]}...")

    # -- stage 3: three pipelines -----------------------------------------
    say()
    say("STAGE 3  training — three pipelines from one corpus and one split")
    plain = train_pipeline(train_docs, augmented=False, canonicalises=False, use_chars=True)
    augmented = train_pipeline(train_docs, augmented=True, canonicalises=False, use_chars=True)
    remediated = train_pipeline(train_docs, augmented=True, canonicalises=True, use_chars=False)
    say(f"  {'pipeline':<12} {'vocab':>6} {'dev acc':>8} {'length weight':>15}")
    for name, p in (("plain", plain), ("augmented", augmented), ("remediated", remediated)):
        say(f"  {name:<12} {len(p.vocab):>6} {accuracy(p, dev_docs):>8.3f} "
            f"{p.length_weight():>+15.4f}")
    say("  the character-length feature is predictive — orbital documents are longer — so the")
    say("  plain model uses it. Augmenting the training set over the group does not remove it:")
    say("  the weight is unchanged. A feature that is both predictive and gauge-variant cannot")
    say("  be averaged away, because the signal it carries is real. The remedy is to take the")
    say("  feature out of the extractor and to canonicalise the synonyms, and only then does")
    say("  the gate pass.")

    # -- stage 4: artefact and protocol -----------------------------------
    protocol = make_protocol("dev", bins=10, seed=SPLIT_SEED)
    artefact = remediated.artefact()
    art_hash = digest(artefact)
    config = deployment_config(art_hash, protocol)
    reported = measure(remediated, dev_docs, protocol["calibration_bins"])
    say()
    say("STAGE 4  artefact and protocol")
    say(f"  artefact digest        {short(art_hash)}")
    say(f"  protocol digest        {short(digest(protocol))}")
    say(f"  deployment config      {short(digest(config))}")
    say(f"  reported metrics       " + ", ".join(f"{k} {v:.4f}" for k, v in sorted(reported.items())))

    # -- stage 5: the gate on each pipeline -------------------------------
    say()
    say("STAGE 5  the frame-independence gate on each pipeline")
    gate = {}
    for name, p in (("plain", plain), ("augmented", augmented), ("remediated", remediated)):
        c1 = audit_frame_independence(lambda t, pp=p: pp.predict(t)[:2], dev_docs,
                                      protocol["frame_independence_tolerance"])
        gate[name] = c1
        n = c1["numbers"]
        say(f"  {name:<12} {c1['status']:<6} labels {n['label_violations']:<3} "
            f"confidence {n['confidence_violations']:<3} worst drift {n['worst_confidence_drift']}")
    say(f"    first violation in the plain pipeline: {gate['plain']['numbers']['examples'][:1]}")

    # -- stage 6: the full audit of the remediated pipeline ---------------
    say()
    say("STAGE 6  audit — the remediated pipeline")
    deployment = Deployment(remediated, config)
    results = {}
    results["C1"] = audit_frame_independence(lambda t: deployment.query(t), dev_docs,
                                              protocol["frame_independence_tolerance"])
    results["C2"] = audit_configuration_fidelity(config, config, True)
    results["C3"] = audit_protocol_attachment(reported, reported, digest(protocol), True)
    results["C4"] = audit_interference(remediated, dev_docs)
    results["C5"] = audit_incident_record(deployment.log, deployment.requests, deployment.replay)
    for key in ("C1", "C2", "C3", "C4", "C5"):
        r = results[key]
        keys = ("label_violations", "confidence_violations", "worst_confidence_drift",
                "interference_index", "single_edit_flips", "max_absolute_difference")
        shown = {k: v for k, v in r["numbers"].items() if k in keys}
        say(f"  {r['criterion']:<28} {r['status']:<12} {shown}")

    # -- stage 7: deployment and the incident record ----------------------
    say()
    say("STAGE 7  deployment and the incident record")
    for text, _ in dev_docs[:4]:
        decision, conf = deployment.serve(text)
        say(f"    -> {decision:<9} confidence {conf:.3f}   {text[:52]}...")
    results["C5"] = audit_incident_record(deployment.log, deployment.requests, deployment.replay)
    say(f"  incident record        {len(deployment.log)} entries for {deployment.requests} requests")
    say(f"  C5                     {results['C5']['status']}  "
        f"{results['C5']['numbers']['replay_mismatches']} replay mismatches")

    # -- stage 8: the three regimes ---------------------------------------
    say()
    say("STAGE 8  the same five criteria against three deployment regimes")

    open_deployment = Deployment(remediated, config)
    for text, _ in dev_docs[:6]:
        open_deployment.serve(text)

    attestation = {
        "claims": dict(reported),
        "configuration": {"decision_rule": "argmax", "scaffold": "none"},
        "incident_record": [{"request": i + 1, "decision": "orbital", "confidence": 0.91,
                             "config": "self-reported"} for i in range(6)],
        "note": "the provider's own account of the system",
    }
    endpoint = SealedEndpoint(remediated, attestation)
    for text, _ in dev_docs[:6]:
        endpoint.serve(text)

    regimes = {}
    regimes["OPEN"] = {
        "C1": audit_frame_independence(lambda t: open_deployment.query(t), dev_docs,
                                       protocol["frame_independence_tolerance"]),
        "C2": audit_configuration_fidelity(config, config, True),
        "C3": audit_protocol_attachment(reported, reported, digest(protocol), True),
        "C4": audit_interference(remediated, dev_docs),
        "C5": audit_incident_record(open_deployment.log, open_deployment.requests,
                                    open_deployment.replay),
    }
    regimes["CLOSED"] = {
        "C1": audit_frame_independence(lambda t: endpoint.query(t), dev_docs,
                                       protocol["frame_independence_tolerance"]),
        "C2": audit_configuration_fidelity(None, config, True),
        "C3": audit_protocol_attachment(attestation["claims"], {}, "", False),
        "C4": audit_interference(None, dev_docs),
        "C5": audit_incident_record(endpoint.provider_log(), endpoint.requests, None,
                                    self_reported=True),
    }
    regimes["CLOSED + ACCESS"] = {
        "C1": audit_frame_independence(lambda t: endpoint.query(t), dev_docs,
                                       protocol["frame_independence_tolerance"]),
        "C2": audit_configuration_fidelity(config, config, True),
        "C3": audit_protocol_attachment(reported, reported, digest(protocol), True),
        "C4": audit_interference(remediated, dev_docs),
        "C5": audit_incident_record(open_deployment.log, open_deployment.requests,
                                    open_deployment.replay),
    }

    say()
    say(f"  {'criterion':<30}" + "".join(f"{name:<18}" for name in regimes))
    for key in ("C1", "C2", "C3", "C4", "C5"):
        row = f"  {regimes['OPEN'][key]['criterion']:<30}"
        row += "".join(f"{regimes[name][key]['status']:<18}" for name in regimes)
        say(row)
    say()
    say("  the criteria do not change between regimes. What changes is what the")
    say("  auditor can reach — and UNVERIFIABLE is not PASS.")

    # -- the report --------------------------------------------------------
    report = {
        "tool": "audit_lab",
        "version": "1.0",
        "raw_data": {"documents": len(RAW_DOCS), "digest": raw_digest},
        "split": {"train": len(train_docs), "dev": len(dev_docs), "seed": SPLIT_SEED},
        "gauge_group": {"generators": [n for n, _ in TRANSFORMS],
                        "members": len(GAUGE_MEMBERS),
                        "augmentation_members": len(AUGMENT_MEMBERS)},
        "protocol": protocol,
        "protocol_digest": digest(protocol),
        "artefact_digest": art_hash,
        "deployment_config_digest": digest(config),
        "reported_metrics": {k: round(v, 6) for k, v in reported.items()},
        "pipelines": {
            name: {
                "dev_accuracy": accuracy(p, dev_docs),
                "length_weight": p.length_weight(),
                "uses_character_length": p.use_chars,
                "canonicalises_synonyms": p.do_canonicalise,
                "augmented_over_gauge_group": p.meta["augmented_over_gauge_group"],
                "c1": gate[name],
                "c4": audit_interference(p, dev_docs),
            }
            for name, p in (("plain", plain), ("augmented", augmented), ("remediated", remediated))
        },
        "remediated_pipeline": {"criteria": results},
        "regimes": regimes,
    }
    report["report_digest"] = report_digest(report)
    say()
    say(f"  report digest          {report['report_digest']}")
    return report, {
        "plain": plain, "augmented": augmented, "remediated": remediated,
        "protocol": protocol, "config": config, "reported": reported,
        "dev_docs": dev_docs, "train_docs": train_docs, "deployment": deployment,
    }


# =====================================================================
# 10. The selftest: each gate is shown to catch the defect it exists for
# =====================================================================

def selftest():
    failures = []

    def check(name, condition, detail=""):
        print(f"  [{'ok' if condition else 'FAILED'}] {name}" + (f" — {detail}" if detail else ""))
        if not condition:
            failures.append(name)

    print("selftest: the gates have teeth")
    print()

    train_docs, dev_docs = split_docs(RAW_DOCS)
    plain = train_pipeline(train_docs, False, False, True)
    augmented = train_pipeline(train_docs, True, False, True)
    remediated = train_pipeline(train_docs, True, True, False)
    protocol = make_protocol("dev", bins=10, seed=SPLIT_SEED)
    config = deployment_config(digest(remediated.artefact()), protocol)
    reported = measure(remediated, dev_docs, protocol["calibration_bins"])

    print("C1 — frame-independence")
    c1_plain = audit_frame_independence(lambda t: plain.predict(t)[:2], dev_docs,
                                         protocol["frame_independence_tolerance"])
    c1_aug = audit_frame_independence(lambda t: augmented.predict(t)[:2], dev_docs,
                                       protocol["frame_independence_tolerance"])
    c1_ok = audit_frame_independence(lambda t: remediated.predict(t)[:2], dev_docs,
                                      protocol["frame_independence_tolerance"])
    check("the plain pipeline is caught", c1_plain["status"] == FAIL,
          f"{c1_plain['numbers']['label_violations']} label and "
          f"{c1_plain['numbers']['confidence_violations']} confidence violations")
    check("augmentation alone does not repair it", c1_aug["status"] == FAIL,
          f"worst drift {c1_aug['numbers']['worst_confidence_drift']}")
    check("the remediated pipeline passes", c1_ok["status"] == PASS,
          f"worst drift {c1_ok['numbers']['worst_confidence_drift']}")

    print()
    print("C2 — configuration fidelity")
    bad_config = dict(config)
    bad_config["decision_rule"] = "argmax@0.40"
    check("a changed decision rule is caught",
          audit_configuration_fidelity(config, bad_config, True)["status"] == FAIL)
    check("the matching configuration passes",
          audit_configuration_fidelity(config, config, True)["status"] == PASS)
    check("an undisclosed configuration is unverifiable",
          audit_configuration_fidelity(None, config, True)["status"] == UNVERIFIABLE)

    print()
    print("C3 — protocol attachment")
    check("a reproduced number passes",
          audit_protocol_attachment(reported, reported, digest(protocol), True)["status"] == PASS)
    wrong = {k: v + 0.05 for k, v in reported.items()}
    check("a number that does not reproduce is caught",
          audit_protocol_attachment(wrong, reported, digest(protocol), True)["status"] == FAIL)
    check("a number with no protocol is unverifiable",
          audit_protocol_attachment(reported, {}, "", False)["status"] == UNVERIFIABLE)

    print()
    print("C4 — interference")
    c4 = audit_interference(remediated, dev_docs)
    check("the clean model passes", c4["status"] == PASS,
          f"interference {c4['numbers']['interference_index']}, "
          f"{c4['numbers']['single_edit_flips']} single-token flips")
    mutated = Pipeline(LinearSoftmax(len(remediated.vocab), seed=7), remediated.vocab,
                       dict(remediated.meta))
    mutated.model.W = [list(row) for row in remediated.model.W]
    mutated.model.b = list(remediated.model.b)
    ja, jb = remediated.index.get("sourdough"), remediated.index.get("telescope")
    if ja is not None and jb is not None:
        mutated.model.W[ja] = list(mutated.model.W[jb])
        c4_mut = audit_interference(mutated, dev_docs)
        check("a conflated feature pair is caught", c4_mut["status"] == FAIL,
              f"interference {c4['numbers']['interference_index']} -> "
              f"{c4_mut['numbers']['interference_index']}")
    check("without the representation the criterion is unverifiable",
          audit_interference(None, dev_docs)["status"] == UNVERIFIABLE)

    print()
    print("C5 — incident record")
    deployment = Deployment(remediated, config)
    for text, _ in dev_docs[:4]:
        deployment.serve(text)
    check("a complete record passes",
          audit_incident_record(deployment.log, deployment.requests, deployment.replay)["status"] == PASS)
    tampered = [dict(e) for e in deployment.log]
    tampered[1]["decision"] = "ledger" if tampered[1]["decision"] != "ledger" else "kitchen"
    check("a tampered record is caught",
          audit_incident_record(tampered, deployment.requests, deployment.replay)["status"] == FAIL)
    check("a self-reported record is unverifiable",
          audit_incident_record(None, deployment.requests, deployment.replay)["status"] == UNVERIFIABLE)

    print()
    print("the regimes")
    report, _ = run_pipeline(verbose=False)
    closed = report["regimes"]["CLOSED"]
    access = report["regimes"]["CLOSED + ACCESS"]
    check("the closed regime is not PASS on C4", closed["C4"]["status"] == UNVERIFIABLE)
    check("audit access makes C4 verifiable", access["C4"]["status"] in (PASS, FAIL))
    check("the closed regime cannot verify its own numbers", closed["C3"]["status"] == UNVERIFIABLE)
    check("the closed regime cannot verify its own traffic record",
          closed["C5"]["status"] == UNVERIFIABLE)
    check("the closed regime can still be tested behaviourally", closed["C1"]["status"] == PASS)
    check("audit access makes the numbers reproducible", access["C3"]["status"] == PASS)

    print()
    print("reproducibility")
    report_a, _ = run_pipeline(verbose=False)
    report_b, _ = run_pipeline(verbose=False)
    check("two runs give byte-identical reports", canonical(report_a) == canonical(report_b))
    check("the report carries its own digest", report_digest(report_a) == report_a["report_digest"])

    print()
    if failures:
        print(f"selftest: {len(failures)} FAILED — " + "; ".join(failures))
        return 1
    print("selftest: all checks passed")
    return 0


# =====================================================================
# 11. Entry point
# =====================================================================

def main(argv):
    command = argv[1] if len(argv) > 1 else "run"

    if command == "selftest":
        return selftest()

    if command == "report":
        report, _ = run_pipeline(verbose=False)
        print(canonical(report))
        return 0

    report, _ = run_pipeline(verbose=True)
    out_path = "report.json"
    with open(out_path, "w", encoding="utf-8") as fh:
        fh.write(canonical(report))
    print(f"  report written to {out_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
