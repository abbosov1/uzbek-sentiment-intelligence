import numpy as np
from scipy.sparse import hstack
from sklearn.feature_extraction.text import HashingVectorizer
from sklearn.preprocessing import normalize as l2

LABELS = ["NEG", "NEU", "POS"]
N_FEATURES = 2**17


def counts(texts):
    opts = dict(
        n_features=N_FEATURES, alternate_sign=False, norm=None, dtype=np.float32
    )
    word = HashingVectorizer(
        ngram_range=(1, 2), token_pattern=r"(?u)\b\w+\b|[^\w\s]", **opts
    )
    char = HashingVectorizer(ngram_range=(3, 5), analyzer="char_wb", **opts)
    return hstack([word.transform(texts), char.transform(texts)], format="csr")


def tfidf(matrix, idf):
    result = matrix.copy()
    np.log(result.data, out=result.data)
    result.data += 1
    result.data *= idf[result.indices]
    return l2(result, copy=False)
