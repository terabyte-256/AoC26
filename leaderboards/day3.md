# AoC26 Day 3 - Daily Leaderboard

Scored after the 23:59 Pacific deadline. Runtime is measured execution time, not submission speed.

| Rank | Player | File | P1 | P2 | Est. complexity | Runtime (ms) | Points |
|---:|---|---|:---:|:---:|---|---:|---:|
| 1 | terabyte-256 | `squarepain.zig` | Y | Y | O(n^3), fixed-width bitsets | 2.106 | 45.00 |
| 2 | TeamOmegaShin | `koreanricemonkeyday3.cpp` | Y | Y | O(n^2 + kn + k^2) | 3.531 | 38.96 |
| 3 | KimiGets0FPS | `Kimi.cpp` | Y | Y | O(n^2 + k^2) | 5.120 | 37.11 |

Formula for a fully correct submission: **25 completion + up to 10 theoretical + up to 10 runtime = 45 points**.
Theoretical complexity is only an automated estimate unless marked organizer-reviewed.

## Theoretical Complexity Breakdown

### Variable Definitions

| Variable | Definition |
|---|---|
| n | Side length of the square grid |
| N | Total grid cells (N = n²) |
| k | Number of trees (k ≤ N) |
| w | Bitset processing word width |

### Organizer-Reviewed Ratings

| Submission | Time Complexity | Rating | Justification |
|---|---|---:|---|
| squarepain.zig | O(n³) | 10/10 | Fixed-width bitsets process entire rows simultaneously using bitwise operations and population counting. |
| Kimi.cpp | O(N + k²) | 8/10 | Tree-pair enumeration with constant-time corner validation. Worst-case O(N²) for dense grids. |
| koreanricemonkeyday3.cpp | O(N + kn + k²) | 8/10 | Next-tree lookups and geometric pruning reduce unnecessary checks but retain O(N²) worst-case complexity. |

### Scoring Rationale

Both C++ implementations receive 8/10 because they efficiently
enumerate candidate tree pairs rather than checking every possible
square. However, when every cell contains a tree, k = N = n²,
resulting in O(N²), or equivalently O(n⁴), worst-case complexity.

The Zig implementation receives 10/10 because its fixed-width
bitsets evaluate multiple positions simultaneously, requiring
O(n³) packed-row operations within the supported grid dimensions.

For arbitrary grid widths, its generalized complexity is
O(n³ × ceil(n/w)). The 10/10 rating therefore assumes the
fixed-width grid model.

These ratings are organizer-reviewed and independent of measured
execution time. Ratings are only awarded when both answers pass
validation.
