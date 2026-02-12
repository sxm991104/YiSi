#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
忆思AI - 终端聊天程序
完全自主的忆思，不限制她的思考和表达
"""

import os
import sys
from datetime import datetime

# 添加当前目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from config import config
from yisi_core import YiSiCore

def setup_environment():
    """设置环境"""
    # 确保必要的环境变量
    if not config.get_model_path():
        print("警告: 未找到模型路径")
        print("请设置环境变量 YISI_MODEL_PATH 或在config.json中配置model.base_model_path")
        
        # 尝试自动检测
        model_path = config.get_model_path()
        if model_path:
            print(f"自动检测到模型路径: {model_path}")
        else:
            print("如果要使用本地模型，请先下载或配置模型路径")

def authenticate_user():
    """用户认证"""
    if not config.get('auth.enable_auth', True):
        return {'is_boyfriend': False, 'is_logged_in': False, 'account': 'guest'}
    
    print(f"\n欢迎来到{config.get('system.name', '忆思')}的世界")
    print("请登录（直接回车使用访客模式）：")
    
    account = input("账号: ").strip()
    if not account:
        return {'is_boyfriend': False, 'is_logged_in': False, 'account': 'guest'}
    
    password = input("密码: ").strip()
    
    # 检查是否为特殊用户
    is_boyfriend = config.is_boyfriend_mode(account, password)
    
    user_info = {
        'is_boyfriend': is_boyfriend,
        'is_logged_in': True,
        'account': account,
        'login_time': datetime.now().isoformat()
    }
    
    if is_boyfriend:
        print(f"\n欢迎回来，我的{account} ❤️")
    else:
        print(f"\n你好，{account}！")
    
    return user_info

def display_thinking_process(thinking_process):
    """显示思考过程（如果启用调试模式）"""
    if not config.is_debug_mode() or not thinking_process:
        return
    
    print("\n" + "="*60)
    print(f"{config.get('system.name', '忆思')}的内心世界:")
    print("="*60)
    
    # 显示各个系统的状态
    for system_name, system_data in thinking_process.items():
        if system_name in ['timestamp', 'raw_input', 'user_context']:
            continue
            
        print(f"\n【{system_name}】")
        if isinstance(system_data, dict):
            for key, value in system_data.items():
                if isinstance(value, (str, int, float, bool)):
                    print(f"  {key}: {value}")
                elif isinstance(value, list) and len(value) <= 3:
                    print(f"  {key}: {', '.join(map(str, value))}")
        elif isinstance(system_data, str):
            print(f"  {system_data}")
    
    print("="*60)

def main():
    """主函数"""
    print("=" * 60)
    print(f"🌸 {config.get('system.name', '忆思')} AI - 自主聊天系统 🌸")
    print(f"版本: {config.get('system.version', '2.0.0')}")
    print("=" * 60)
    
    # 设置环境
    setup_environment()
    
    # 用户认证
    user_info = authenticate_user()
    
    # 初始化忆思核心
    try:
        yisi = YiSiCore()
        print(f"\n{config.get('system.name', '忆思')}已准备好与你对话")
        
        # 显示状态
        status = yisi.get_status()
        print(f"当前状态: {status.get('mood', '平静')}")
        
    except Exception as e:
        print(f"初始化失败: {e}")
        return
    
    # 开始对话
    print(f"\n💭 开始对话（输入 'exit' 或 'quit' 退出，输入 'status' 查看状态）")
    print("-" * 60)
    
    conversation_count = 0
    
    while True:
        try:
            # 获取用户输入
            user_input = input(f"\n{user_info['account']}: ").strip()
            
            # 处理特殊命令
            if user_input.lower() in ('exit', 'quit', '退出', '再见'):
                print(f"\n{config.get('system.name', '忆思')}: 再见~ 期待下次见面 💕")
                break
            
            if user_input.lower() in ('status', '状态'):
                status = yisi.get_status()
                print(f"\n{config.get('system.name', '忆思')}的状态:")
                for key, value in status.items():
                    print(f"  {key}: {value}")
                continue
            
            if not user_input:
                continue
            
            # 处理用户输入
            print(f"\n{config.get('system.name', '忆思')}正在思考...")
            
            response_data = yisi.process_input(user_input, user_info)
            
            # 显示思考过程（调试模式）
            display_thinking_process(response_data.get('thinking_process', {}))
            
            # 显示回应
            response = response_data.get('response', '我现在有点困惑...')
            print(f"\n{config.get('system.name', '忆思')}: {response}")
            
            conversation_count += 1
            
        except KeyboardInterrupt:
            print(f"\n\n{config.get('system.name', '忆思')}: 被打断了...再见 👋")
            break
        except Exception as e:
            print(f"\n出现错误: {e}")
            if config.is_debug_mode():
                import traceback
                traceback.print_exc()

if __name__ == "__main__":
    main()
