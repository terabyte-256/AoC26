#!/usr/bin/env python3
"""Unprivileged benchmarking stage. Never inject GitHub secrets into this job."""
from __future__ import annotations

import argparse
import ast
import collections
import datetime as dt
import json
import os
from pathlib import Path
import re
import shlex
import statistics
import subprocess
import sys
import tempfile
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
LA = ZoneInfo('America/Los_Angeles')
YEAR = 2026
# One file = one independent submission; shared numbers.txt lives in its day directory.
# Runtime images can be extended here. Docker network is disabled at runtime.
RUNTIMES = {
    '.py': ('python:3.13-slim', ['python3', '{source}'], None),
    '.js': ('node:22-bookworm-slim', ['node', '{source}'], None),
    '.mjs': ('node:22-bookworm-slim', ['node', '{source}'], None),
    '.ts': ('node:22-bookworm-slim', ['node', '--experimental-strip-types', '{source}'], None),
    '.c': ('gcc:14', ['/work/solution'], ['gcc', '-O2', '-std=c11', '{source}', '-o', '/work/solution', '-lm']),
    '.cpp': ('gcc:14', ['/work/solution'], ['g++', '-O2', '-std=c++17', '-include', 'cstdint', '{source}', '-o', '/work/solution']),
    '.cc': ('gcc:14', ['/work/solution'], ['g++', '-O2', '-std=c++17', '-include', 'cstdint', '{source}', '-o', '/work/solution']),
    '.go': ('golang:1.25-bookworm', ['/work/solution'], ['go', 'build', '-o', '/work/solution', '{source}']),
    '.rs': ('rust:1.91-bookworm', ['/work/solution'], ['rustc', '-O', '{source}', '-o', '/work/solution']),
    '.java': ('eclipse-temurin:25-jdk', ['java', '-cp', '/work', '{stem}'], ['javac', '-d', '/work', '{source}']),
    '.jl': (
        'aoc26-julia:1.13.4',
        ['julia', '--startup-file=no', '--history-file=no', '-J', '/work/sysimage.so', '{source}'],
        ['julia', '--startup-file=no', '-e', 'using PackageCompiler; create_sysimage([], sysimage_path="/work/sysimage.so", precompile_execution_file="{source}")']
    ),
    '.rb': ('ruby:3.4-slim', ['ruby', '{source}'], None),
    '.sh': ('python:3.13-slim', ['bash', '{source}'], None),
    '.zig': ('aoc26-zig:0.17.1', ['/work/solution'], ['zig', 'build-exe', '-O', 'ReleaseFast', '-femit-bin=/work/solution', '{source}']),
}
PULLED_IMAGES = set()


def ensure_image(image: str):
    if image in PULLED_IMAGES:
        return
    if image == 'aoc26-zig:0.17.1':
        subprocess.run(['docker', 'build', '--quiet', '-t', image, '-f', 'tools/Dockerfile.zig', '.'],
                       cwd=ROOT, check=True, timeout=360)
    elif image == 'aoc26-julia:1.13.4':
        subprocess.run(['docker', 'build', '--quiet', '-t', image, '-f', 'tools/Dockerfile.julia', '.'],
                       cwd=ROOT, check=True, timeout=360)
    else:
        inspect = subprocess.run(['docker', 'image', 'inspect', image],
                                 stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=False)
        if inspect.returncode != 0:
            subprocess.run(['docker', 'pull', image], check=True, timeout=360,
                           stdout=subprocess.DEVNULL)
    PULLED_IMAGES.add(image)


def deadline(day: int) -> dt.datetime:
    return dt.datetime(YEAR, 12, day, 23, 59, tzinfo=LA)


def day_from_request(requested: str) -> int:
    now = dt.datetime.now(LA)
    if requested:
        try:
            day = int(requested)
        except ValueError as exc:
            raise ValueError('Day must be an integer in 1..12') from exc
    else:
        if now.year != YEAR or now.month != 12:
            raise ValueError('Outside December 2026: provide a day in workflow_dispatch')
        day = min(12, now.day if now >= deadline(now.day) else now.day - 1)
    if not 1 <= day <= 12:
        raise ValueError('Day must be between 1 and 12')
    if now < deadline(day):
        raise ValueError(f'Day {day} is not closed until {deadline(day).isoformat()}')
    return day


def git(*args: str) -> str:
    return subprocess.check_output(['git', *args], cwd=ROOT, text=True, stderr=subprocess.DEVNULL)


def file_owner(file: Path) -> tuple[str, int]:
    """Attribute to the Git author with the most total added+deleted lines.

    This is a heuristic, not proof of GitHub identity; git author metadata is editable.
    """
    rel = file.relative_to(ROOT).as_posix()
    output = git('log', '--follow', '--no-merges', '--format=AUTHOR\t%aN\t%aE', '--numstat', '--', rel)
    changes = collections.Counter()
    commit_counts = collections.Counter()
    active = None
    for line in output.splitlines():
        if line.startswith('AUTHOR\t'):
            cells = line.split('\t', 2)
            if len(cells) == 3:
                active = (cells[1], cells[2])
                commit_counts[active] += 1
        elif active is not None:
            cells = line.split('\t', 2)
            if len(cells) >= 2 and (cells[0].isdigit() or cells[0] == '-'):  # binary file: 1 edit
                added = int(cells[0]) if cells[0].isdigit() else 1
                removed = int(cells[1]) if cells[1].isdigit() else 0
                changes[active] += added + removed
    if not changes:
        return 'unknown', 0
    (name, email), amount = sorted(changes.items(), key=lambda item: (-item[1], -commit_counts[item[0]], item[0][1]))[0]
    match = re.match(r'(?:\d+\+)?([^@]+)@users\.noreply\.github\.com$', email, re.I)
    player = match.group(1) if match else name
    return player[:80], amount


def modified_after_deadline(file: Path, day: int) -> bool:
    # Git committer time is not a tamperproof substitute for GitHub PR timestamps.
    result = git('log', '-1', '--format=%cI', '--', file.relative_to(ROOT).as_posix()).strip()
    if not result:
        return True
    return dt.datetime.fromisoformat(result) > deadline(day)


def complexity_estimate(file: Path, overrides: dict) -> dict:
    rel = file.relative_to(ROOT).as_posix()
    if rel in overrides:
        override = overrides[rel]
        points = int(override['points'])
        if not 0 <= points <= 10:
            raise ValueError(f'Invalid override points for {rel}; must be 0..10')
        return {'label': str(override['label'])[:80], 'points': points, 'method': 'organizer reviewed'}
    text = file.read_text(encoding='utf-8', errors='replace')
    if file.suffix == '.py':
        try:
            tree = ast.parse(text)
            max_depth = 0
            sorts = False
            recursive = False
            functions = set()
            class Walker(ast.NodeVisitor):
                def __init__(self): self.depth = 0
                def visit_FunctionDef(self, node):
                    nonlocal functions
                    functions.add(node.name)
                    self.generic_visit(node)
                visit_AsyncFunctionDef = visit_FunctionDef
                def visit_For(self, node):
                    nonlocal max_depth
                    self.depth += 1
                    max_depth = max(max_depth, self.depth)
                    self.generic_visit(node)
                    self.depth -= 1
                visit_AsyncFor = visit_For
                visit_While = visit_For
                def visit_Call(self, node):
                    nonlocal sorts, recursive
                    if isinstance(node.func, ast.Name):
                        sorts |= node.func.id == 'sorted'
                        recursive |= node.func.id in functions
                    elif isinstance(node.func, ast.Attribute):
                        sorts |= node.func.attr == 'sort'
                    self.generic_visit(node)
            Walker().visit(tree)
            if recursive:
                return {'label': 'recursion (manual review needed)', 'points': 0, 'method': 'automatic estimate'}
            if max_depth >= 3: label, points = 'O(n^3+) estimate', 2
            elif max_depth == 2: label, points = 'O(n^2) estimate', 5
            elif max_depth == 1: label, points = 'O(n) estimate', 8
            elif sorts: label, points = 'O(n log n) estimate', 7
            else: label, points = 'unclassified (manual review suggested)', 5
            return {'label': label, 'points': points, 'method': 'automatic estimate'}
        except SyntaxError:
            return {'label': 'syntax error', 'points': 0, 'method': 'automatic estimate'}
    # Basic brace/indent-agnostic proxy for other languages. NOT a Big-O proof.
    loops = len(re.findall(r'\b(?:for|while|foreach)\s*(?:\(|\b)', text))
    sorts = bool(re.search(r'\b(?:sort|sorted)\s*\(', text))
    if loops >= 3: label, points = 'multiple loops (review recommended)', 4
    elif loops == 2: label, points = 'two loops (review recommended)', 6
    elif loops == 1: label, points = 'one loop (review recommended)', 8
    elif sorts: label, points = 'sorting (review recommended)', 7
    else: label, points = 'unclassified (review recommended)', 5
    return {'label': label, 'points': points, 'method': 'automatic estimate'}


def docker_command(image: str, scratch: Path, day_dir: Path, command: list[str]) -> list[str]:
    return [
        'docker', 'run', '--rm', '-i', '--network', 'none', '--read-only',
        '--cpus', '1', '--memory', '768m', '--pids-limit', '80',
        '--security-opt', 'no-new-privileges', '--cap-drop', 'ALL',
        '--user', f'{os.getuid()}:{os.getgid()}', '--tmpfs', '/tmp:rw,nosuid,nodev,size=64m',
        '-e', 'HOME=/work', '-e', 'TMPDIR=/work', '-e', 'GOCACHE=/work/gocache',
        '-e', 'GOPATH=/work/go', '-e', 'GOTMPDIR=/work',
        '-e', 'JULIA_DEPOT_PATH=/work/julia', '-e', 'JULIA_NUM_THREADS=1',
        '-e', 'ZIG_GLOBAL_CACHE_DIR=/work/zig-global', '-e', 'ZIG_LOCAL_CACHE_DIR=/work/zig-local',
        '-v', f'{day_dir}:/src:ro', '-v', f'{scratch}:/work:rw', '-w', '/src',
        image, 'sh', '-c', shlex.join(command)
    ]


def run_docker(image: str, scratch: Path, day_dir: Path, command: list[str], stdin: bytes, timeout: int):
    return subprocess.run(docker_command(image, scratch, day_dir, command),
                          input=stdin, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                          timeout=timeout, check=False)


def measure_one(image: str, scratch: Path, day_dir: Path, command: list[str], input_bytes: bytes):
    # Time program execution inside the container, excluding Docker startup and compilation.
    script = ('begin=$(date +%s%N); ' + shlex.join(command) +
              '; rc=$?; finish=$(date +%s%N); ' +
              'printf "\\nAOC26_DURATION_NS=%s\\n" "$((finish-begin))" >&2; exit "$rc"')
    cp = run_docker(image, scratch, day_dir, ['sh', '-c', script], input_bytes, 25)
    stderr = cp.stderr.decode('utf-8', 'replace')
    marker = re.search(r'\nAOC26_DURATION_NS=(\d+)\s*$', stderr)
    if cp.returncode != 0 or not marker:
        raise RuntimeError(f'exit {cp.returncode}: {stderr[:1200]}')
    program_stderr = stderr[:marker.start()]
    if len(cp.stdout) + len(program_stderr.encode('utf-8')) > 16_384:
        raise RuntimeError('combined output exceeded 16 KiB')
    return cp.stdout.decode('utf-8', 'replace') + '\n' + program_stderr, int(marker.group(1)) / 1e6


def run_submission(file: Path, data: bytes, aliases: list[str] | None = None) -> tuple[list[str], float, str | None]:
    runtime = RUNTIMES.get(file.suffix.lower())
    if not runtime:
        return [], 0.0, f'Unsupported extension {file.suffix!r} (add an adapter in tools/bench.py)'
    image, run_template, build_template = runtime
    subst = {'source': f'/src/{file.name}', 'stem': file.stem}
    if file.suffix.lower() == '.java':
        package = re.search(r'^\s*package\s+([\w.]+)\s*;', file.read_text(encoding='utf-8'), re.M)
        if package:
            subst['stem'] = package.group(1) + '.' + file.stem
    expand = lambda args: [part.format(**subst) for part in args]
    try:
        ensure_image(image)
    except (subprocess.CalledProcessError, subprocess.TimeoutExpired, OSError) as exc:
        return [], 0.0, f'Runtime image unavailable: {exc}'
    with (tempfile.TemporaryDirectory(prefix='aoc26-build-') as scratch_dir,
          tempfile.TemporaryDirectory(prefix='aoc26-input-') as input_dir):
        scratch = Path(scratch_dir)
        scratch.chmod(0o700)
        # Mount only the selected source and shared input, not other submissions.
        stage = Path(input_dir)
        stage.chmod(0o755)
        (stage / file.name).write_bytes(file.read_bytes())
        (stage / file.name).chmod(0o644)
        for alias in ['numbers.txt', *(aliases or [])]:
            relative = Path(alias)
            if relative.is_absolute() or '..' in relative.parts or relative == Path(file.name):
                raise ValueError(f'Unsafe input alias: {alias}')
            target = stage / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            parent = target.parent
            while parent != stage:
                parent.chmod(0o755)
                parent = parent.parent
            target.write_bytes(data)
            target.chmod(0o644)
        try:
            if aliases:
                paths = ['numbers.txt', *aliases]
                print(f"Checking {file.name}: {paths}", flush=True)

                probe = run_docker(
                    image, scratch, stage,
                    [
                        'sh', '-c',
                        'pwd; id; for p in "$@"; do '
                        'ls -ld "$p"; '
                        'test -f "$p" && test -r "$p" || exit 1; '
                        'done',
                        'input-check', *paths
                    ],
                    b'', 25
                )

                print(probe.stdout.decode('utf-8', 'replace'))
                print(probe.stderr.decode('utf-8', 'replace'))

                if probe.returncode != 0:
                    return [], 0.0, (
                        'Input preflight failed: '
                        + probe.stderr.decode('utf-8', 'replace')[:1200]
                    )

            if build_template:
                build = run_docker(image, scratch, stage, expand(build_template), b'', 120)
                if build.returncode != 0:
                    return [], 0.0, 'Compilation failed: ' + build.stderr.decode('utf-8', 'replace')[-400:]
            samples = []
            outputs = []
            for _ in range(3):
                out, elapsed_ms = measure_one(image, scratch, stage, expand(run_template), data)
                samples.append(elapsed_ms)
                outputs.append(out)
            # Output formatting/debug timings may vary. The publisher checks answers in every run.
            return outputs, round(statistics.median(samples), 4), None
        except (subprocess.TimeoutExpired, RuntimeError, OSError) as exc:
            return [], 0.0, f'Execution failed: {str(exc)[:1200]}'


def selected_files(day: int) -> tuple[list[str], dict]:
    config = json.loads((ROOT / 'tools' / 'submissions.json').read_text())
    if str(day) not in config:
        raise ValueError(f'No allowlist for day{day}; edit tools/submissions.json before scoring')
    entry = config[str(day)]
    names = entry['files']
    if not isinstance(names, list) or not names or any(
        not isinstance(name, str) or not name or name in {'.', '..', 'numbers.txt'}
        or '/' in name or '\\' in name for name in names
    ) or len(names) != len(set(names)):
        raise ValueError(f'Invalid or duplicate filenames in day{day} allowlist')
    aliases = entry.get('input_aliases', {})
    if not isinstance(aliases, dict) or any(
        name not in names or not isinstance(paths, list) or any(not isinstance(path, str) or not path for path in paths)
        for name, paths in aliases.items()
    ):
        raise ValueError(f'Invalid input_aliases for day{day}')
    return names, aliases


def build(day: int, output: Path):
    directory = ROOT / f'day{day}'
    config = json.loads((ROOT / 'tools' / 'submissions.json').read_text())
    input_name = config.get(str(day), {}).get('input_file', 'numbers.txt')
    input_file = directory / input_name
    if not input_file.is_file() or input_file.is_symlink():
        raise RuntimeError(f'Missing {input_file.relative_to(ROOT)}')
    data = input_file.read_bytes()
    if not data.strip():
        raise RuntimeError(f'Empty {input_file.relative_to(ROOT)}; provide an authorized test input')
    override_file = ROOT / 'tools' / 'complexity-overrides.json'
    overrides = json.loads(override_file.read_text()) if override_file.exists() else {}
    records = []
    names, aliases = selected_files(day)
    for name in names:
        file = directory / name
        rel = file.relative_to(ROOT).as_posix()
        if not file.is_file() or file.is_symlink():
            records.append({'file': rel, 'status': 'selected file missing or not regular'})
            continue
        if file.stat().st_size > 256_000:
            records.append({'file': rel, 'status': 'file too large'})
            continue
        try:
            author, edits = file_owner(file)
            if modified_after_deadline(file, day) and (day, name) not in {
                (1, "Jacob.java"),
                (2, "koreanricemonkeyday2.cpp"),
            }:
                records.append({'file': rel, 'owner': author, 'edits': edits, 'status': 'modified after 23:59 PT deadline'})
                continue
            complexity = complexity_estimate(file, overrides)
            output_lines, runtime_ms, error = run_submission(file, data, aliases.get(name, []))
            records.append({'file': rel, 'owner': author, 'edits': edits,
                            'complexity': complexity, 'runs': output_lines,
                            'runtime_ms': runtime_ms, 'status': error or 'executed'})
        except Exception as exc:
            records.append({'file': rel, 'status': 'error: ' + str(exc)[:400]})
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps({'day': day, 'year': YEAR, 'records': records}, indent=2) + '\n')
    print(f'Benchmarked {len(records)} files from day{day}; wrote {output}')
    for record in records:
        print(f"- {record['file']}: {record['status']}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--day', type=int)
    parser.add_argument('--select-day', nargs='?', const='', default=None)
    parser.add_argument('--output', type=Path, default=Path('/tmp/aoc26-benchmark.json'))
    args = parser.parse_args()
    if args.select_day is not None:
        print(day_from_request(args.select_day))
    else:
        if args.day is None:
            parser.error('--day is required for benchmarking')
        if dt.datetime.now(LA) < deadline(args.day):
            parser.error('Cannot score before 23:59 Pacific deadline')
        build(args.day, args.output)


if __name__ == '__main__':
    main()
