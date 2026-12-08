import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.neighbors import NearestNeighbors
from sklearn.preprocessing import StandardScaler


def split_and_scale(X, y, test_size=0.2, seed=42):
    counts = np.unique(y, return_counts=True)[1]
    stratify = y if len(counts) > 1 and counts.min() >= 2 else None
    train_raw, test_raw, _, test_y = train_test_split(
        X, y, test_size=test_size, stratify=stratify, random_state=seed
    )
    scaler = StandardScaler().fit(train_raw)
    return scaler.transform(train_raw), scaler.transform(test_raw), test_y


def check(X, y, threshold=0.05, test_size=0.2, seed=42):
    """Report test rows that have a near duplicate in the training split."""
    X = np.asarray(X, dtype=float)
    if X.ndim == 1:
        X = X.reshape(-1, 1)
    y = np.asarray(y)

    if len(X) != len(y):
        raise ValueError("X and y must have the same length")
    if len(X) < 10:
        raise ValueError("Need at least 10 samples")
    if threshold < 0:
        raise ValueError("threshold must be >= 0")
    if not 0 < test_size < 1:
        raise ValueError("test_size must be between 0 and 1")

    train_x, test_x, test_y = split_and_scale(X, y, test_size, seed)

    neighbors = NearestNeighbors(n_neighbors=1).fit(train_x)
    distances, indices = neighbors.kneighbors(test_x)
    leaked = distances[:, 0] <= threshold
    leaked_rows = np.flatnonzero(leaked)

    matches = [
        {
            "test_row": int(row),
            "train_row": int(indices[row, 0]),
            "distance": float(distances[row, 0]),
            "label": str(test_y[row]),
        }
        for row in leaked_rows[:10]
    ]

    return {
        "train_size": len(train_x),
        "test_size": len(test_x),
        "leaked": int(leaked.sum()),
        "ratio": float(leaked.mean()),
        "threshold": threshold,
        "verdict": "LEAK" if leaked.any() else "CLEAN",
        "examples": [m["test_row"] for m in matches],
        "leaked_labels": [m["label"] for m in matches],
        "matches": matches,
    }
