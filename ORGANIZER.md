# Organizer setup

1. Add this package to the default branch; enable GitHub Actions and allow Actions to read/write repository contents (under repository Actions settings), because the publish job commits the leaderboard.
2. Set an Actions repository secret named `AOC_EXPECTED` with a JSON object for every day you want scored, e.g. `{"1": {"part1": "123", "part2": "456"}, "2": {"part1": "...", "part2": "..."}}`. Update the secret as solutions become available. **Do not put answer keys in the repository.**
3. Provide `dayN/numbers.txt` for each day using input you have permission to distribute. Advent of Code explicitly asks people **not to publish puzzle inputs**. If using the site's official inputs, keep the repo private and consider keeping inputs outside any published repo; for a public repo, use an authorized shared test dataset.
4. Select the files for each day in `tools/submissions.json`. Example: `"2": {"files": ["Alice.py", "Bob.cpp"]}`. Optional `input_aliases` maps filenames to alternate input paths containing the same shared bytes.
5. Use branch protection and CODEOWNERS/reviews on `.github/workflows/`, `tools/`, and day input files. Running user-submitted code is risky; the benchmarking job has no credentials or secrets and disables Docker networking, while the publishing job never executes submitted programs. Do not accept arbitrary changes to the workflow or scoring scripts without review.
6. The workflow runs **daily at 23:15 Pacific Time during Dec 1–12, 2026**, then writes `leaderboards/dayN.md`, `leaderboards/dayN.json`, and updates the table below. You may rerun a finished day through **Actions → AoC26 daily leaderboard → Run workflow** with a day number.

