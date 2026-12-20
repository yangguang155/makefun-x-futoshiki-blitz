# Session note — Futoshiki Blitz: Fastest Inequality Grid Solver

- Contest: "Futoshiki Blitz: Fastest Inequality Grid Solver"
- Slug: `u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989`
- Repo: `yangguang155/makefun-x-futoshiki-blitz`
- Scoring: least CPU among entries passing all hidden tests; 1.9 s/test cap; main.py reads /input/<id>.in, writes /output/<id>.out.

## Process

Read the kit competition.yaml/rules and examples first. Built a bitmask-domain
solver (singleton elimination + inequality bound arc-consistency through empty
cells + longest-chain bounds + MRV), generated two unique-solution hard sets
(8×8/7×7, sparse givens, adjacent and arbitrary inequality pairs), then ran two
optimisation rounds: (1) per-N table caching, propagation queue dedup, degree
tie-break; (2) incremental hidden singles over dirty units only, which made
plain MRV beat degree tie-break. Rejected after measuring: naive hidden
singles, descending value order, node-budget portfolio restarts. Verified kit
examples, generated sets, and boundary cases before submitting.
