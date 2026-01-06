#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""忆思AI - 程序主入口

包内入口与项目根入口保持一致，统一走 InteractionController，
从而始终使用大模型版忆思（Qwen + LoRA）。
"""

from yisi_ai.interaction.interaction_controller import InteractionController


def main():
    """主函数：启动忆思AI交互循环"""
    controller = InteractionController()
    controller.run()

if __name__ == "__main__":
    main()
