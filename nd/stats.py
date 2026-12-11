"""Uncertainty helpers used by training and analysis.

wilson_ci(k, n)            : Wilson score interval for a binomial proportion (test-sampling uncertainty of accuracy)
auc_delong(scores, labels) : AUC with DeLong et al. (1988) standard error, rank-based O(n log n) implementation
                             (test-sampling uncertainty of AUC for one fixed trained model)
seed_summary(values)       : mean, sample SD and t-based 95% interval across independent training runs
"""
import math
import numpy as np
from scipy import stats as _st


def wilson_ci(k, n, z=1.959963984540054):
    p = k / n
    den = 1 + z * z / n
    centre = (p + z * z / (2 * n)) / den
    half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return centre - half, centre + half


def auc_delong(scores, labels, z=1.959963984540054):
    scores = np.asarray(scores, dtype=np.float64); labels = np.asarray(labels).astype(bool)
    pos, neg = scores[labels], scores[~labels]
    n1, n0 = len(pos), len(neg)
    r_all = _st.rankdata(np.concatenate([pos, neg]))           # average ranks handle ties
    r_pos = _st.rankdata(pos); r_neg = _st.rankdata(neg)
    v10 = (r_all[:n1] - r_pos) / n0                            # placement of each positive among negatives
    v01 = 1.0 - (r_all[n1:] - r_neg) / n1                      # placement of each negative among positives
    auc = float(v10.mean())
    var = v10.var(ddof=1) / n1 + v01.var(ddof=1) / n0
    se = math.sqrt(var)
    return dict(auc=auc, se=se, ci95=(auc - z * se, auc + z * se), n_pos=int(n1), n_neg=int(n0))


def seed_summary(values, conf=0.95):
    v = np.asarray(values, dtype=np.float64); n = len(v)
    if n < 2:
        return dict(n=n, mean=float(v.mean()) if n else None, sd=None, ci=None)
    m, sd = float(v.mean()), float(v.std(ddof=1))
    h = _st.t.ppf(0.5 + conf / 2, n - 1) * sd / math.sqrt(n)
    return dict(n=n, mean=m, sd=sd, ci=(m - h, m + h), min=float(v.min()), max=float(v.max()))
