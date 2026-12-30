#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""strength —— 强度词典：对窗口内政策正文做力度计分（粗筛、可横向比）。

周观点方法之一（深读方法手册）：把「禁止／鼓励」这类语感换成可复算的计数。
词表与权重在 `pkb.domain.strength`，本文件只取数、只渲染，不改口径。

用法（统一走入口）
----
    run.py strength --week 2026-W52
    run.py strength --since 2026-12-21 --until 2026-12-27

读 `raw/articles/` 里 frontmatter「政策日期」落在窗口内的存档，取 `## 正文` 段
（不含附件原文）计分。恒 exit 0：这是取数，不是校验器；窗口内无存档会明说。
"""
import argparse
import datetime
import re

from pkb.core import ARTICLE_DIR, read, parse_fm
from pkb.domain import strength as words


def _window(args):
    if args.week:
        m = re.fullmatch(r'(\d{4})-W(\d{2})', args.week.strip())
        if not m:
            return None
        mon = datetime.date.fromisocalendar(int(m.group(1)), int(m.group(2)), 1)
        return mon.isoformat(), (mon + datetime.timedelta(days=6)).isoformat()
    if args.since and args.until:
        return args.since, args.until
    return None


def _body(text):
    """取 `## 正文` 到 `## 附件原文` 之间；没有正文标题就退回全文去 frontmatter。"""
    m = re.search(r'^## 正文\s*$', text, re.M)
    if not m:
        return text
    rest = text[m.end():]
    cut = re.search(r'^## 附件原文\s*$', rest, re.M)
    return rest[:cut.start()] if cut else rest


def collect(lo, hi):
    """返回窗口内 [(date, title, n_chars, counts, score)]，按日期、标题排序。"""
    rows = []
    for p in sorted(ARTICLE_DIR.glob('*.md')):
        txt = read(p, '')
        fm, _ = parse_fm(txt)
        d = str(fm.get('政策日期', '')).strip()
        if not (lo <= d <= hi):
            continue
        body = _body(txt)
        n = len(re.sub(r'\s', '', body))
        rows.append((d, p.stem, n, words.counts(body), words.score(body, n)))
    rows.sort(key=lambda r: (r[0], r[1]))
    return rows


def _render(lo, hi, rows):
    if not rows:
        print(f'{lo} ~ {hi} 窗口内无一手存档可计分（先跑 run.py fetch）。')
        return
    print(f'强度词典 {lo} ~ {hi}：{len(rows)} 份存档正文（字数＝去空白字符数；`*`＝正文不足 1500 字，实质在附件，分数不可比）')
    print(f'{"强度分":>7} {"禁/约/激/原":<14}{"字数":>7}  文件')
    tot = {t: 0 for t in words.ORDER}
    for d, name, n, c, s in rows:
        for t in tot:
            tot[t] += c[t]
        mark = '*' if n < 1500 else ' '
        cell = '/'.join(str(c[t]) for t in words.ORDER)
        print(f'{s:>7.1f} {cell:<14}{n:>7}{mark} {d} {name[:60]}')
    print('-' * 72)
    print('合计：' + '、'.join(f'{t} {tot[t]}' for t in words.ORDER))
    solid = [r for r in rows if r[2] >= 1500]
    if solid:
        ranked = sorted(solid, key=lambda r: r[4], reverse=True)
        print('正文完整（≥1500 字）可比：最高 ' + '；'.join(f'{r[1][:24]} {r[4]}' for r in ranked[:3])
              + ' ｜最低 ' + '；'.join(f'{r[1][:24]} {r[4]}' for r in ranked[-2:]))
    print('注：子串计数、不分语境（「不得」与「不得低于」各计一次），只可同批比较，不作法律定性。')


def run(argv=None):
    ap = argparse.ArgumentParser(description='强度词典：政策正文力度计分（粗筛）')
    ap.add_argument('--week', help='ISO 周，如 2026-W52')
    ap.add_argument('--since', help='起始日期 YYYY-MM-DD')
    ap.add_argument('--until', help='截止日期 YYYY-MM-DD')
    args = ap.parse_args(list(argv or []))
    win = _window(args)
    if not win:
        print('用法：run.py strength --week 2026-W52 或 --since YYYY-MM-DD --until YYYY-MM-DD')
        return 2
    _render(win[0], win[1], collect(win[0], win[1]))
    return 0
