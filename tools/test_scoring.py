import json
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import bench
import publish

class ScoringTests(unittest.TestCase):
    def test_allowlist(self):
        names, aliases = bench.selected_files(1)
        self.assertEqual(names, ['Christian Solution 2.jl', 'Jacob.java', 'Kimi.cpp', 'koreanricemonkey_day1.cpp', 'rawDogWithViBtw.zig'])
        self.assertNotIn('Jacob.java', aliases)
        self.assertEqual(aliases['koreanricemonkey_day1.cpp'], ['koreanricemonkeynumbers.txt'])
        self.assertIn('.jl', bench.RUNTIMES)
        with self.assertRaises(ValueError):
            bench.selected_files(99)

    def test_output_and_scoring(self):
        a, b = '145344468', '11290448'
        self.assertTrue(publish.contains_answer('Part 1: '+a+'!', a))
        self.assertFalse(publish.contains_answer('9'+a, a))
        self.assertFalse(publish.contains_answer('-'+a, a))
        self.assertFalse(publish.contains_answer(a+'.5', a))
        def rec(owner, runs, ms):
            return dict(owner=owner, file='day1/'+owner+'.cpp', status='executed', runs=runs, runtime_ms=ms, complexity={'label':'O(n)', 'points':8})
        raw = {'year':2026, 'day':1, 'records':[
            rec('both', [f'P2: {b}\nP1: {a}\nnoise {i}' for i in range(3)], 1),
            rec('slow', [f'{a}, {b}']*3, 2),
            rec('part2', [f'{b}']*3, 1),
            rec('varying', [f'{a} {b}', a, a], 1),
            rec('wrong', ['9'+a]*3, 1),
        ]}
        rows = {r['owner']:r for r in publish.validate_and_score(raw, {'part1':a,'part2':b})['players']}
        self.assertEqual(rows['both']['points'], 43)
        self.assertEqual(rows['slow']['points'], 38)
        self.assertEqual(rows['part2']['points'], 10)
        self.assertEqual(rows['varying']['points'], 10)
        self.assertEqual(rows['wrong']['points'], 0)

    def test_stderr_and_timer(self):
        cp = subprocess.CompletedProcess([],0,b'Part 1: 145344468',b'11290448\n\nAOC26_DURATION_NS=1000000\n')
        with patch.object(bench,'run_docker',return_value=cp):
            out, ms = bench.measure_one('image',Path('/tmp'),Path('/tmp'),['program'],b'')
        self.assertIn('11290448', out)
        self.assertNotIn('1000000',out)
        self.assertEqual(ms,1)

    def test_staging_java(self):
        with tempfile.TemporaryDirectory() as tmp:
            p=Path(tmp)/'Jacob.java'; p.write_text('package day1;\npublic class Jacob {}')
            def compile_mock(image,scratch,stage,command,stdin,timeout):
                self.assertEqual((stage/'numbers.txt').read_bytes(),b'123\n')
                self.assertEqual((stage/'day1/jacobnumbers.txt').read_bytes(),b'123\n')
                self.assertEqual(sorted(f.name for f in stage.iterdir()), ['Jacob.java','day1','numbers.txt'])
                return subprocess.CompletedProcess(command,0,b'',b'')
            def run_mock(image,scratch,stage,command,data):
                self.assertEqual(command[-1],'day1.Jacob')
                return '123',1.0
            with patch.object(bench,'ensure_image'), patch.object(bench,'run_docker',side_effect=compile_mock), patch.object(bench,'measure_one',side_effect=run_mock):
                self.assertEqual(bench.run_submission(p,b'123\n',['day1/jacobnumbers.txt']),(['123']*3,1.0,None))

    def test_only_selected_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp); (root/'day1').mkdir(); (root/'tools').mkdir()
            (root/'day1/numbers.txt').write_text('123\n')
            for name in ['Christian Solution 2.jl','extra.cpp']:
                (root/'day1'/name).write_text('dummy')
            (root/'tools/submissions.json').write_text(json.dumps({'1':{'files':['Christian Solution 2.jl']}}))
            out=root/'out.json'
            with patch.object(bench,'ROOT',root), patch.object(bench,'file_owner',return_value=('christian',1)), patch.object(bench,'modified_after_deadline',return_value=False), patch.object(bench,'run_submission',return_value=(['123']*3,1,None)):
                bench.build(1,out)
            self.assertEqual([r['file'] for r in json.loads(out.read_text())['records']],['day1/Christian Solution 2.jl'])

if __name__=='__main__': unittest.main()
