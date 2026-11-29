import numpy as np
from scipy import sparse
from scipy.sparse.linalg import spsolve


def als_baseline(y, lam=1e5, p=0.01, n_iter=10):
    """Asymmetric least squares baseline (Eilers & Boelens 2005).

    lam and p were tuned on graphene on SiO2/Si (532 nm); broad fluorescence backgrounds
    need a larger lam.
    """
    n = len(y)
    D = sparse.diags([1, -2, 1], [0, -1, -2], shape=(n, n - 2))
    H = lam * D.dot(D.T)
    w = np.ones(n)
    for _ in range(n_iter):
        W = sparse.spdiags(w, 0, n, n)
        z = spsolve((W + H).tocsc(), w * y)
        w = p * (y > z) + (1 - p) * (y < z)
    return z
