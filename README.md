# set-cover-blitz

Exact minimum set cover solver for make.fun bounty `u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499`.

## Build / run

The grader runs `python3 -P -s main.py` (Python 3.13, standard library only, no network).
It reads one batch from `/input/<id>.in` and writes answers to `/output/<id>.out`:
one line per instance — the fewest subsets that cover the universe, or `-1` when no cover exists.

Locally:

    python3.13 -P -s main.py

with `MAKEFUN_INPUT_DIR` and `MAKEFUN_OUTPUT_DIR` pointing at the case folders.

## Badges

[![make.fun · u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499](https://make.fun/badge/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499.svg)](https://make.fun/bounty/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499)
[![rank](https://make.fun/badge/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499/hushmonkey/makefun-u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499/rank.svg)](https://make.fun/bounty/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499)
[![reward](https://make.fun/badge/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499/hushmonkey/makefun-u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499/reward.svg)](https://make.fun/bounty/u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-set-cover-blitz-minimum-subsets-in-least-bce0e499)

## Method

Bitmask branch-and-bound over the universe (<= 40 elements): forced moves (an element in exactly one subset), dominance pruning (a subset covered by another is never needed), a greedy upper bound, a coverage lower bound, and depth-first search for the exact minimum with memoized failures.
