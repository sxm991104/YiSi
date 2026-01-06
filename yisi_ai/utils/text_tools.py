#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
忆思AI - 文本工具函数
"""

from __future__ import annotations

import re
from typing import List

_SENTENCE_DELIMITERS = re.compile(r"(?<=[。！？!?])")


def split_sentences(text: str) -> List[str]:
    """按照中英文常见句末符号拆分句子，保留符号。"""
    if not text:
        return []

    parts = [segment.strip() for segment in _SENTENCE_DELIMITERS.split(text) if segment.strip()]
    return parts if parts else [text]
