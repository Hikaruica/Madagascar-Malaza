"""Outils communs : kappa de Cohen (IC bootstrap) et intervalle de Wilson."""
import numpy as np

def kappa(a, b):
    a, b = np.asarray(a), np.asarray(b); cats = sorted(set(a) | set(b)); po = np.mean(a == b)
    pe = sum(np.mean(a == c) * np.mean(b == c) for c in cats)
    return (po - pe) / (1 - pe) if pe < 1 else np.nan

def kappa_ic(a, b, n=10000, graine=0):
    rng = np.random.default_rng(graine); a, b = np.asarray(a), np.asarray(b)
    bs = [kappa(a[i], b[i]) for i in rng.integers(0, len(a), (n, len(a)))]
    return kappa(a, b), *np.nanpercentile(bs, [2.5, 97.5])

def wilson(k, n, z=1.96):
    c, h = (k + z * z / 2) / (n + z * z), z * np.sqrt(k * (n - k) / n + z * z / 4) / (n + z * z)
    return c - h, c + h

assert np.allclose(wilson(7, 8), (0.529, 0.978), atol=1e-3) and kappa([1, 0, 1], [1, 0, 1]) == 1
