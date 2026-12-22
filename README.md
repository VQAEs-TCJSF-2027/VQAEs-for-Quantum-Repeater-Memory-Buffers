# Break-even calculator for compressed quantum memory

Quantum states fade while they wait in memory. One way to protect them is to squeeze the state into fewer qubits, store
those, and rebuild it later. Squeezing has a cost, because the extra gates add errors. So it only pays off after a certain
wait, the **break-even time**.

This calculator estimates that time from five numbers about the chip. It needs only Python 3, with nothing to install.

**All results here come from simulation. Nothing has been tested on a real quantum chip.**

## Use it

    python breakeven_calculator.py tfim --t2 130 --p 0.005 --r 0.01 --c 0.2 --zz 1000

This prints `compression wins after about 5.14 microseconds`.

| Option | Meaning | Tested range |
|---|---|---|
| `--t2` | How long a qubit keeps its phase, in microseconds | 40 to 500 |
| `--p` | Two-qubit gate error | 0.001 to 0.015 |
| `--r` | Reset error | 0 to 0.03 |
| `--c` | Share of dephasing that hits all qubits together | 0 to 0.5 |
| `--zz` | ZZ crosstalk between neighbors, in Hz | 0 to 3000 |

The calculator refuses values outside these ranges.

| State type | Meaning | Qubits stored, out of 4 |
|---|---|---|
| `ghz` | GHZ-like | 1 |
| `w` | W with random phases | 2 |
| `tfim` | Transverse-field Ising ground states | 2 |
| `mfim` | Mixed-field Ising ground states | 2 |
| `cluster` | Linear cluster with one random phase | 2 |
| `xxzq` | XXZ quench | 2 |
| `dickesup` | Superposition of two Dicke states | 1 |
| `iceberg` | Iceberg code states | 2 |

## The formula

    tau = T2 * min over rows of  2L / (A + sqrt(A^2 + 4BL))

    f = ZZ * T2 / 1,000,000
    L = e + G p + R r + H / T2
    A = 1 + a1 c + a2 f + a3 L
    B = b0 + b1 c + b3 L + (b2 + b4 L) f^2

If the value under the square root is below 0.03876, use 0.03876. W states use a few extra terms, shown in the code. Each
row in `constants.json` lists e, G, R, H, a0, a1, a2, a3, b0, b1, b2, b3, b4, b5, a4, w. a0 is always 1.

## Accuracy

| Test | Compared with | Within 5% | Median error | Worst error |
|---|---|---|---|---|
| Blind test, 4 state types | Simulated true times | 20 of 20 | 0.4% | 2.1% |
| New chip settings, 8 state types | Our machine learning method | 216 of 216 | 0.4% | 4.7% |

`python breakeven_calculator.py --test` repeats the first row using `blind_test.csv`. The data for the second row is not
included.

`blind_test.csv` has all 22 blind cases. The `ml_us` column is our machine learning method, whose predictions were saved
before the true times were computed. It missed both random-state cases, `haar` and `shallow2`. The formula does not cover
those states. The formula was locked before it was scored, but after the true times existed.

## Limits

- It covers four qubits and the eight state types above.
- The true times, the machine learning method and the formula all use the same noise simulator. Agreement between them does
  not show that the simulator matches real hardware.
- The blind test covers only `cluster`, `xxzq`, `dickesup` and `iceberg`.
- Break-even means compression beats storing every qubit. It does not mean the stored state is still good. For some `tfim`
  settings, neither option is a good memory.
- 20 of 20 does not prove the formula is always within 5%.

The constants were fitted to the output of our machine learning method. That method, its code and the simulator are not
included here.

## Authors

Vedant Daga and Arnav Chouhan

## License

Free for non-commercial use with credit to Vedant Daga and Arnav Chouhan, under the
[PolyForm Noncommercial License 1.0.0](https://polyformproject.org/licenses/noncommercial/1.0.0).
