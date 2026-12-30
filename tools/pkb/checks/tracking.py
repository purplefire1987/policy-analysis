#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""未决事项追踪表校验（`wiki/总览/未决事项追踪表.md`，跨周状态机）。

查三件事：字段格式（编号／状态／判准时点／更新周）、状态与证据是否一致
（「已出」不写变化＝没有证据）、到期未结（状态未出且时点已到当月）——最后一项只提示不阻断：
到期不是错，是提醒该复核了。
"""
import datetime
import re

from pkb.core import VAULT, read, Result, Verdict, table_rows
from pkb.domain import tracking as tr

TRACK = VAULT / 'wiki' / '总览' / '未决事项追踪表.md'
HEAD = ('编号', '事项', '首次登记', '状态', '判准（一句话判真假）', '时点', '最近更新', '本周变化')


def _cells(line):
    return [c.strip() for c in line.strip().strip('|').split('|')]


def parse_rows(text):
    """取追踪表的数据行（首列像 U-Wnn-nn 或表头之后的非分隔行）。"""
    rows, on = [], False
    for i, ln in enumerate(text.splitlines(), 1):
        if not ln.strip().startswith('|'):
            continue
        cells = _cells(ln)
        if cells and cells[0] == HEAD[0]:
            on = True
            continue
        if not on or set(''.join(cells)) <= set('-: '):
            continue
        rows.append((i, cells))
    return rows


def _row_issues(lineno, cells, today):
    """返回 (硬错列表, 提示列表)。"""
    err, warn = [], []
    if len(cells) != len(HEAD):
        return [f'第 {lineno} 行：列数 {len(cells)}，应为 {len(HEAD)}'], []
    code, item, _first, state, judge, when, upd, change = cells
    if not re.match(tr.ID_PAT, code):
        err.append(f'第 {lineno} 行：编号「{code}」不合 U-Wnn-nn')
    if state not in tr.STATES:
        err.append(f'第 {lineno} 行：状态「{state}」不在 {"／".join(tr.STATES)}')
    if not judge or judge in (tr.PLACEHOLDER, '-'):
        err.append(f'第 {lineno} 行：判准为空（一句话判真假）')
    if not re.match(tr.MONTH_PAT, when):
        err.append(f'第 {lineno} 行：时点「{when}」应写 YYYY-MM')
    if not re.match(tr.WEEK_PAT, upd):
        err.append(f'第 {lineno} 行：「最近更新」应写 Wnn')
    if state == tr.STATES[1] and change in (tr.PLACEHOLDER, '', '-'):
        err.append(f'第 {lineno} 行：状态已出但「本周变化」为空（没写证据）')
    if state == tr.OPEN and re.match(tr.MONTH_PAT, when) and when <= today[:7]:
        warn.append(f'第 {lineno} 行：{code}「{item[:24]}」时点 {when} 已到，状态仍为未出')
    return err, warn


def check_rows(rows, today=None):
    """返回 (硬错, 提示, 重复编号)。today 为 YYYY-MM-DD 或 date，测试注入用。"""
    today = today or datetime.date.today().isoformat()
    if hasattr(today, 'isoformat'):
        today = today.isoformat()
    err, warn, seen, dup = [], [], set(), []
    for lineno, cells in rows:
        e, w = _row_issues(lineno, cells, today)
        err += e
        warn += w
        if cells and cells[0] in seen:
            dup.append(cells[0])
        seen.add(cells[0] if cells else '')
    if dup:
        err.append('编号重复：' + '、'.join(sorted(set(dup))))
    return err, warn, dup


def run(argv=None):
    text = read(TRACK, '')
    if not text:
        return Result(Verdict.PASS, '未决事项追踪表尚未建立（跳过）', ['（无该页面，不算错）'])
    rows = parse_rows(text)
    err, warn, _ = check_rows(rows)
    lines = [f'追踪表 {len(rows)} 条'] + [f'❌ {e}' for e in err] + [f'⚠️ {w}' for w in warn]
    if err:
        return Result(Verdict.FAIL, f'未决事项追踪表 {len(err)} 处不合规  ❌', lines)
    tail = f'，到期未结 {len(warn)} 条' if warn else ''
    return Result(Verdict.PASS, f'未决事项追踪表 {len(rows)} 条合规{tail}  ✅', lines)
