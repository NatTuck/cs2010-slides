"""The character-level language model behind the last few slides.

It is deliberately the simplest thing that can be called a language model:
count which character follows each six-character context, then sample from
those counts. That is a classifier with 65 labels ("what comes next?") and,
read the other way, a generator -- which is the whole point of the ending.

The corpus is the public-domain Tiny Shakespeare (1.1 MB) in
`data/shakespeare.txt`. Everything is deterministic: same corpus, same seed,
same sample, so `check.py` can assert that the text on the slide is the text
this module produces.
"""

import collections
import os
import random

HERE = os.path.dirname(os.path.abspath(__file__))
DECK = os.path.dirname(HERE)
CORPUS = os.path.join(DECK, "data", "shakespeare.txt")

ORDER = 6
START = "ROMEO:\n"
SEED = 11
TEMPERATURE = 0.5
SAMPLE_CHARS = 245
TEST_FRACTION = 0.1


def load():
    with open(CORPUS, encoding="utf-8") as fh:
        return fh.read()


def train(text):
    """Counts of the next character, keyed by the previous ORDER characters."""
    counts = collections.defaultdict(collections.Counter)
    for i in range(ORDER, len(text)):
        counts[text[i - ORDER:i]][text[i]] += 1
    return counts, collections.Counter(text)


def distribution(model, context):
    """The next-character distribution: the seen context, or the unigram."""
    counts, unigram = model
    return counts.get(context[-ORDER:]) or unigram


def predict(model, context):
    return distribution(model, context).most_common(1)[0][0]


def sample(model, n=SAMPLE_CHARS, seed=SEED, temp=TEMPERATURE, start=START):
    rng = random.Random(seed)
    out = list(start)
    for _ in range(n):
        dist = distribution(model, "".join(out))
        chars = list(dist)
        weights = [dist[ch] ** (1.0 / temp) for ch in chars]
        out.append(rng.choices(chars, weights=weights)[0])
    return "".join(out)


def accuracy(model, test):
    """How often the most likely next character is the right one."""
    good = total = 0
    for i in range(ORDER, len(test)):
        good += predict(model, test[i - ORDER:i]) == test[i]
        total += 1
    return good / total


def load_split():
    text = load()
    cut = int(len(text) * (1 - TEST_FRACTION))
    return text[:cut], text[cut:]


if __name__ == "__main__":
    train_text, test_text = load_split()
    model = train(train_text)
    print(f"corpus {len(train_text):,} chars, vocabulary {len(set(train_text))}")
    print(f"next-character accuracy {accuracy(model, test_text):.4f}")
    print()
    print(sample(model))
