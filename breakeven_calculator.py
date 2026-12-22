"""Break-even storage time for compressed quantum memory (4 qubits, simulated noise). Needs only Python.

    python breakeven_calculator.py tfim --t2 130 --p 0.005 --r 0.01 --c 0.2 --zz 1000
    python breakeven_calculator.py --test

State types: ghz w tfim mfim cluster xxzq dickesup iceberg. See README.md.
"""
import argparse, csv, json, math, os

HERE = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(HERE, "constants.json")) as file:
    ROWS = json.load(file)
RANGE = dict(t2=(40, 500), p=(0.001, 0.015), r=(0, 0.03), c=(0, 0.5), zz=(0, 3000))


def breakeven(state, t2, p, r, c, zz):
    """t2 in microseconds, zz in Hz; returns microseconds."""
    f, best = zz * t2 / 1e6, math.inf
    for e, G, R, H, a0, a1, a2, a3, b0, b1, b2, b3, b4, b5, a4, w in ROWS[state]:
        L = e + G * p + R * r + H / t2
        A = a0 + a1 * c + a2 * f + a3 * L + a4 * f * f
        B, Q = b0 + b1 * c + b3 * L, (b2 + b4 * L + b5 * c) * f * f
        x = 2 * L / (A + math.sqrt(max(A * A + 4 * (B + Q) * L, 0.03876)))
        for _ in range(2 if w and f else 0):
            s = math.sin(w * f * x) / (w * f * x)
            x = 2 * L / (A + math.sqrt(max(A * A + 4 * (B + Q * s * s) * L, 0.03876)))
        best = min(best, x * t2)
    return best


def test():
    """Every covered blind test case must be within 5% of the simulated true time."""
    misses = []
    with open(os.path.join(HERE, "blind_test.csv"), newline="") as file:
        for q in csv.DictReader(file):
            if q["state"] not in ROWS:
                continue
            tau = breakeven(q["state"], *(float(q[k]) for k in ("t2_us", "p", "r", "c", "zz_hz")))
            assert abs(tau - float(q["formula_us"])) < 0.001, q
            misses.append(abs(tau / float(q["true_us"]) - 1))
    print(f"{sum(m < 0.05 for m in misses)} of {len(misses)} within 5%, worst {100 * max(misses):.1f}%")
    assert len(misses) == 20 and max(misses) < 0.05


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("state", nargs="?", choices=sorted(ROWS))
    a.add_argument("--test", action="store_true")
    for k, d in dict(t2=130, p=0.005, r=0.01, c=0.2, zz=1000).items():
        a.add_argument("--" + k, type=float, default=d, help=f"{RANGE[k][0]} to {RANGE[k][1]}, default {d}")
    o = a.parse_args()
    if o.test:
        test()
    elif not o.state:
        a.error("give a state type")
    else:
        q = {k: getattr(o, k) for k in RANGE}
        for k, (lo, hi) in RANGE.items():
            if not lo <= q[k] <= hi:
                a.error(f"{k} = {q[k]} is outside the tested range {lo} to {hi}")
        print(f"compression wins after about {breakeven(o.state, **q):.2f} microseconds")
