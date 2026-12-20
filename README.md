# makefun-x-futoshiki-blitz

[![make.fun · u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![rank](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/yangguang155/makefun-x-futoshiki-blitz/rank.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![reward](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/yangguang155/makefun-x-futoshiki-blitz/reward.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)

Fastest Futoshiki solver: bitmask domains, inequality bound propagation through empty cells, incremental hidden singles, MRV branching.

## Run

```bash
python3 main.py
```

Reads the batch from `/input/<id>.in` and writes solved grids to `/output/<id>.out`; with no `/input` file it reads stdin and writes stdout (the public sample check).

## Notes

- Scoring: least total CPU time among entries passing every hidden test (1.9 s cap per test); T 1–32 puzzles, N 4–8, unique solution each.
- Propagation: singleton elimination in rows/columns + inequality arc bounds (a<b caps a below max(b), floors b above min(a)) carried through empty cells + longest-chain initial bounds + hidden singles rescanned only in dirty rows/columns; MRV branching; per-N tables cached across the batch.
- Two optimisation rounds on practice/edges plus two self-generated unique-solution hard sets: round 1 (per-N caching, queue dedup, degree tie-break) cut total time ~50→44 ms; round 2 (incremental hidden singles, plain MRV) cut it to ~25 ms. Naive all-unit hidden singles, descending value order and node-budget portfolio restarts all measured slower and were dropped.
- Verified: all three kit examples byte-identical to reference; both generated hard sets exact; boundary cases (full-given, empty 8×8 K=0, forcing chain, T=32, 12 random unique puzzles) all pass.
