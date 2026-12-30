#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""强度词典：计数、计分、正文截取（粗筛，数字只用于同批比较）。"""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from pkb.domain import strength as words  # noqa: E402
from pkb.actions.strength import _body  # noqa: E402


class TestStrength(unittest.TestCase):

    def test_四档各自计数(self):
        c = words.counts('禁止进入，应当备案，鼓励参与，稳妥推进')
        self.assertEqual(c['禁止'], 1)
        self.assertEqual(c['约束'], 1)
        self.assertEqual(c['激励'], 1)
        self.assertEqual(c['原则'], 1)

    def test_加权与千字归一(self):
        # 禁止 3×1 + 约束 2×1 = 5；1000 字 → 5.0
        self.assertEqual(words.score('不得超标准应当报备', 1000), 5.0)
        self.assertEqual(words.score('不得超标准应当报备', 0), 0.0)

    def test_正文只取正文段不含附件(self):
        txt = '# 标题\n\n## 正文\n\n禁止甲。\n\n## 附件原文\n\n鼓励乙。\n'
        self.assertIn('禁止甲', _body(txt))
        self.assertNotIn('鼓励乙', _body(txt))

    def test_无正文标题退回原文(self):
        txt = 'frontmatter 之外的一段：不得转租。'
        self.assertEqual(_body(txt), txt)


if __name__ == '__main__':
    unittest.main()
