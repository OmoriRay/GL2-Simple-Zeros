# GL2-Simple-Zeros v1.1.1

**Simple critical zeros in holomorphic families and multiplicity bounds for individual GL(2) L-functions**

omoriray | 2026-12-27

[Public preprint](paper/main.pdf) | [Submission copy](paper/tlms-submission.pdf)

## Results

- At each squarefree level N and fixed even weight, the lower proportion
  of simple critical zeros exceeds 28.211298% at height N^(1/20)
  and 36.014844% at N^omega for sufficiently small fixed omega > 0.
  The Full certificate gives over 36.01484424% at omega = 10^-10
  and applies unchanged for each smaller fixed positive exponent.
  The shifted harmonic moment holds
  uniformly for rho = (1+2*omega)*(1/2+lambda) < 1 in the level range.
  Positive finite insertions transfer the bounded count to equal weights.
- The same eight Square coefficients give over 0.022164% at N^0.2535
  (theta = 0.327) and over 0.0005436% at N^0.25374 (theta = 0.3267).
  Both lengths are below the single-piece threshold in (0.32704812,
  0.32704814). Only the second height excludes every positive single-piece
  guarantee for this linear detector in the admissible range.
- Across level-one even weights in [K,2K], the 67-coefficient witness
  gives over 36.014844462% at height K^omega for fixed 0 < omega <= 1.
  The single-piece linear-detector guarantee is at most 35.62685747%.
- For one primitive holomorphic form under GRH, more than 41.91470%
  of the zero mass has multiplicity at most two. The single-kernel
  half-window ceiling is 41.990749355%. A simple-zero bound above
  0.3893748% also requires PC(0.55). The nonpositive Fourier tail gives
  0.5475 <= Delta_A < 0.54865702, strictly below the bandlimited
  threshold 0.5501939647 < Delta_B < 0.5501939648.

All proportions are lower limits. Family counts sum numerators and
denominators separately over normalized newforms. Weight two does
not give a product statement for J_0(N). The individual unconditional
positive-proportion problem remains open.

## Reproduce

From the repository root with Python 3.13, Node.js 22 and Tectonic 0.17.0 run

```sh
python -B scripts/verify_certificates.py
node .github/check.mjs
tectonic --keep-logs paper/main.tex
tectonic --keep-logs paper/tlms-submission.tex
node .github/check.mjs
```

The standard-library verifier uses integers and rational numbers.
It checks finite comparisons, with additional finite arithmetic examples
for the level trace. Analytic arguments are in the paper. The checker
requires identical editions and sole authorship and checks available
build logs, citations, metadata and ASCII source files. PDF files are
native binaries. Local research notes are outside the release.

## AI assistance disclosure

omoriray is the sole responsible author. OpenAI and Gemini assisted with mathematical research, drafting, internal adversarial auditing and computational verification.
