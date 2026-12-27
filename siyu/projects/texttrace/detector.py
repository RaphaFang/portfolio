"""Reads a text word by word and says who the detector thinks wrote it.

Adapted from models/reading_path.py and calculations/word_evidence.py in TextTrace (MIT, see LICENSE).
"""
import re
from collections import Counter
from pathlib import Path

import numpy as np

PART, MOST = 150, 1500  # trained on 150-word texts, so a longer text is read in parts
TASKS = ["polish", "rewrite", "generate", "scratch"]  # from a little AI to only AI

with np.load(Path(__file__).parent / "model.npz") as saved:
    def _numbered(name, start=0):
        return {t: i for i, t in enumerate(saved[name + "_terms"].tobytes().decode().split("\n"), start)}

    WORDS = _numbered("word")
    PIECES = _numbered("char", len(WORDS))
    IDF = np.concatenate([saved["word_idf"], saved["char_idf"]])
    FIVE, SIX = ((saved[n + "_coef"], saved[n + "_start"], saved[n + "_classes"].tolist()) for n in ("five", "six"))
MODELS = SIX[2]
_human, _tasks = FIVE[2].index("human"), [FIVE[2].index(t) for t in TASKS]


def _pieces(word):
    """Every 3, 4 and 5 letters in a row, with a space at both ends. Same as "char_wb" in scikit-learn."""
    w = f" {word.lower()} "
    for n in (3, 4, 5):
        yield from (w[i:i + n] for i in range(max(1, len(w) - n + 1)))
        if len(w) <= n:  # a short word counts once
            return


def find(words):
    """The features in one part, each with the places of the words behind it: single words, pairs and pieces."""
    tokens = [(i, t) for i, w in enumerate(words) for t in re.findall(r"\b\w\w+\b", w.lower())]
    hits = [((i,), WORDS.get(t)) for i, t in tokens]
    hits += [((i, j), WORDS.get(f"{a} {b}")) for (i, a), (j, b) in zip(tokens, tokens[1:])]
    hits += [((i,), PIECES.get(g)) for i, w in enumerate(words) for g in _pieces(w)]
    return [h for h in hits if h[1] is not None]


def features(words, hits):
    """TF-IDF after each word, as TfidfVectorizer makes it. One row per word, one column per feature that occurs."""
    ids, column = np.unique(np.array([f for _, f in hits], int), return_inverse=True)
    count = np.zeros((len(words), len(ids)))
    np.add.at(count, ([places[-1] for places, _ in hits], column), 1)
    count = count.cumsum(0)
    x = np.where(count > 0, 1 + np.log(np.maximum(count, 1)), 0) * IDF[ids]
    for block in (ids < len(WORDS), ids >= len(WORDS)):  # words and pieces are scaled apart
        size = np.sqrt((x[:, block] ** 2).sum(1, keepdims=True))
        x[:, block] /= np.where(size > 0, size, 1)
    return ids, x


def chances(ids, x, model):
    coef, start, _ = model
    score = x @ coef[:, ids].T + start
    p = np.exp(score - score.max(1, keepdims=True))
    return p / p.sum(1, keepdims=True)


def pushes(words, hits, ids, x, p):
    """How hard each word of one part pushes to AI (+) or human (-). They add up to log(P(AI) / P(human))."""
    weights = FIVE[0][:, ids]
    mix = p[_tasks] / p[_tasks].sum()  # likely tasks count more
    pull = dict(zip(ids.tolist(), (x * (mix @ weights[_tasks] - weights[_human])).tolist()))
    seen, out = Counter(f for _, f in hits), np.zeros(len(words))
    for places, f in hits:
        for i in places:
            out[i] += pull[f] / seen[f] / len(places)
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
    five, six, push = [], [], []
    for a, b in parts:
        hits = find(words[a:b])
        ids, x = features(words[a:b], hits)
        five.append(chances(ids, x, FIVE))
        six.append(chances(ids, x, SIX))
        push.append(pushes(words[a:b], hits, ids, x[-1], five[-1][-1]))
    five, six = (join(np.concatenate(p), parts) for p in (five, six))
    gaps = [text[a.end():b.start()].count("\n") for a, b in zip(found, found[1:len(words)])]
    return {
        "words": words, "breaks": [0] + [min(2, g) for g in gaps], "total": len(found), "part": PART,
        "push": np.concatenate(push).round(4).tolist(),
        "ai": (1 - five[:, _human]).round(4).tolist(),
        "tasks": five[:, _tasks].round(4).tolist(), "models": six.round(4).tolist(),
    }
