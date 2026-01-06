#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
忆思AI - 输出格式化模块
美化输出内容
"""

import time
import re
from yisi_ai.utils.text_tools import split_sentences

class OutputFormatter:
    """输出格式化器类"""

    def __init__(self):
        """初始化输出格式化器"""
        # 情感延迟由用户交互学习
        self.emotion_delays = {}

        # 关键词高亮配置由用户交互学习
        self.highlight_config = {}

    def display(self, message, delay=0.03):
        """显示消息，支持打字机效果"""
        if not message:
            return

        # 分句处理
        sentences = split_sentences(message)

        for sentence in sentences:
            # 根据情感调整延迟
            current_delay = self._get_emotion_delay(sentence)

            # 打字机效果
            for char in sentence:
                print(char, end='', flush=True)
                time.sleep(current_delay)

            # 句子间稍作停顿
            time.sleep(delay * 2)

        # 换行
        print()

    def format_response(self, text, emotion=None):
        """格式化回答文本"""
        if not text:
            return ""

        # 1. 高亮关键词
        text = self.highlight_keywords(text)

        # 2. 根据情感调整表达
        if emotion:
            text = self._adjust_for_emotion(text, emotion)

        # 3. 添加格式化标记
        text = self._add_formatting(text)

        return text

    def highlight_keywords(self, text):
        """高亮关键词（自学习）"""
        for category, keywords in self.highlight_config.items():
            for keyword in keywords:
                if keyword in text:
                    text = text.replace(keyword, f"[{keyword}]")
        return text

    def _get_emotion_delay(self, text):
        """根据文本情感获取延迟时间（自学习）"""
        for emotion, delay in self.emotion_delays.items():
            if emotion in text:
                return delay
        # 未知情感时直接使用默认语速，不再打断对话向用户提问
        return 0.03

    def _adjust_for_emotion(self, text, emotion):
        """根据情感调整文本表达（自学习）"""
        # 现阶段不再在对话过程中向用户请求配置，保持输出原样
        return text

    def _add_formatting(self, text):
        """添加格式化标记"""
        # 确保标点符号前没有空格
        text = re.sub(r'\s+([，。！？；：])', r'\1', text)

        # 确保括号前后有空格（中文不需要）
        # text = re.sub(r'([\[\{（])([^\s])', r'\1 \2', text)
        # text = re.sub(r'([^\s])([\]\})）])', r'\1 \2', text)

        return text
