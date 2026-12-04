# AoC26 Day 3 - Daily Leaderboard

Scored after the 23:59 Pacific deadline. Runtime is measured execution time, not submission speed.

| Rank | Player | File | P1 | P2 | Est. complexity | Runtime (ms) | Points |
|---:|---|---|:---:|:---:|---|---:|---:|
| 1 | terabyte-256 | `squarepain.zig` | Y | Y | O(n^3 * ceil(n/w)) | 1.907 | 44.00 |
| 2 | TeamOmegaShin | `koreanricemonkeyday3.cpp` | Y | Y | O(N + kn + k^2) | 2.936 | 39.50 |
| 3 | KimiGets0FPS | `Kimi.cpp` | Y | Y | O(N + k^2) | 4.863 | 36.92 |

Formula for a fully correct submission: **25 completion + up to 10 theoretical + up to 10 runtime = 45 points**.
Theoretical complexity is only an automated estimate unless marked organizer-reviewed.

## Theoretical Complexity Breakdown

| Variable | Definition |
|---|---|
| n | Grid side length |
| N | Total grid cells (N = n²) |
| k | Number of trees |
| w | Bitset processing width |

| Submission | Complexity | Rating | Justification |
|---|---|---:|---|
| squarepain.zig | O(n³ ceil(n/w)) | 9/10 | Packed bitsets reduce computational work, but theoretical optimality is not established. |
| Kimi.cpp | O(N + k²) | 8/10 | Efficient tree-pair enumeration, but quadratic scaling with tree count. |
| koreanricemonkeyday3.cpp | O(N + kn + k²) | 8/10 | Precomputed lookups and pruning improve efficiency without eliminating quadratic worst-case scaling. |

The Zig implementation performs O(n³) packed-row operations
within its supported grid dimensions. For arbitrary grid sizes
and constant machine-word width, its generalized worst-case
complexity is O(n⁴).

Both C++ implementations also have O(n⁴), or O(N²),
worst-case complexity when the grid is dense.

The ratings are problem-specific. A 10/10 requires a
justified optimal or best-known algorithmic approach.
Measured execution performance is scored separately.
