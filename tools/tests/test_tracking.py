#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""未决事项追踪表：状态／证据一致性与到期未结（跨周状态机判据）。"""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from pkb.checks.tracking import check_rows, parse_rows  # noqa: E402

HEAD = '| 编号 | 事项 | 首次登记 | 状态 | 判准（一句话判真假） | 时点 | 最近更新 | 本周变化 |'
SEP = '| --- | --- | :-: | :-: | --- | :-: | :-: | --- |'


def _row(code='U-W52-01', state='未出', when='2027-03', change='—', judge='出现正式文件'):
    return f'| {code} | 事项 | W52 | {state} | {judge} | {when} | W52 | {change} |'


class TestTracking(unittest.TestCase):

    def test_合规行不报(self):
        rows = parse_rows(HEAD + '\n' + SEP + '\n' + _row())
        err, warn, _ = check_rows(rows, today='2026-12-30')
        self.assertEqual(err, [])
        self.assertEqual(warn, [])

    def test_状态不在四值内报硬错(self):
        rows = parse_rows(HEAD + '\n' + SEP + '\n' + _row(state='推进中'))
        err, _, _ = check_rows(rows, today='2026-12-30')
        self.assertTrue(any('状态' in e for e in err))

    def test_已出但没写证据报硬错(self):
        rows = parse_rows(HEAD + '\n' + SEP + '\n' + _row(state='已出', change='—'))
        err, _, _ = check_rows(rows, today='2026-12-30')
        self.assertTrue(any('没写证据' in e for e in err))

    def test_到期未出只提示不报错(self):
        rows = parse_rows(HEAD + '\n' + SEP + '\n' + _row(when='2026-12'))
        err, warn, _ = check_rows(rows, today='2026-12-30')
        self.assertEqual(err, [])
        self.assertEqual(len(warn), 1)

    def test_编号重复与判准为空报硬错(self):
        rows = parse_rows(HEAD + '\n' + SEP + '\n' + _row() + '\n' + _row(judge='—'))
        err, _, _ = check_rows(rows, today='2026-12-30')
        self.assertTrue(any('重复' in e for e in err))
        self.assertTrue(any('判准为空' in e for e in err))

    def test_空表不报(self):
        self.assertEqual(check_rows(parse_rows(''), today='2026-12-30'), ([], [], []))


if __name__ == '__main__':
    unittest.main()
