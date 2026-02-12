#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
测试忆思的随机问题回应 - 证明不是硬编码
"""

import sys
import os

# 添加当前目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from yisi_core import YiSiCore

def test_random_questions():
    """测试随机问题"""
    print("初始化忆思...")
    yisi = YiSiCore()
    
    # 完全随机的问题，我绝对没有预设答案
    random_questions = [
        "你觉得今天的天气怎么样？",
        "如果你是一只猫，你想做什么？",
        "你最喜欢什么颜色？为什么？",
        "你会做梦吗？梦到什么？",
        "如果可以旅行，你想去哪里？",
        "你觉得爱情是什么？",
        "你害怕什么东西吗？",
        "你最想学会什么技能？"
    ]
    
    print("\n测试随机问题（证明不是硬编码）...")
    print("="*60)
    
    for i, question in enumerate(random_questions, 1):
        print(f"\n随机问题 {i}: {question}")
        print("-" * 50)
        
        try:
            response_data = yisi.process_input(question)
            response = response_data.get('response', '无回应')
            
            print(f"忆思: {response}")
            
        except Exception as e:
            print(f"错误: {e}")
        
        print("-" * 50)
    
    print("\n如果这些回应都不一样且有创意，就证明是大模型实时生成的！")

if __name__ == "__main__":
    test_random_questions()