#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
忆思AI - 主程序入口
"""

from yisi_ai.interaction.interaction_controller import InteractionController

def main():
    """主函数"""
    print("=" * 50)
    print("欢迎使用忆思AI")
    print("=" * 50)

    # 创建并运行交互控制器
    controller = InteractionController()
    controller.run()

if __name__ == "__main__":
    main()
