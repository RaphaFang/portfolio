"""Reads a text word by word and says who the detector thinks wrote it.

Adapted from models/reading_path.py and calculations/word_evidence.py in TextTrace (MIT, see LICENSE).
"""
import re
from collections import Counter
from pathlib import Path

import numpy as np
from scipy.sparse import hstack
from sklearn.feature_extraction.text import TfidfVectorizer

PART, MOST = 150, 600  # trained on 150-word texts, so a longer text is read in parts
TASKS = ["polish", "rewrite", "generate", "scratch"]  # from a little AI to only AI

with np.load(Path(__file__).parent / "model.npz") as saved:
    def _vectorizer(name, **settings):
        terms = saved[name + "_terms"].tobytes().decode().split("\n")
        v = TfidfVectorizer(vocabulary={t: i for i, t in enumerate(terms)}, dtype=np.float32, sublinear_tf=True, **settings)
        v.idf_ = saved[name + "_idf"]
        return v

    WORDS = _vectorizer("word", ngram_range=(1, 2))
    PIECES = _vectorizer("char", analyzer="char_wb", ngram_range=(3, 5))
    FIVE, SIX = ((saved[n + "_coef"], saved[n + "_start"], saved[n + "_classes"].tolist()) for n in ("five", "six"))
MODELS = SIX[2]
_human, _tasks = FIVE[2].index("human"), [FIVE[2].index(t) for t in TASKS]
_prepare, _tokens, _grams = WORDS.build_preprocessor(), WORDS.build_tokenizer(), PIECES.build_analyzer()


def features(texts):
    return hstack([WORDS.transform(texts), PIECES.transform(texts)]).tocsr()


def chances(x, model):
    coef, start, _ = model
    score = x @ coef.T + start
    p = np.exp(score - score.max(1, keepdims=True))
    return p / p.sum(1, keepdims=True)


def pushes(words):
    """How hard each word of one part pushes to AI (+) or human (-). They add up to log(P(AI) / P(human))."""
    x = features([" ".join(words)])
    p, weights = chances(x, FIVE)[0], FIVE[0][:, x.indices]
    mix = p[_tasks] / p[_tasks].sum()  # likely tasks count more
    pull = dict(zip(x.indices.tolist(), (x.data * (mix @ weights[_tasks] - weights[_human])).tolist()))
    # Find the words behind each feature: single words, pairs of words and pieces of words
    tokens = [(i, t) for i, w in enumerate(words) for t in _tokens(_prepare(w))]
    hits = [((i,), WORDS.vocabulary_.get(t)) for i, t in tokens]
    hits += [((i, j), WORDS.vocabulary_.get(f"{a} {b}")) for (i, a), (j, b) in zip(tokens, tokens[1:])]
    hits += [((i,), PIECES.vocabulary_[g] + len(WORDS.vocabulary_)) for i, w in enumerate(words) for g in _grams(w) if g in PIECES.vocabulary_]
    seen, out = Counter(f for _, f in hits), np.zeros(len(words))
    for ids, f in hits:
        if f in pull:
            for i in ids:
                out[i] += pull[f] / seen[f] / len(ids)
    # Share what is left, such as the starting value, so that the sum is exact
    human = float(np.clip(p[_human], 1e-9, 1 - 1e-9))
    return out + (np.log((1 - human) / human) - out.sum()) / len(words)


def join(p, parts):
    """The average answer so far, where longer parts count more."""
    out, done = np.empty_like(p), 0.0
    for a, b in parts:
        n = np.arange(1, b - a + 1)[:, None]
        out[a:b] = (done + n * p[a:b]) / (a + n)
        done = done + (b - a) * p[b - 1]
    return out


def read(text):
    found = list(re.finditer(r"\S+", text))
    words = [m.group() for m in found[:MOST]]
    parts = [(a, min(a + PART, len(words))) for a in range(0, len(words), PART)]
    x = features([" ".join(words[a:i + 1]) for a, b in parts for i in range(a, b)])
    five, six = (join(chances(x, m), parts).astype(float) for m in (FIVE, SIX))
    gaps = [text[a.end():b.start()].count("\n") for a, b in zip(found, found[1:len(words)])]
    return {
        "words": words, "breaks": [0] + [min(2, g) for g in gaps], "total": len(found),
        "push": np.concatenate([pushes(words[a:b]) for a, b in parts]).round(4).tolist(),
        "ai": (1 - five[:, _human]).round(4).tolist(),
        "tasks": five[:, _tasks].round(4).tolist(), "models": six.round(4).tolist(),
    }
