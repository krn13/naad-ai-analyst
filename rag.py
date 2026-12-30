# rag.py
# RAG = Retrieval-Augmented Generation: look things up first, then answer.
# Here we "retrieve" the example questions most similar to the new question.
#
# How similarity works (version 1, no extra API needed):
#   1. Turn each question into a VECTOR: a count of each word in it.
#      "how many pro customers" -> {"how": 1, "many": 1, "pro": 1, "customers": 1}
#   2. Compare two vectors with COSINE SIMILARITY: 1.0 = same words, 0.0 = nothing shared.
#
# Later upgrade: swap make_vector() for real embeddings (an embeddings API),
# which match by MEANING, not just shared words. The rest of this file stays the same.

import math
import re

from examples import EXAMPLES

# Common words that don't help tell questions apart
STOP_WORDS = {"the", "a", "an", "is", "are", "do", "does", "we", "of", "in", "on",
              "what", "which", "who", "to", "for", "by", "have", "has", "and", "our"}


def make_vector(text):
    """Turn text into a word-count vector (a dictionary of word -> count)."""
    words = re.findall(r"[a-z0-9]+", text.lower())
    vector = {}
    for w in words:
        if w in STOP_WORDS:
            continue
        vector[w] = vector.get(w, 0) + 1
    return vector


def similarity(v1, v2):
    """Cosine similarity between two word-count vectors (0.0 to 1.0)."""
    total = 0
    for word in v1:
        if word in v2:
            total = total + v1[word] * v2[word]
    length1 = math.sqrt(sum(n * n for n in v1.values()))
    length2 = math.sqrt(sum(n * n for n in v2.values()))
    if length1 == 0 or length2 == 0:
        return 0.0
    return total / (length1 * length2)


# Make the vectors for all examples once, when the program starts
EXAMPLE_VECTORS = [(ex, make_vector(ex["question"])) for ex in EXAMPLES]


def find_similar(question, k=3):
    """Return the k examples most similar to the question."""
    q_vector = make_vector(question)
    scored = []
    for ex, ex_vector in EXAMPLE_VECTORS:
        scored.append((similarity(q_vector, ex_vector), ex))
    scored.sort(key=lambda pair: pair[0], reverse=True)  # biggest score first
    return [ex for score, ex in scored[:k] if score > 0]
