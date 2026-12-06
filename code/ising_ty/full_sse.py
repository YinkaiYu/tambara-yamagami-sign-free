"""Independent sign-free SSE histories via Poisson proposals and exact rejection."""

import numpy as np
from .thermal import sum_selected


def full_sampler(
    space,
    fibers,
    wtrace,
    beta,
    h,
    K,
    seed,
    bins=128,
    bin_size=4096,
    return_bins=False,
    J=1.0,
):
    # Each proposal begins in a specific syndrome, active set and grade.
    rng = np.random.default_rng(seed)
    keys = np.array(list(fibers))
    q, mask, x = keys.T
    m = np.array(list(fibers.values()))
    bitcount = np.array([i.bit_count() for i in range(1 << space.edges)])
    qcount, d = bitcount[q], bitcount[mask]
    z = space.edges - 2 * bitcount
    couplings = np.broadcast_to(J, (space.np,))
    if beta <= 0 or np.any(couplings <= 0) or bins < 2 or bin_size < 1:
        raise ValueError(
            "Require beta>0, positive face couplings and at least two bins"
        )
    vertex = sum_selected(q, K, 2 * space.np)
    strength = sum_selected(mask, couplings, space.np)
    cumulative = np.cumsum(
        ((np.arange(1 << space.np)[:, None] >> np.arange(space.np)) & 1) * couplings,
        axis=1,
    )
    vmax = np.tile(z, (1 << space.np, 1))
    active = np.zeros((1 << space.np, space.np), int)
    for active_mask in range(1 << space.np):
        faces = [i for i in range(space.np) if active_mask >> i & 1]
        for i, p in enumerate(faces):
            active[active_mask, i] = p
            vmax[active_mask] = (np.maximum if h >= 0 else np.minimum)(
                vmax[active_mask], vmax[active_mask, np.arange(len(z)) ^ space.flip[p]]
            )
    upper = vmax[mask, x]
    exponent = beta * (vertex + strength + h * upper)
    wt = m * np.exp(exponent - exponent.max())
    cdf = np.cumsum(wt)
    cdf /= cdf[-1]
    relative_W = np.ones_like(wt)
    for i in np.flatnonzero(d == space.np):
        relative_W[i] = wtrace[x[i]] / m[i]
    flip = np.asarray(space.flip)
    samples = []
    accepted = proposed = 0
    total = bins * bin_size
    while accepted < total:
        size = min(65536, max(4096, 2 * (total - accepted)))
        proposed += size
        ii = np.searchsorted(cdf, rng.random(size))
        counts = rng.poisson(beta * strength[ii] / 2)
        output = np.zeros((size, 7))
        keep = np.zeros(size, bool)
        for k in np.unique(counts):
            indices = np.flatnonzero(counts == k)
            i = ii[indices]
            grade = x[i].copy()
            odd = np.zeros(len(i), int)
            if k:
                ts = np.sort(rng.random((len(i), k)), axis=1)
            inverse_couplings = np.zeros(len(i))
            prev = 0.0
            ave = np.zeros(len(i))
            for step in range(k):
                time = ts[:, step]
                ave += (time - prev) * z[grade]
                u = rng.random(len(i))
                if np.all(couplings == couplings[0]):
                    p = active[mask[i], (u * d[i]).astype(int)]
                else:
                    p = np.sum(
                        cumulative[mask[i]] <= (u * strength[i])[:, None], axis=1
                    )
                inverse_couplings += 1 / couplings[p]
                grade ^= flip[p]
                odd ^= 1 << p
                prev = time
            ave += (1 - prev) * z[grade]
            is_all = odd == (1 << space.np) - 1
            prob = (
                (grade == x[i])
                * np.where(is_all, relative_W[i], 1.0)
                * np.exp(beta * h * (ave - upper[i]))
            )
            if prob.min() < 0 or prob.max() > 1 + 1e-12:
                raise ArithmeticError("invalid rejection bound")
            keep[indices] = rng.random(len(i)) < prob
            energy = -vertex[i] - strength[i] / 2 - h * ave - k / beta
            output[indices] = np.column_stack(
                (
                    energy,
                    ave / space.edges,
                    (d[i] / 2 + inverse_couplings / beta) / space.np,
                    beta**2 * energy**2 - k,
                    qcount[i] == 2 * space.np,
                    is_all,
                    np.full(len(i), k),
                )
            )
        sample = output[keep]
        samples.append(sample)
        accepted += len(sample)
    # Arrays retain time order. Discard only the surplus at the end.
    vals = np.concatenate(samples)[:total].reshape(bins, bin_size, 7).mean(axis=1)
    result = summarize_bins(vals, beta)
    result.update(sign=1, acceptance=accepted / proposed, bins=bins, bin_size=bin_size)
    return (result, vals) if return_bins else result


def summarize_bins(vals, beta):
    bins = len(vals)

    def estim(v):
        E, z, B, C, valid, odd, k = v.T
        return np.array([E, z, B, C - beta**2 * E**2, valid, odd, k]).T

    avg = vals.mean(axis=0)
    deletes = estim((bins * avg - vals) / (bins - 1))
    mean = bins * estim(avg) - (bins - 1) * deletes.mean(axis=0)
    se = deletes.std(axis=0) * np.sqrt(bins - 1)
    result = dict(
        zip(("E", "z", "B", "Cv", "p_admissible", "p_all_odd", "n_flip"), mean)
    )
    result.update({k + "_se": v for k, v in zip(list(result), se)})
    return result
