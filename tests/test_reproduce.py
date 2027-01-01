"""运行方式：在仓库根目录执行 python3 -m unittest discover -s tests。"""
import csv
import io
import json
import subprocess
import sys
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import reproduce


ROOT = reproduce.BASE
TRACES = ROOT / 'results' / 'traces.json'


class ReproductionTests(unittest.TestCase):
    def test_saved_output(self):
        expected = (ROOT / 'results' / '复算结果.txt').read_text(encoding='utf-8')
        for args in ([], [str(TRACES)]):
            with self.subTest(args=args):
                output = subprocess.check_output(
                    [sys.executable, 'reproduce.py', *args], cwd=ROOT, encoding='utf-8')
                self.assertEqual(output, expected)

    def test_csv_swapped_measurements(self):
        # 交换两个同组样本的静态执行时间，不改变总和或各组均值。
        name = 'TRaf_计时明细.csv'
        with (ROOT / 'data' / name).open(encoding='utf-8-sig', newline='') as handle:
            rows = list(csv.reader(handle))
        with TemporaryDirectory() as tmp, patch.object(reproduce, 'BASE', Path(tmp)):
            path = Path(tmp) / 'data' / name
            path.parent.mkdir()
            def save_rows():
                with path.open('w', encoding='utf-8', newline='') as handle:
                    csv.writer(handle, lineterminator='\n').writerows(rows)

            save_rows()
            self.assertEqual(reproduce.read(name, 31), rows[1:])
            rows[1][6], rows[2][6] = rows[2][6], rows[1][6]
            save_rows()
            with self.assertRaisesRegex(ValueError, '明细'):
                reproduce.read(name, 31)

    def test_invalid_trace(self):
        # 每次仅修改一个字段，防止另一条已知错误掩盖被测条件。
        edits = [
            (('sha256',), 'outdated', '版本'),
            (('cases', 0, 'samples', 0, 'data'), '乙', '初态'),
            (('cases', 1, 'samples', 2, 'data'), '等待中', '末次写入'),
            (('cases', 2, 'writes', 0, 'onDelivery', 'data'), '乙', 'onDelivery'),
            (('cases', 2, 'writes', 0, 'nextFrame', 'selected'), '甲', 'nextFrame'),
            (('cases', 2, 'writes', 0, 'onDelivery', 'marker'), '旧值', '标记'),
            (('cases', 1, 'firstStep'), 2, '判定'),
            (('cases', 3, 'first'), False, '判定'),
            (('cases', 3, 'labels', 1, 1), '通过', '页面判定'),
        ]
        with TemporaryDirectory() as tmp, redirect_stdout(io.StringIO()):
            path = Path(tmp) / 'changed.json'
            for keys, value, message in edits:
                with self.subTest(keys=keys):
                    report = json.loads(TRACES.read_text(encoding='utf-8'))
                    field = report
                    for key in keys[:-1]:
                        field = field[key]
                    field[keys[-1]] = value
                    path.write_text(json.dumps(report), encoding='utf-8')
                    with self.assertRaisesRegex(ValueError, message):
                        reproduce.trace_check(path)

    def test_mismatched_lab_execution(self):
        saved = ROOT/'results'/'lab.json'
        with TemporaryDirectory() as tmp, redirect_stdout(io.StringIO()):
            path = Path(tmp)/'lab.json'
            for field, value in [('versionOK', True), ('target', '甲#1'), ('steps', ['甲#1']*3)]:
                with self.subTest(field=field):
                    report = json.loads(saved.read_text(encoding='utf-8'))
                    row = next(r for r in report['rows'] if
                               (r['query'], r['order'], r['policy']) == ('甲乙甲', '321', 'key'))
                    row[field] = value
                    path.write_text(json.dumps(report), encoding='utf-8')
                    with self.assertRaises(ValueError):
                        reproduce.lab_check(path)


if __name__ == '__main__':
    unittest.main()
