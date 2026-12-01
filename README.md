[![make.fun](https://make.fun/badge/tiny-checkers-01-run-20261201.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201)
[![rank](https://make.fun/badge/tiny-checkers-01-run-20261201/vansouthrace/tiny-checkers-engine/rank.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201)
[![reward](https://make.fun/badge/tiny-checkers-01-run-20261201/vansouthrace/tiny-checkers-engine/reward.svg)](https://make.fun/bounty/tiny-checkers-01-run-20261201)

# Tiny Checkers Engine

A 4 KB checkers engine in pure Python (stdlib only) for [tiny-checkers-01-run-20261201](https://make.fun/bounty/tiny-checkers-01-run-20261201): alpha-beta search with a transposition table, killer/history move ordering, capture-only quiescence and iterative deepening under a fixed node budget, playing English draughts against the house ladder through the make.fun env.

## Files

- `main.py` — the whole engine (under 4,096 bytes); run as `python3 -P -s main.py` with `MAKEFUN_ENV_URL` set.
- `LICENSE` — MIT.

## How it plays

Iterative-deepening negamax to a fixed node budget per move (never a clock, so replays match), material + piece-square evaluation, compulsory captures with full multi-jump generation, crowning ends the move. The node budget scales down as games get long, so a 24-game trial stays inside its 360 s clock.
