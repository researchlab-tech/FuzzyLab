"""Modelul matematic din referat (cap. 2–3 și anexa A.1).

Intrarea și tensiunile sunt exprimate numeric în volți; curenții în µA.
Nu este un model SPICE, nu conține macromodele electronice sau măsurători.
"""
from dataclasses import dataclass
import numpy as np

TERMS = ("MIC", "MEDIU", "MARE")
V_REF = 1.0
I_N = 100.0  # µA
R_I = 10000.0  # ohm
GRID = np.linspace(0.0, 2.0, 2001)
TABLE_GRID = np.linspace(0.0, 2.0, 9)


def clip(z):
    return np.clip(z, 0.0, 1.0)


def ideal(x):
    """Gradele nominale: [1−u, u−v, v], pentru x în [0,2] V."""
    x = np.atleast_1d(np.asarray(x, dtype=float))
    if not np.all(np.isfinite(x)) or np.any((x < 0) | (x > 2)):
        raise ValueError("Intrarea trebuie să fie în intervalul 0–2 V.")
    u, v = clip(x), clip(x - 1.0)
    return np.array([1.0 - u, u - v, v])


def model(x, g, o, h, e, r, vr=1.0):
    """Model comportamental cu erori, implementat identic cu anexa A.1.

    g: câștigurile celor două rampe; o: offseturile rampelor [V];
    h: câștigurile celor trei ieșiri; e: offseturile ieșirilor [V];
    r: erorile relative ale rezistențelor; vr: referința [V].
    """
    x = np.atleast_1d(np.asarray(x, dtype=float))
    g, o, h, e, r = (np.asarray(a, dtype=float) for a in (g, o, h, e, r))
    if not np.all(np.isfinite(x)) or np.any((x < 0) | (x > 2)):
        raise ValueError("Intrarea trebuie să fie în intervalul 0–2 V.")
    if any(a.shape != (n,) or not np.all(np.isfinite(a))
           for a, n in zip((g, o, h, e, r), (2, 2, 3, 3, 3))):
        raise ValueError("Vectori de parametri nevalizi.")
    if not np.isfinite(vr) or vr <= 0 or np.any(r <= -1) or np.any(g <= 0) or np.any(h <= 0):
        raise ValueError("Referința, câștigurile și rezistențele trebuie să fie pozitive.")
    u = np.clip(g[0] * x + o[0], 0, vr)
    v = np.clip(g[1] * (x - vr) + o[1], 0, vr)
    base = np.array([vr - u, u - v, v])
    out = clip(h[:, None] * base + e[:, None])
    current = 100.0 * out / (1.0 + r[:, None])
    return out, current


@dataclass(frozen=True)
class Parameters:
    ramp_gain_pct: tuple[float, float] = (0.0, 0.0)
    ramp_offset_mv: tuple[float, float] = (0.0, 0.0)
    output_gain_pct: tuple[float, float, float] = (0.0, 0.0, 0.0)
    output_offset_mv: tuple[float, float, float] = (0.0, 0.0, 0.0)
    resistance_pct: tuple[float, float, float] = (0.0, 0.0, 0.0)
    reference_mv: float = 0.0

    def evaluate(self, x):
        return model(x, 1 + np.asarray(self.ramp_gain_pct) / 100,
                     np.asarray(self.ramp_offset_mv) / 1000,
                     1 + np.asarray(self.output_gain_pct) / 100,
                     np.asarray(self.output_offset_mv) / 1000,
                     np.asarray(self.resistance_pct) / 100,
                     1 + self.reference_mv / 1000)


@dataclass(frozen=True)
class Tolerances:
    gain_pct: float = 0.2
    offset_mv: float = 1.0
    reference_mv: float = 1.0
    resistance_pct: float = 0.1


def errors(x, voltage, current):
    """Maximele absolute pe întregul baleiaj: mV, mV, µA."""
    return np.array([
        1000.0 * np.max(np.abs(voltage - ideal(x))),
        1000.0 * np.max(np.abs(voltage.sum(axis=0) - 1.0)),
        np.max(np.abs(current.sum(axis=0) - I_N)),
    ])


def experiment(n=1000, seed=42, tol=Tolerances(), x=GRID):
    """Eșantionare uniformă independentă, în aceeași ordine ca în referat.

    Rezultat: tabel N×3 cu eroarea max. a unui canal [mV], abaterea max.
    a sumei tensiunilor [mV] și abaterea max. a sumei curenților [µA].
    """
    if not isinstance(n, (int, np.integer)) or n <= 0 or n > 10000:
        raise ValueError("Numărul de realizări trebuie să fie 1–10000.")
    if not isinstance(seed, (int, np.integer)) or seed < 0:
        raise ValueError("Seed trebuie să fie un întreg nenegativ.")
    values = (tol.gain_pct, tol.offset_mv, tol.reference_mv, tol.resistance_pct)
    if not all(np.isfinite(values)) or not all(v >= 0 for v in values):
        raise ValueError("Toleranțele trebuie să fie finite și nenegative.")
    if tol.gain_pct >= 100 or tol.resistance_pct >= 100 or tol.reference_mv >= 1000:
        raise ValueError("Limitele toleranțelor depășesc domeniul fizic al modelului.")
    x = np.atleast_1d(np.asarray(x, dtype=float))
    ref = ideal(x)
    rng = np.random.default_rng(seed)
    result = np.empty((n, 3))
    G, O, R, VR = tol.gain_pct / 100, tol.offset_mv / 1000, tol.resistance_pct / 100, tol.reference_mv / 1000
    for j in range(n):
        g = 1 + rng.uniform(-G, G, 2)
        o = rng.uniform(-O, O, 2)
        h = 1 + rng.uniform(-G, G, 3)
        e = rng.uniform(-O, O, 3)
        r = rng.uniform(-R, R, 3)
        vr = 1 + rng.uniform(-VR, VR)
        out, i = model(x, g, o, h, e, r, vr)
        result[j] = (1000 * np.max(np.abs(out - ref)),
                     1000 * np.max(np.abs(out.sum(axis=0) - 1)),
                     np.max(np.abs(i.sum(axis=0) - I_N)))
    return result


def summarize(results):
    return np.percentile(results, [50, 95, 100], axis=0).T


def nominal_checks():
    """Verificări numerice ale cerințelor profesorului, 2.001 puncte."""
    v = ideal(GRID)
    voltage, current = Parameters().evaluate(GRID)
    endpoints = ideal([0, 1, 2])
    crossings = ideal([0.5, 1.5])
    width_values = ideal([0.1, 0.9, 1.1, 1.9])
    eps = 1e-12
    return [
        ("Domeniul gradelor de apartenență", "0 ≤ μ ≤ 1", f"[{v.min():.3f}, {v.max():.3f}]", bool(np.all((v >= 0) & (v <= 1)))),
        ("Maxime MIC, MEDIU, MARE", "x = 0; 1; 2 V", "0; 1; 2 V", bool(np.allclose(endpoints, np.eye(3), atol=eps, rtol=0))),
        ("Intersecția MIC–MEDIU", "x = 0,5 V; μ = 0,5", f"μ = {crossings[0,0]:.3f}; {crossings[1,0]:.3f}", bool(np.allclose(crossings[:,0], [0.5, 0.5, 0], atol=eps, rtol=0))),
        ("Intersecția MEDIU–MARE", "x = 1,5 V; μ = 0,5", f"μ = {crossings[1,1]:.3f}; {crossings[2,1]:.3f}", bool(np.allclose(crossings[:,1], [0, 0.5, 0.5], atol=eps, rtol=0))),
        ("Lățimea tranziției", "Δx = 0,8 V", "0,8 V (0,1–0,9 și 1,1–1,9 V)", bool(np.allclose(width_values[[0,0,2,2], range(4)], [.9,.1,.1,.9], atol=eps, rtol=0) and np.allclose(width_values[1,:], [.1,.9,.9,.1], atol=eps, rtol=0))),
        ("Normalizarea", "Σμ = 1", f"Eroare max. {np.max(np.abs(v.sum(axis=0)-1)):.2e}", bool(np.max(np.abs(v.sum(axis=0)-1)) < eps)),
        ("Tensiuni nominale", "0–1 V, ΣV = 1 V", f"Eroare max. {np.max(np.abs(voltage.sum(axis=0)-1)):.2e} V", bool(np.allclose(voltage, v, atol=eps, rtol=0) and np.allclose(voltage.sum(axis=0),1,atol=eps,rtol=0))),
        ("Curent total", "ΣI = 100 µA", f"Eroare max. {np.max(np.abs(current.sum(axis=0)-100)):.2e} µA", bool(np.allclose(current.sum(axis=0),100,atol=eps,rtol=0))),
    ]
