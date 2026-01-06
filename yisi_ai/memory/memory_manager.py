#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
忆思AI - 记忆上下文管理
提供会话上下文的读写能力。
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict


@dataclass
class MemoryContext:
    """运行时上下文状态。"""

    user_input: str = ""
    ai_response: str = ""
    intent: str = "greeting"
    emotion: str = "neutral"
    entities: Dict[str, Any] = field(default_factory=dict)
    interaction_count: int = 0


class MemoryManager:
    """简易记忆管理器。"""

    def __init__(self) -> None:
        self._context = MemoryContext()

    def update_context(self, *, user_input: str, ai_response: str, intent: str, emotion: str, entities: Dict[str, Any] | None = None) -> None:
        """更新当前对话上下文。"""
        self._context.user_input = user_input
        self._context.ai_response = ai_response
        self._context.intent = intent
        self._context.emotion = emotion
        if entities is not None:
            self._context.entities = dict(entities)
        if user_input:
            self._context.interaction_count += 1

    def get_context(self) -> Dict[str, Any]:
        """提供上下文的浅拷贝，避免外部直接修改内部状态。"""
        return {
            "user_input": self._context.user_input,
            "ai_response": self._context.ai_response,
            "intent": self._context.intent,
            "emotion": self._context.emotion,
            "entities": dict(self._context.entities),
            "conversation_length": self._context.interaction_count,
            "is_first_interaction": self._context.interaction_count == 0,
            "no_response_count": 0,
            "user_wants_to_end": False,
        }
