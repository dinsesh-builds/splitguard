import sys
import time
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from splitguard import check

rng = np.random.default_rng(3)

print("rows,features,seconds")
for rows in (1000, 5000, 10000):
    X = rng.normal(size=(rows, 8))
    y = np.array(["a"] * (rows // 2) + ["b"] * (rows - rows // 2))
    start = time.perf_counter()
    check(X, y)
    elapsed = time.perf_counter() - start
    print("{},{},{:.3f}".format(rows, 8, elapsed))
