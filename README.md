# AoC26

**Daily submission deadline: 23:59 Pacific Time (PST in December).** The leaderboard is scheduled to update at 23:59 Pacific Time (GitHub Actions schedules can be delayed).

## Submitting

Put **one runnable solution per source file** directly in the relevant day directory:

```text
AoC26/
  day1/
    numbers.txt        # Shared input; not scored
    alice.py           # A submission (filename can be anything)
    my-solution.cpp    # A submission
    other.js           # Another submission
  day2/
    numbers.txt
    ...
  .github/workflows/score.yml
  tools/
  leaderboards/
```

Only regular source files explicitly selected in `tools/submissions.json` by the organizer are scored. Each filename is relative to its `dayN/` directory, and spaces are supported. `numbers.txt` is never scored. Unsupported extensions are reported as unsupported; see `tools/bench.py` for the included language adapters. Subdirectories are not treated as submissions. The filename does **not** determine the author.

Each program reads the shared `numbers.txt` (or standard input). Output can contain labels, extra lines, or debug messages, on stdout or stderr, in any order. Each expected answer must appear as a complete integer in all three runs to receive credit. Each submission receives only its own source and shared input; organizer-configured legacy input aliases contain identical input bytes.

The owner of a submission is the **Git commit author who changed the most lines on that file** (total lines added plus deleted across its Git history). Ties go to the author with more commits and then email order. For GitHub noreply email addresses, the username is used; otherwise the Git author name is used. Commit authorship can be spoofed, so this is a convenience rule rather than identity verification. One player's best-scoring file per day counts; making more files does not multiply points.

Commit and merge your solution into the default branch **before 23:59 Pacific Time**. The scorer excludes files with a later last-commit timestamp. Late PR merges are not automatically included. Since Git commit timestamps are editable, organizers should review borderline cases.

## Scoring

There are **no submission-speed bonuses**. Everyone who submits by the deadline is eligible for the same points. Performance refers to **execution time**, not how early a solution is submitted.

| Category | Points |
|---|---:|
| Part 1 correct | 10 |
| Part 2 correct | 10 |
| Both correct bonus | 5 |
| Estimated theoretical complexity (both parts correct only) | Up to 10 |
| Measured runtime (both parts correct only) | Up to 10 |
| **Maximum daily score** | **45** |

Runtime uses the median of three fresh executions of the program (ahead-of-time compilation excluded; process startup and JIT compilation included) with network disabled in an isolated Docker container. The fastest **fully correct** submission gets 10 runtime points; others receive `10 × (fastest time / their time)` rounded to 2 decimal places. Runtimes are relative, so scores can change if a faster valid solution is added on a rerun.

**Theoretical complexity cannot be determined exactly for arbitrary code by an automated workflow.** The workflow uses an intentionally coarse static estimate (such as loop nesting in Python) that may not reflect true Big-O complexity. For a fair contest, the organizer should review complexity and add overrides in `tools/complexity-overrides.json` (e.g. `{"day1/alice.py": {"label": "O(n log n)", "points": 7}}`). Only these organizer-reviewed overrides should be considered authoritative. Theoretical points should be treated as provisional otherwise.

Answers are validated against a **private GitHub Actions secret**, never against a majority vote or against another participant's output. Incorrect or incomplete submissions receive no theoretical/runtime points; valid Part 1 or Part 2 outputs still earn their corresponding completion points.

## AI and collaboration

AI may be used to understand syntax, documentation, libraries, and general programming concepts, but **not** to write, debug, rewrite, or optimize challenge-specific code. All submitted code must be the participant's own. **Sharing solutions with other players is allowed.** Copying someone else's code and presenting it as your own is not allowed.

## Language support

Included adapters: Python, JavaScript, TypeScript (Node strip-types), C, C++, Go, Rust, Java, Ruby, Bash, Julia 1.13.4, and Zig 0.17.1. Each source file is executed independently, so solutions should be self-contained and only read their day input and standard library; they cannot fetch packages from the network. Add more language adapters in `tools/bench.py` as needed.

<!-- AOC26-LEADERBOARD-START -->
## Overall Leaderboard

| Rank | Player | Points | Stars | Days scored |
|---:|---|---:|---:|---:|
| 1 | terabyte-256 | 134.00 | 6 | 3 |
| 2 | TeamOmegaShin | 118.96 | 6 | 3 |
| 3 | KimiGets0FPS | 118.03 | 6 | 3 |
| 4 | Jacob Leung | 65.49 | 4 | 2 |
| 5 | TimiParkinson | 35.04 | 2 | 1 |

## Daily Results

- [Day 1](leaderboards/day1.md)
- [Day 2](leaderboards/day2.md)
- [Day 3](leaderboards/day3.md)
<!-- AOC26-LEADERBOARD-END -->
