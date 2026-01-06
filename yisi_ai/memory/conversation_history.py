#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
忆思AI - 对话历史管理
维护交互日志，便于调试与后续记忆扩展。
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import List


@dataclass
class ConversationTurn:
    """单轮对话信息。"""

    user_input: str
    ai_response: str
    intent: str
    emotion: str
    context_snapshot: dict


@dataclass
class ConversationHistory:
    """对话历史记录器。"""

    exchanges: List[ConversationTurn] = field(default_factory=list)

    def add_exchange(self, user_input: str, ai_response: str, intent: str, emotion: str, context: dict | None = None) -> None:
        """记录一次对话轮次。"""
        snapshot = dict(context or {})
        self.exchanges.append(
            ConversationTurn(
                user_input=user_input,
                ai_response=ai_response,
                intent=intent,
                emotion=emotion,
                context_snapshot=snapshot,
            )
        )

    def last(self) -> ConversationTurn | None:
        """返回最近一轮对话。"""
        return self.exchanges[-1] if self.exchanges else None
