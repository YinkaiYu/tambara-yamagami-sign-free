"""Fixed-aspect Binder fits and a correlated propagation into the order exponent."""

import json

import numpy as np
from scipy.optimize import curve_fit

from .large import WORK, RESULTS, FIELDS, statistics

OMEGA = 0.83
OBS = ["U4_a0", "m2_a0", "U4"]
SIZES = np.array([6, 8, 12, 16])
HS = np.array([0.104, 0.1045, 0.105, 0.1055, 0.106])


def summary(raw, L, h, group):
    raw = raw.reshape(-1, group, raw.shape[-1]).mean(axis=1)
    n = len(raw)
    av = raw.mean(axis=0)
    obs = [FIELDS.index(k) for k in OBS]
    rep = statistics((n * av - raw) / (n - 1), L, 2 * L, h)[:, obs]
    return statistics(av, L, 2 * L, h)[obs], np.cov(rep.T, ddof=0) * (n - 1)


def fit(h, l, y, se, corr=True):
    def model(point, hc, v, intercept, slope, quadratic, *b):
        H, L = point
        x = 100 * (H - hc) * (L / 12) ** (1 / v)
        return (
            intercept
            + slope * x
            + quadratic * x * x
            + (b[0] * (L / 12) ** -OMEGA if corr else 0)
        )

    start = [0.105, 0.63, 0.36, 0.6, 0] + ([0] if corr else [])
    par, cov = curve_fit(
        model, (h, l), y, sigma=se, absolute_sigma=True, p0=start, maxfev=3000
    )
    residual = (model((h, l), *par) - y) / se
    return par, np.sqrt(cov.diagonal()), float(residual @ residual)


def features(arr, err, h, l):
    U, m, _ = arr.T
    par, _, _ = fit(h, l, U, err[:, 0])
    hc, nu = par[:2]
    lines = []
    at = []
    for L in SIZES:
        i = l == L
        # Quadratic interpolation of both observables at each size.
        lines.append(np.polyfit(1000 * (h[i] - 0.105), U[i], 2, w=1 / err[i, 0]))
        mag = np.polyfit(1000 * (h[i] - 0.105), m[i], 2, w=1 / err[i, 1])
        at.append(np.polyval(mag, 1000 * (hc - 0.105)))
    crossings = []
    for a, b in zip(lines, lines[1:]):
        roots = np.roots(a - b)
        real = [v.real for v in roots if abs(v.imag) < 1e-9]
        crossings.append(0.105 + min(real, key=abs) / 1000 if real else np.nan)
    logL = np.log(SIZES / 12)
    ratio = -np.polyfit(logL, np.log(at), 1)[0] / 2
    ratio_large = -np.polyfit(logL[1:], np.log(at[1:]), 1)[0] / 2
    # Linear correction in log m^2, reported as a sensitivity test.
    coef = np.linalg.lstsq(
        np.column_stack([np.ones(4), logL, (SIZES / 12) ** -OMEGA]),
        np.log(at),
        rcond=None,
    )[0]
    return np.array([hc, nu, ratio, ratio_large, -coef[1] / 2, *crossings])


def main():
    target = RESULTS / "scaling_analysis.json"
    inputs = (
        json.loads(target.read_text()).get("fit_inputs", {}) if target.exists() else {}
    )
    arr = []
    cov = []
    ratios = []
    Ls = []
    hs = []
    for L in SIZES:
        for h in HS:
            bin_file = WORK / ("scaling_bins_%d_%d_%.4f.npz" % (L, 2 * L, h))
            key = f"{L}/{h:.4f}"
            if bin_file.exists():
                raw = np.load(bin_file)["bins"]
                y, c = summary(raw, L, h, 4)
                _, short = summary(raw, L, h, 1)
                ratio = np.sqrt(c.diagonal() / short.diagonal())
                inputs[key] = dict(
                    mean=y.tolist(), cov=c.tolist(), reblocking_ratio=ratio.tolist()
                )
            else:
                rec = inputs[key]
                y, c, ratio = map(
                    np.array, (rec["mean"], rec["cov"], rec["reblocking_ratio"])
                )
            arr.append(y)
            cov.append(c)
            Ls.append(L)
            hs.append(h)
            ratios.append(ratio)
    arr, cov, l, h = map(np.array, (arr, cov, Ls, hs))
    err = np.sqrt(np.diagonal(cov, axis1=1, axis2=2))
    center = features(arr, err, h, l)
    rng = np.random.default_rng(np.random.SeedSequence([20261206, 9]))
    reps = []
    for k in range(500):
        sample = np.array(
            [rng.multivariate_normal(mean, c) for mean, c in zip(arr, cov)]
        )
        reps.append(features(sample, err, h, l))
    reps = np.array(reps)
    names = [
        "hc",
        "nu",
        "beta_over_nu",
        "beta_over_nu_L_ge_8",
        "beta_over_nu_corrected",
        "cross_6_8",
        "cross_8_12",
        "cross_12_16",
    ]
    out = {
        k: dict(
            value=v,
            se=np.nanstd(reps[:, i], ddof=1),
            bootstrap_valid=int(np.isfinite(reps[:, i]).sum()),
        )
        for i, (k, v) in enumerate(zip(names, center))
    }
    out["binder_fits"] = []
    for ob in [0, 2]:
        for minL, corr in [(6, True), (6, False), (8, False), (8, True)]:
            i = l >= minL
            p, e, chi2 = fit(h[i], l[i], arr[i, ob], err[i, ob], corr)
            out["binder_fits"].append(
                dict(
                    observable=OBS[ob],
                    min_L=minL,
                    correction=corr,
                    hc=p[0],
                    hc_se=e[0],
                    nu=p[1],
                    nu_se=e[1],
                    chi2=chi2,
                    dof=int(sum(i) - len(p)),
                )
            )
    out["binning_512_over_128_se_range"] = np.array(
        [np.min(ratios, axis=0), np.max(ratios, axis=0)]
    ).tolist()
    out["fit_input_order"] = OBS
    out["fit_inputs"] = inputs
    target.write_text(json.dumps(out, indent=2) + "\n")
    print(json.dumps({k: out[k] for k in names}, indent=2))


if __name__ == "__main__":
    main()
