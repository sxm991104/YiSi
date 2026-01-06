"""自适应对话分析模块

让忆思通过学习来理解对话类型，而不是依赖硬编码规则。
"""

import os
import json
import re
from typing import Dict, List, Tuple, Any
import numpy as np
from collections import defaultdict, Counter

class AdaptiveConversationAnalyzer:
    """自适应对话分析器，通过学习来理解对话类型"""

    def __init__(self, model_path="adaptive_conversation_model.json"):
        self.model_path = model_path
        self.conversation_examples = defaultdict(list)  # 按类型存储对话示例
        self.word_patterns = defaultdict(Counter)  # 记录词汇与对话类型的关联
        self.sequence_patterns = defaultdict(list)  # 记录词序模式
        self.context_memory = []  # 短期对话上下文记忆
        self.load_model()

    def load_model(self):
        """加载已有的学习模型"""
        if os.path.exists(self.model_path):
            try:
                with open(self.model_path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    self.conversation_examples = defaultdict(list, data.get("examples", {}))
                    self.word_patterns = defaultdict(Counter, data.get("word_patterns", {}))
                    self.sequence_patterns = defaultdict(list, data.get("sequence_patterns", {}))
                    print(f"[自适应分析器] 已加载学习模型，包含 {sum(len(v) for v in self.conversation_examples.values())} 个对话示例")
            except Exception as e:
                print(f"[警告] 加载自适应模型失败: {e}")

    def save_model(self):
        """保存学习模型"""
        try:
            data = {
                "examples": dict(self.conversation_examples),
                "word_patterns": dict(self.word_patterns),
                "sequence_patterns": dict(self.sequence_patterns)
            }
            # 确保目录存在
            model_dir = os.path.dirname(self.model_path)
            if model_dir and not os.path.exists(model_dir):
                os.makedirs(model_dir, exist_ok=True)
            with open(self.model_path, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            print(f"[自适应分析器] 模型已保存到 {self.model_path}")
        except Exception as e:
            print(f"[警告] 保存自适应模型失败: {e}")

    def analyze_conversation_type(self, user_input: str) -> Dict[str, Any]:
        """通过学习到的模式分析对话类型，而不是硬编码规则"""
        if not user_input:
            return {"conversation_type": "未知", "confidence": 0.0, "reasoning": "空输入"}

        # 预处理文本
        text = user_input.strip()
        words = re.findall(r"[一-龥a-zA-Z0-9]+", text)

        # 如果没有任何已知模式，回退到基本分析
        if not self._has_sufficient_patterns():
            return self._basic_analysis(text, words)

        # 使用学习到的模式进行分析
        type_scores = self._calculate_type_scores(text, words)

        # 获取最高分的类型
        if type_scores:
            best_type, score = max(type_scores.items(), key=lambda x: x[1])
            confidence = min(0.95, score / 10.0)  # 归一化置信度

            # 记录上下文
            self.context_memory.append({
                "input": text,
                "type": best_type,
                "confidence": confidence,
                "timestamp": self._get_timestamp()
            })
            if len(self.context_memory) > 10:  # 保持短期记忆窗口
                self.context_memory.pop(0)

            return {
                "conversation_type": best_type,
                "confidence": confidence,
                "reasoning": f"基于学习模式分析，得分: {score:.2f}",
                "alternatives": sorted(type_scores.items(), key=lambda x: x[1], reverse=True)[:3]
            }

        # 如果没有匹配的模式，返回未知
        return {"conversation_type": "未知", "confidence": 0.0, "reasoning": "未找到匹配模式"}

    def _has_sufficient_patterns(self) -> bool:
        """检查是否有足够的学习模式"""
        total_examples = sum(len(v) for v in self.conversation_examples.values())
        return total_examples >= 3  # 降低阈值，只需要3个示例即可启用学习模式

    def _basic_analysis(self, text: str, words: List[str]) -> Dict[str, Any]:
        """基本分析，作为学习不足时的回退方案"""
        # 简单关键词检测
        question_words = ["什么", "谁", "哪里", "为什么", "怎么", "如何", "吗", "呢", "？", "几", "多少", "何时"]
        is_question = any(word in text for word in question_words)

        greeting_words = ["你好", "嗨", "哈喽", "早上好", "晚上好", "下午好", "再见", "拜拜"]
        is_greeting = any(word in text for word in greeting_words)

        # 基本情感检测
        positive_words = ["开心", "高兴", "快乐", "兴奋", "喜欢", "爱", "棒", "好", "赞", "优秀", "完美"]
        negative_words = ["难过", "伤心", "生气", "愤怒", "郁闷", "讨厌", "恨", "糟糕", "差", "失败", "失望"]

        emotion = None
        emotion_type = None
        for word in words:
            if word in positive_words:
                emotion = word
                emotion_type = "积极"
                break
            elif word in negative_words:
                emotion = word
                emotion_type = "消极"
                break

        # 确定对话类型
        if is_question:
            conv_type = "信息查询"
        elif is_greeting:
            conv_type = "问候"
        elif emotion:
            conv_type = f"情感表达({emotion_type})" if emotion_type else "情感表达"
        else:
            conv_type = "闲聊"

        return {
            "conversation_type": conv_type,
            "confidence": 0.5,  # 基本分析置信度较低
            "reasoning": "使用基本规则分析",
            "word_count": len(words),
            "is_question": is_question,
            "emotion": emotion
        }

    def _calculate_type_scores(self, text: str, words: List[str]) -> Dict[str, float]:
        """基于学习到的模式计算各对话类型的得分"""
        type_scores = defaultdict(float)

        # 1. 基于词汇模式得分
        for word in words:
            for conv_type, count in self.word_patterns[word].items():
                type_scores[conv_type] += count * 0.5

        # 2. 基于词序模式得分
        for i, word in enumerate(words):
            for j in range(i+1, min(i+4, len(words))):  # 检查3词序列
                seq = " ".join(words[i:j+1])
                for conv_type, examples in self.sequence_patterns.items():
                    if any(seq in ex["sequence"] for ex in examples):
                        type_scores[conv_type] += 2.0

        # 3. 基于上下文连贯性得分
        if self.context_memory:
            last_type = self.context_memory[-1]["type"]
            for conv_type in type_scores:
                # 如果与上一轮对话类型相同，略微降低分数（鼓励多样性）
                if conv_type == last_type:
                    type_scores[conv_type] *= 0.9

        # 4. 基于示例相似度得分
        for conv_type, examples in self.conversation_examples.items():
            for ex in examples:
                similarity = self._calculate_similarity(text, ex["input"])
                if similarity > 0.3:  # 只考虑有一定相似度的
                    type_scores[conv_type] += similarity * 3.0

        return type_scores

    def _calculate_similarity(self, text1: str, text2: str) -> float:
        """计算两个文本的相似度"""
        words1 = set(re.findall(r"[一-龥a-zA-Z0-9]+", text1.lower()))
        words2 = set(re.findall(r"[一-龥a-zA-Z0-9]+", text2.lower()))

        if not words1 or not words2:
            return 0.0

        intersection = len(words1 & words2)
        union = len(words1 | words2)
        return intersection / union if union > 0 else 0.0

    def _get_timestamp(self) -> str:
        """获取当前时间戳"""
        from datetime import datetime
        return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    def learn_from_feedback(self, user_input: str, ai_response: str, feedback: str, correct_type: str = None):
        """从用户反馈中学习"""
        # 预处理输入
        text = user_input.strip()
        words = re.findall(r"[一-龥a-zA-Z0-9]+", text)

        # 如果用户提供了正确的对话类型，直接使用
        if correct_type:
            conv_type = correct_type
        else:
            # 否则尝试从反馈中推断
            conv_type = self._infer_type_from_feedback(feedback)

        if not conv_type:
            print("[学习] 无法从反馈中确定对话类型")
            return

        # 添加到示例库
        self.conversation_examples[conv_type].append({
            "input": text,
            "response": ai_response,
            "feedback": feedback,
            "timestamp": self._get_timestamp()
        })

        # 更新词汇模式
        for word in words:
            self.word_patterns[word][conv_type] += 1

        # 更新词序模式
        for i, word in enumerate(words):
            for j in range(i+1, min(i+4, len(words))):
                seq = " ".join(words[i:j+1])
                self.sequence_patterns[conv_type].append({
                    "sequence": seq,
                    "count": 1,
                    "timestamp": self._get_timestamp()
                })

        # 保存学习模型
        self.save_model()
        print(f"[学习] 已添加新示例到 {conv_type} 类型")

    def _infer_type_from_feedback(self, feedback: str) -> str:
        """从反馈中推断对话类型"""
        feedback_lower = feedback.lower()

        # 简单关键词匹配推断类型
        type_keywords = {
            "信息查询": ["回答", "问题", "信息", "告诉", "解释"],
            "请求帮助": ["帮助", "解决", "协助", "支持"],
            "情感表达(积极)": ["开心", "高兴", "积极", "热情"],
            "情感表达(消极)": ["安慰", "难过", "理解", "支持"],
            "问候": ["打招呼", "问候", "你好"],
            "分享陈述": ["分享", "讨论", "交流", "聊天"],
            "闲聊": ["随意", "自然", "轻松"]
        }

        type_scores = {}
        for conv_type, keywords in type_keywords.items():
            score = sum(1 for kw in keywords if kw in feedback_lower)
            if score > 0:
                type_scores[conv_type] = score

        if type_scores:
            return max(type_scores.items(), key=lambda x: x[1])[0]
        return None
