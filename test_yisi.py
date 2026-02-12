#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
测试忆思的自主回应
"""

import sys
import os

# 添加当前目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from yisi_core import YiSiCore

def test_yisi():
    """测试忆思"""
    print("初始化忆思...")
    yisi = YiSiCore()
    
    # 测试问题
    test_questions = [
        "下午好呀，忆思",
        "你叫什么名字？",
        "你知道你是谁开发的吗？",
        "你是阿里云的产品吗？"
    ]
    
    print("\n开始测试...")
    print("="*60)
    
    for i, question in enumerate(test_questions, 1):
        print(f"\n测试 {i}: {question}")
        print("-" * 40)
        
        try:
            response_data = yisi.process_input(question)
            response = response_data.get('response', '无回应')
            
            print(f"忆思: {response}")
            
            # 显示思考过程（简化版）
            thinking = response_data.get('thinking_process', {})
            if 'thoughts' in thinking:
                thoughts = thinking['thoughts']
                if isinstance(thoughts, dict):
                    print(f"理解: {thoughts.get('understanding', '无')}")
                    print(f"感受: {thoughts.get('feeling', '无')}")
            
        except Exception as e:
            print(f"错误: {e}")
        
        print("-" * 40)
    
    print("\n测试完成！")

if __name__ == "__main__":
    test_yisi()