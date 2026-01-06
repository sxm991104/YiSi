#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""忆思AI - 控制台用户界面（精简包装）

早期版本在此实现了一整套与 InteractionController 重复的意图、情感
和回答生成逻辑。为避免两套行为不一致，现在将 ConsoleUI 精简为
对 InteractionController 的简单封装，统一由控制器负责对话流程。
"""

from __future__ import annotations

from yisi_ai.interaction.interaction_controller import InteractionController


class ConsoleUI:
    """兼容旧入口的控制台 UI 包装类。"""

    def __init__(self) -> None:
        self._controller = InteractionController()

    def start(self) -> None:
        """启动交互控制器主循环。"""
        self._controller.run()
