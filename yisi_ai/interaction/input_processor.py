#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
忆思AI - 输入处理模块
负责基础的用户输入规范化。
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict


@dataclass
class ProcessedInput:
    """结构化后的输入结果。"""

    raw: str
    normalized: str
    entities: Dict[str, str]


class InputProcessor:
    """输入预处理器，提供规范化和交互辅助。"""

    def get_input(self, prompt: str) -> str:
        """读取用户输入，独立封装便于测试。"""
        return input(prompt)

    def process(self, text: str) -> ProcessedInput:
        """执行简单的文本预处理并抽取粗粒度实体。"""
        normalized = text.strip()
        entities: Dict[str, str] = {}

        # 粗粒度地识别姓名或常见占位词，后续可以根据需要扩展
        if any(token in normalized for token in ("我叫", "我是")):
            entities["self_reference"] = "user_identity"

        return ProcessedInput(raw=text, normalized=normalized, entities=entities)
