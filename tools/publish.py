#!/usr/bin/env python3
"""Privileged job: validates plain JSON only, never executes student code."""
from __future__ import annotations
import argparse
import collections
import datetime as dt
import html
import json
import os
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
REGION_START = '<!-- AOC26-LEADERBOARD-START -->'
REGION_END = '<!-- AOC26-LEADERBOARD-END -->'


def safe(s):
    return html.escape(str(s), quote=True).replace('|', '&#124;').replace('\n', ' ')


def expected_for_day(day: int) -> dict:
    raw = os.environ.get('AOC_EXPECTED', '').strip()
    if not raw:
        raise ValueError('Missing repository Actions secret AOC_EXPECTED; see README setup')
    answers = json.loads(raw)
    if str(day) not in answers:
        raise ValueError(f'AOC_EXPECTED has no entry for day {day}')
    value = answers[str(day)]
    if not isinstance(value, dict) or 'part1' not in value or 'part2' not in value:
        raise ValueError(f'AOC_EXPECTED day {day} needs part1 and part2')
    return {'part1': str(value['part1']).strip(), 'part2': str(value['part2']).strip()}


def contains_answer(output: str, answer: str) -> bool:
    # Compare complete signed integer tokens, not substrings of larger integers.
    if re.fullmatch(r'[+-]?[0-9]+', answer):
        def normalize(token):
            digits = token.lstrip('+-').lstrip('0') or '0'
            return ('-' if token.startswith('-') and digits != '0' else '') + digits
        return any(normalize(token) == normalize(answer)
                   for token in re.findall(r'[+-]?[0-9]+(?:\.[0-9]+)?(?:[eE][+-]?[0-9]+)?', output)
                   if re.fullmatch(r'[+-]?[0-9]+', token))
    return bool(re.search(r'(?<!\w)' + re.escape(answer) + r'(?!\w)', output))


def validate_and_score(raw: dict, expected: dict) -> dict:
    day = raw['day']
    if not isinstance(day, int) or not 1 <= day <= 12 or raw.get('year') != 2026:
        raise ValueError('Invalid benchmark day/year')
    results = []
    for r in raw['records']:
        if r.get('status') != 'executed':
            continue
        name = r.get('owner')
        path = r.get('file')
        output = r.get('runs', [])
        if not isinstance(name, str) or not name.strip() or not isinstance(path, str):
            continue
        if not re.fullmatch(rf'day{day}/[^/]+', path) or path.endswith('/numbers.txt'):
            continue
        if not isinstance(output, list) or len(output) != 3 or not all(isinstance(run, str) for run in output):
            continue
        correct1 = all(contains_answer(run, expected['part1']) for run in output)
        correct2 = all(contains_answer(run, expected['part2']) for run in output)
        base = 10 * int(correct1) + 10 * int(correct2) + 5 * int(correct1 and correct2)
        detail = r.get('complexity', {})
        theoretical = max(0, min(10, int(detail.get('points', 0)))) if base == 25 else 0
        runtime_ms = max(0.0001, float(r.get('runtime_ms', 0)))
        if not (runtime_ms < 100_000):
            continue
        results.append({'owner': name[:80], 'file': path, 'p1': correct1, 'p2': correct2,
                        'base': base, 'theoretical': theoretical,
                        'complexity': str(detail.get('label', 'unknown'))[:100],
                        'runtime_ms': runtime_ms})
    fastest = min((r['runtime_ms'] for r in results if r['base'] == 25), default=None)
    for r in results:
        r['runtime_points'] = round(10 * fastest / r['runtime_ms'], 2) if r['base'] == 25 and fastest else 0
        r['points'] = round(r['base'] + r['theoretical'] + r['runtime_points'], 2)
    # Each player receives the highest score among their files (not points per file).
    by_owner = {}
    for r in results:
        owner = r['owner']
        if owner not in by_owner or (r['points'], -r['runtime_ms']) > (by_owner[owner]['points'], -by_owner[owner]['runtime_ms']):
            by_owner[owner] = r
    ordered = sorted(by_owner.values(), key=lambda r: (-r['points'], r['owner'].lower()))
    last_score = None
    rank = 0
    for i, r in enumerate(ordered, 1):
        if r['points'] != last_score:
            rank = i
        r['rank'] = rank
        last_score = r['points']
    return {'day': day, 'year': 2026, 'players': ordered,
            'not_scored': [{'file': str(r.get('file', ''))[:200], 'status': str(r.get('status', 'unknown'))[:400]}
                           for r in raw['records'] if r.get('status') != 'executed']}


def daily_markdown(result: dict) -> str:
    day = result['day']
    lines = [f'# AoC26 Day {day} - Daily Leaderboard', '',
             'Scored after the 23:59 Pacific deadline. Runtime is measured execution time, not submission speed.', '',
             '| Rank | Player | File | P1 | P2 | Est. complexity | Runtime (ms) | Points |',
             '|---:|---|---|:---:|:---:|---|---:|---:|']
    for r in result['players']:
        lines.append(f"| {r['rank']} | {safe(r['owner'])} | `{safe(Path(r['file']).name)}` | "
                     f"{'Y' if r['p1'] else '-'} | {'Y' if r['p2'] else '-'} | "
                     f"{safe(r['complexity'])} | {r['runtime_ms']:.3f} | {r['points']:.2f} |")
    if not result['players']:
        lines.append('| - | No verified submissions | - | - | - | - | - | - |')
    if result.get('not_scored'):
        lines += ['', '## Selected files not scored', '', '| File | Reason |', '|---|---|']
        for r in result['not_scored']:
            lines.append(f"| {safe(r['file'])} | {safe(r['status'])} |")
    lines += ['', 'Formula for a fully correct submission: **25 completion + up to 10 theoretical + up to 10 runtime = 45 points**.',
              'Theoretical complexity is only an automated estimate unless marked organizer-reviewed.', '']
    if day == 3:
        lines.extend(['## Theoretical Complexity Breakdown', '', '### Variable Definitions', '', '| Variable | Definition |', '|---|---|', '| n | Side length of the square grid |', '| N | Total grid cells (N = n²) |', '| k | Number of trees (k ≤ N) |', '| w | Bitset processing word width |', '', '### Organizer-Reviewed Ratings', '', '| Submission | Time Complexity | Rating | Justification |', '|---|---|---:|---|', '| squarepain.zig | O(n³) | 10/10 | Fixed-width bitsets process entire rows simultaneously using bitwise operations and population counting. |', '| Kimi.cpp | O(N + k²) | 8/10 | Tree-pair enumeration with constant-time corner validation. Worst-case O(N²) for dense grids. |', '| koreanricemonkeyday3.cpp | O(N + kn + k²) | 8/10 | Next-tree lookups and geometric pruning reduce unnecessary checks but retain O(N²) worst-case complexity. |', '', '### Scoring Rationale', '', 'Both C++ implementations receive 8/10 because they efficiently', 'enumerate candidate tree pairs rather than checking every possible', 'square. However, when every cell contains a tree, k = N = n²,', 'resulting in O(N²), or equivalently O(n⁴), worst-case complexity.', '', 'The Zig implementation receives 10/10 because its fixed-width', 'bitsets evaluate multiple positions simultaneously, requiring', 'O(n³) packed-row operations within the supported grid dimensions.', '', 'For arbitrary grid widths, its generalized complexity is', 'O(n³ × ceil(n/w)). The 10/10 rating therefore assumes the', 'fixed-width grid model.', '', 'These ratings are organizer-reviewed and independent of measured', 'execution time. Ratings are only awarded when both answers pass', 'validation.'])
        lines.append('')
    return '\n'.join(lines)


def aggregate() -> str:
    totals = collections.defaultdict(lambda: {'points': 0.0, 'stars': 0, 'days': 0})
    for file in sorted((ROOT / 'leaderboards').glob('day*.json')):
        data = json.loads(file.read_text())
        for r in data['players']:
            entry = totals[r['owner']]
            entry['points'] += r['points']
            entry['stars'] += int(r['p1']) + int(r['p2'])
            entry['days'] += 1
    sorted_players = sorted(totals.items(), key=lambda pair: (-pair[1]['points'], pair[0].lower()))
    lines = ['## Overall Leaderboard', '', '| Rank | Player | Points | Stars | Days scored |',
             '|---:|---|---:|---:|---:|']
    last_score = None
    rank = 0
    for i, (name, record) in enumerate(sorted_players, 1):
        score = round(record['points'], 2)
        if score != last_score:
            rank = i
        lines.append(f"| {rank} | {safe(name)} | {score:.2f} | {record['stars']} | {record['days']} |")
        last_score = score
    if not sorted_players:
        lines.append('| - | No scored submissions yet | 0 | 0 | 0 |')
    lines += ['', '## Daily Results', '']
    for file in sorted((ROOT / 'leaderboards').glob('day*.md'), key=lambda f: int(f.stem[3:])):
        lines.append(f'- [Day {int(file.stem[3:])}](leaderboards/{file.name})')
    return '\n'.join(lines) + '\n'


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--input', type=Path, required=True)
    args = parser.parse_args()
    raw = json.loads(args.input.read_text())
    expected = expected_for_day(raw['day'])
    scored = validate_and_score(raw, expected)
    results = ROOT / 'leaderboards'
    results.mkdir(exist_ok=True)
    day = scored['day']
    (results / f'day{day}.json').write_text(json.dumps(scored, indent=2) + '\n')
    (results / f'day{day}.md').write_text(daily_markdown(scored))
    readme = ROOT / 'README.md'
    text = readme.read_text()
    if text.count(REGION_START) != 1 or text.count(REGION_END) != 1:
        raise ValueError('README needs exactly one pair of leaderboard markers')
    start = text.index(REGION_START) + len(REGION_START)
    end = text.index(REGION_END)
    text = text[:start] + '\n' + aggregate() + text[end:]
    readme.write_text(text)
    print(f'Published day {day} and cumulative standings for {len(scored["players"])} players')


if __name__ == '__main__':
    main()
