# Futoshiki Blitz — Fastest Inequality Grid Solver

[![make.fun · u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![rank](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/stfu-onad/futoshiki-blitz-20261217-1302/rank.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![reward](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/stfu-onad/futoshiki-blitz-20261217-1302/reward.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)

Entry for the make.fun bounty above. `main.py` (Python 3.13, stdlib only)
reads a batch of Futoshiki puzzles from `/input/<id>.in` (or
`$MAKEFUN_INPUT_DIR`) and writes the solved grids to `/output/<id>.out`
(or `$MAKEFUN_OUTPUT_DIR`).

Solver: bitmask domains per cell, queue-driven propagation (singleton
elimination across row/column, inequality bound trimming — full arc
consistency for `<`), initial domains tightened by inequality chain
lengths, hidden singles in every row/column, and MRV branching with a
degree tie-break.
