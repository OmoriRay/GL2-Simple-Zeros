# GL2-Simple-Zeros v4.0.0

**Simple critical zeros in holomorphic families and multiplicity bounds for individual GL(2) L-functions**

omoriray | 2026-12-29

[Public preprint](paper/main.pdf) | [Submission copy](paper/tlms-submission.pdf) | [Source](paper/main.tex)

## Distribution among forms

Choose one normalized newform uniformly, counting conjugate embeddings
separately. Write p_f for its fraction of simple critical zeros among
all nontrivial zeros up to absolute height T, counted with multiplicity.
Theorem D gives the following **strict asymptotic lower bounds**.

| Family | Height | Individual threshold | Fraction exceeding it |
| --- | --- | ---: | ---: |
| Level one, even weights in [K,2K] | K^omega, 0 < omega <= 1 | 3.1% | >50.007% |
| Each squarefree level, fixed even weight | N^(1/20) | 10% | >36.279% |
| Each squarefree level, fixed even weight | (log N)^A, A > 14 | 3.1% | >50.007% |

For each admissible detector the equal-weight limsup of the mean of
exp(-r p_f) is at most D. For 0 <= t < 1 the lower limiting fraction
with p_f > t is at least (exp(-rt)-D)/(exp(-rt)-exp(-r)).
The Weight and Level profiles each use eight coefficients.
These bounds do not identify any particular form.

## Unconditional family bounds

At each squarefree level N tending to infinity, take all newforms of fixed
even weight and trivial character. The lower proportion of simple critical
zeros is the liminf of the sum of counts divided by the sum of all zero
counts, including multiplicity. All heights and lengths use fixed exponents.

| Height | Strict lower bound | Profile | Lambda |
| --- | ---: | --- | ---: |
| (log N)^A, A > 14 | 36.0148444623679% | Eleven | 0.499999999999999999 |
| N^(1/20) | 30.8666967600% | Summit | 0.4318181818181 |
| N^0.2535 | 12.3722362039% | Orbit | 0.2476775049767 |
| N^0.25374 | 12.3521685819% | Lunar | 0.2475190383951 |
| N^0.4068 | 0.022164% | Square | 0.1635 |
| N^0.40722 | 0.00094702% | Ridge | 0.1633506754803 |
| N^omega for fixed 0 < omega <= 10^-10 | 36.014844451765% | Eleven | 0.49999999985 |

At polylogarithmic height, including A = 40, the divisor cutoff is
X^(1/4) and the unequal-frequency error is O((log C)^14/T).
This proof gives no decay at A = 14. The equal-weight transfer uses
a separate symmetric-square approximation independent of T.
There is no explicit starting level.
Weight two gives no assertion about coincident zeros in the product for J_0(N).

At power heights the shifted harmonic moment covers rho = (1+2*omega)*(1/2+lambda)
< 1+omega/2 for 0 < omega < 1/2. The proof keeps both logarithmic phases
after Poisson summation, handles the exceptional moduli by Ramanujan sums
and controls the large divisors by reconstruction and a spectral mean square.
Positive finite insertions transfer the bounded zero count to equal weights.

For the specified inverse and linear detector, the single-piece threshold
satisfies 0.32704812 < theta_* < 0.32704814 with theta = 2*lambda.
The supremum of admissible positive single-piece height exponents lies
between 0.4068 and 0.40684. Throughout 0.40684 <= omega <= 0.40723214,
Ridge gives kappa > 10^-9 + 0.78*(0.40723214 - omega) in units of one,
with lambda = 0.1633451444963 + 0.4556*(0.40723214 - omega).

At level one, summing over all even weights in [K,2K] at height K^omega
for fixed 0 < omega <= 1 gives over **36.0148444623679%** with the
139-coefficient Eleven profile. The single-piece guarantee has supremum
at most 35.62685747%. The eight-coefficient
**Two** profile already gives a strict 36.014175% (about 36.0142%).
It captures about 99.83% of the gain from the single-piece supremum
to Eleven. Both profiles also apply at the polylogarithmic heights above.

## One form under GRH

For a fixed primitive holomorphic cusp form under GRH, more than
**41.916501049%** of the zero mass has multiplicity at most two.
The half-window single-kernel guarantee is at most 41.949111945%.
The relaxed and bandlimited thresholds satisfy

```text
0.54842 <= Delta_A < 0.5486398323 < 0.5501939647 < Delta_B < 0.5501939648.
```

The simple-zero bound above 0.4070695789% also requires PC(0.55).
An unconditional positive proportion for an individual form remains open.

## Reproduce

From the repository root with Python 3.13, Node.js 22 or later and Tectonic 0.17.0 run

```sh
python -B scripts/verify_certificates.py
python scripts/verify_certificates.py --check-tex
tectonic --keep-logs paper/main.tex
tectonic --keep-logs paper/tlms-submission.tex
node .github/check.mjs
```

The verifier uses standard-library integer and rational arithmetic.
It checks strict margins, series tails, Bernstein covers, Fourier signs,
periodic dual bounds and finite examples of the trace arithmetic. It also
recomputes the short profiles by integrating ordered pairs independently
and requires all 18 mutations to fail at their intended checks.
The Node check compares the two sources byte for byte, all printed coefficient arrays,
the level and weight witnesses, references, ASCII, metadata and available logs.
The paper supplies the analytic proofs. Neither check verifies those proofs.

## Methodology and AI assistance disclosure

omoriray is the sole responsible author. OpenAI and Gemini assisted with
mathematical research, drafting, internal adversarial auditing and
computational verification. Numerical searches supplied candidates.
The exact checks use only the printed rational data and comparison rules.
