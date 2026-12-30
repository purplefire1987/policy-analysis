#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""未决事项追踪表的口径：状态枚举与字段格式。

不导出到 `domain.__all__`：状态值「未出」是通用词，进了口径扫描词典会误伤普通文案。
使用方直接 `from pkb.domain import tracking`。
"""

# 状态四选一。第一项是登记默认值（未出），其余三项都要写证据或原因。
STATES = ('未出', '已出', '过期', '终结')
OPEN = STATES[0]

ID_PAT = r'^U-W\d{2}-\d{2}$'
MONTH_PAT = r'^\d{4}-\d{2}$'
WEEK_PAT = r'^W\d{2}$'
PLACEHOLDER = '—'
