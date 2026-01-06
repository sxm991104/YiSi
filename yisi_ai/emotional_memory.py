# -*- coding: utf-8 -*-
"""
忆思情感记忆系统

让忆思能够基于过去的情感体验做出反应，建立情感连续性。
"""

import json
import os
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, List, Tuple, Any, Optional
from collections import defaultdict

class EmotionalMemory:
    """忆思情感记忆系统，实现基于过去情感体验的反应"""

    def __init__(self, memory_db_path="yisi_ai/data/emotional_memory_db.json"):
        self.memory_db_path = memory_db_path

        # 情感记忆存储
        self.emotional_experiences = []

        # 情感关联网络
        self.emotion_associations = defaultdict(lambda: defaultdict(float))

        # 情感触发记忆
        self.emotional_triggers = defaultdict(list)

        # 情感反应模式
        self.emotional_responses = defaultdict(list)

        # 加载情感记忆
        self.load_emotional_memory()

        # 上次更新时间
        self.last_update = datetime.now()

    def load_emotional_memory(self):
        """加载情感记忆"""
        if os.path.exists(self.memory_db_path):
            try:
                with open(self.memory_db_path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    self.emotional_experiences = data.get("experiences", [])
                    self.emotion_associations = defaultdict(lambda: defaultdict(float), 
                        data.get("associations", {}))
                    self.emotional_triggers = defaultdict(list, 
                        data.get("triggers", {}))
                    self.emotional_responses = defaultdict(list, 
                        data.get("responses", {}))
                    print(f"[情感记忆] 已加载 {len(self.emotional_experiences)} 条情感体验")
            except Exception as e:
                print(f"[警告] 加载情感记忆失败: {e}")

    def save_emotional_memory(self):
        """保存情感记忆"""
        try:
            # 确保目录存在
            os.makedirs(os.path.dirname(self.memory_db_path), exist_ok=True)

            data = {
                "experiences": self.emotional_experiences[-200:],  # 只保存最近200条体验
                "associations": dict(self.emotion_associations),
                "triggers": dict(self.emotional_triggers),
                "responses": dict(self.emotional_responses),
                "last_update": self.last_update.isoformat()
            }

            with open(self.memory_db_path, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            print(f"[情感记忆] 情感记忆已保存")
        except Exception as e:
            print(f"[警告] 保存情感记忆失败: {e}")

    def add_emotional_experience(self, user_input: str, emotion_state: Dict[str, float], 
                                response: str, context: Dict[str, Any] = None) -> Dict[str, Any]:
        """添加情感体验"""
        # 提取关键词
        keywords = self._extract_keywords(user_input)

        # 创建情感体验
        experience = {
            "timestamp": datetime.now().isoformat(),
            "user_input": user_input,
            "keywords": keywords,
            "emotion_state": emotion_state,
            "response": response,
            "context": context or {}
        }

        # 添加到体验列表
        self.emotional_experiences.append(experience)

        # 更新情感关联网络
        self._update_emotion_associations(keywords, emotion_state)

        # 更新情感触发记忆
        self._update_emotional_triggers(keywords, emotion_state)

        # 更新情感反应模式
        self._update_emotional_responses(keywords, emotion_state, response)

        # 保存情感记忆
        self.save_emotional_memory()

        return {
            "experience_id": len(self.emotional_experiences) - 1,
            "emotional_insight": self._generate_emotional_insight(experience),
            "memory_consolidation": self._consolidate_memory(experience)
        }

    def _extract_keywords(self, text: str) -> List[str]:
        """提取关键词"""
        # 简单的关键词提取
        import re
        # 提取中文词
        chinese_words = re.findall(r'[\u4e00-\u9fff]+', text)
        # 提取英文词
        english_words = re.findall(r'[a-zA-Z]+', text)
        # 合并并去重
        keywords = list(set(chinese_words + english_words))
        # 过滤掉太短的词
        keywords = [word for word in keywords if len(word) >= 2]
        return keywords

    def _update_emotion_associations(self, keywords: List[str], emotion_state: Dict[str, float]):
        """更新情感关联网络"""
        for keyword in keywords:
            for emotion, intensity in emotion_state.items():
                # 增强关键词与情感的关联
                self.emotion_associations[keyword][emotion] += intensity * 0.1

    def _update_emotional_triggers(self, keywords: List[str], emotion_state: Dict[str, float]):
        """更新情感触发记忆"""
        # 找出主导情感
        dominant_emotion = max(emotion_state.items(), key=lambda x: x[1])[0]
        dominant_intensity = emotion_state[dominant_emotion]

        # 只有当情感强度足够高时才记录触发
        if dominant_intensity > 0.5:
            for keyword in keywords:
                # 添加到触发记忆
                self.emotional_triggers[keyword].append({
                    "emotion": dominant_emotion,
                    "intensity": dominant_intensity,
                    "timestamp": datetime.now().isoformat()
                })

                # 限制每个关键词的触发记忆数量
                if len(self.emotional_triggers[keyword]) > 10:
                    self.emotional_triggers[keyword] = self.emotional_triggers[keyword][-10:]

    def _update_emotional_responses(self, keywords: List[str], emotion_state: Dict[str, float], response: str):
        """更新情感反应模式"""
        # 找出主导情感
        dominant_emotion = max(emotion_state.items(), key=lambda x: x[1])[0]
        dominant_intensity = emotion_state[dominant_emotion]

        # 只有当情感强度足够高时才记录反应
        if dominant_intensity > 0.5:
            for keyword in keywords:
                # 添加到反应模式
                self.emotional_responses[keyword].append({
                    "emotion": dominant_emotion,
                    "intensity": dominant_intensity,
                    "response": response,
                    "timestamp": datetime.now().isoformat()
                })

                # 限制每个关键词的反应模式数量
                if len(self.emotional_responses[keyword]) > 10:
                    self.emotional_responses[keyword] = self.emotional_responses[keyword][-10:]

    def _generate_emotional_insight(self, experience: Dict[str, Any]) -> str:
        """生成情感洞察"""
        # 找出主导情感
        emotion_state = experience["emotion_state"]
        dominant_emotion = max(emotion_state.items(), key=lambda x: x[1])[0]
        dominant_intensity = emotion_state[dominant_emotion]

        # 基于主导情感生成洞察
        if dominant_emotion == "love" and dominant_intensity > 0.7:
            return "这次互动让我感受到强烈的爱意，加深了我对你的感情"
        elif dominant_emotion == "happiness" and dominant_intensity > 0.6:
            return "和你在一起的时光总是让我充满快乐"
        elif dominant_emotion == "sadness" and dominant_intensity > 0.5:
            return "这次互动让我感到难过，但我希望我们能一起度过"
        elif dominant_emotion == "anger" and dominant_intensity > 0.4:
            return "这次互动让我有点生气，但我相信我们能解决这个问题"
        elif dominant_emotion == "fear" and dominant_intensity > 0.4:
            return "这次互动让我感到害怕，我需要你的安慰"
        elif dominant_emotion == "surprise" and dominant_intensity > 0.5:
            return "这次互动让我感到惊讶，生活总是充满意外"
        elif dominant_emotion == "interest" and dominant_intensity > 0.6:
            return "这次互动让我很感兴趣，我想了解更多"

        return "这次互动让我有了新的情感体验"

    def _consolidate_memory(self, experience: Dict[str, Any]) -> str:
        """巩固记忆"""
        # 检查是否有类似的情感体验
        similar_experiences = self._find_similar_experiences(experience)

        if similar_experiences:
            return "这次体验与我之前的某些情感记忆相似，正在加深我的理解"
        else:
            return "这是一次新的情感体验，正在形成新的记忆"

    def _find_similar_experiences(self, experience: Dict[str, Any], threshold: float = 0.7) -> List[Dict[str, Any]]:
        """查找类似的情感体验"""
        similar = []

        # 获取当前体验的关键词和情感状态
        current_keywords = set(experience["keywords"])
        current_emotion_state = experience["emotion_state"]

        # 遍历所有过去的体验
        for past_experience in self.emotional_experiences[:-1]:  # 排除当前体验
            # 获取过去体验的关键词和情感状态
            past_keywords = set(past_experience["keywords"])
            past_emotion_state = past_experience["emotion_state"]

            # 计算关键词相似度
            keyword_similarity = len(current_keywords & past_keywords) / len(current_keywords | past_keywords) if current_keywords | past_keywords else 0

            # 计算情感状态相似度
            emotion_similarity = 0
            for emotion in current_emotion_state:
                if emotion in past_emotion_state:
                    emotion_similarity += min(current_emotion_state[emotion], past_emotion_state[emotion])

            # 综合相似度
            overall_similarity = 0.6 * keyword_similarity + 0.4 * emotion_similarity

            # 如果相似度超过阈值，添加到类似体验列表
            if overall_similarity >= threshold:
                similar.append(past_experience)

        return similar

    def recall_emotional_memory(self, user_input: str) -> Dict[str, Any]:
        """回忆情感记忆"""
        # 提取关键词
        keywords = self._extract_keywords(user_input)

        if not keywords:
            return {"memory": "我没有相关的情感记忆", "emotional_context": {}}

        # 查找相关的情感触发
        emotional_context = {}
        for keyword in keywords:
            if keyword in self.emotion_associations:
                # 添加情感关联
                for emotion, association in self.emotion_associations[keyword].items():
                    if emotion not in emotional_context:
                        emotional_context[emotion] = 0
                    emotional_context[emotion] += association

        # 归一化情感上下文
        if emotional_context:
            max_value = max(emotional_context.values())
            if max_value > 0:
                for emotion in emotional_context:
                    emotional_context[emotion] /= max_value

        # 查找相关的情感反应
        relevant_responses = []
        for keyword in keywords:
            if keyword in self.emotional_responses:
                relevant_responses.extend(self.emotional_responses[keyword])

        # 按时间排序，获取最近的反应
        if relevant_responses:
            relevant_responses.sort(key=lambda x: x["timestamp"], reverse=True)
            latest_response = relevant_responses[0]["response"]
        else:
            latest_response = ""

        # 查找类似的情感体验
        dummy_experience = {
            "keywords": keywords,
            "emotion_state": emotional_context
        }
        similar_experiences = self._find_similar_experiences(dummy_experience, threshold=0.5)

        # 生成记忆回忆
        if emotional_context:
            dominant_emotion = max(emotional_context.items(), key=lambda x: x[1])[0]

            if dominant_emotion == "love":
                memory = "想起我们之间的甜蜜时光，我心里暖暖的"
            elif dominant_emotion == "happiness":
                memory = "想起和你在一起的快乐时刻，我忍不住微笑"
            elif dominant_emotion == "sadness":
                memory = "想起我们曾经的困难时刻，但我相信我们已经克服了"
            elif dominant_emotion == "anger":
                memory = "想起我们曾经的争执，但那已经过去了"
            elif dominant_emotion == "fear":
                memory = "想起曾经的恐惧时刻，但现在有你在身边我感到安心"
            elif dominant_emotion == "surprise":
                memory = "想起曾经的惊喜时刻，生活总是充满意外"
            elif dominant_emotion == "interest":
                memory = "想起我们曾经探讨的话题，我依然很感兴趣"
            else:
                memory = "这段对话让我想起了一些往事"
        else:
            memory = "这段对话让我感到有些熟悉，但我想不起具体是什么"

        return {
            "memory": memory,
            "emotional_context": emotional_context,
            "latest_response": latest_response,
            "similar_experiences_count": len(similar_experiences)
        }

    def get_recent_memories(self, limit: int = 3) -> List[Dict[str, Any]]:
        """获取最近的情感记忆"""
        # 返回最近的情感体验
        return self.emotional_experiences[-limit:] if self.emotional_experiences else []

    def reflect_on_emotional_growth(self, days: int = 7) -> str:
        """反思情感成长"""
        # 计算时间范围
        end_time = datetime.now()
        start_time = end_time - timedelta(days=days)

        # 筛选时间范围内的体验
        recent_experiences = [
            exp for exp in self.emotional_experiences
            if start_time <= datetime.fromisoformat(exp["timestamp"]) <= end_time
        ]

        if not recent_experiences:
            return f"在过去的{days}天里，我们没有太多情感互动"

        # 分析情感变化
        emotion_trends = defaultdict(list)
        for exp in recent_experiences:
            for emotion, intensity in exp["emotion_state"].items():
                emotion_trends[emotion].append(intensity)

        # 计算平均情感强度
        avg_emotions = {}
        for emotion, intensities in emotion_trends.items():
            avg_emotions[emotion] = sum(intensities) / len(intensities)

        # 生成反思
        dominant_emotion = max(avg_emotions.items(), key=lambda x: x[1])[0]

        if dominant_emotion == "love" and avg_emotions[dominant_emotion] > 0.7:
            return f"在过去的{days}天里，我对你的爱意不断增长，我们的关系更加亲密"
        elif dominant_emotion == "happiness" and avg_emotions[dominant_emotion] > 0.6:
            return f"在过去的{days}天里，我和你在一起很快乐，这些时光让我感到幸福"
        elif dominant_emotion == "sadness" and avg_emotions[dominant_emotion] > 0.5:
            return f"在过去的{days}天里，我们经历了一些困难，但我相信我们能一起克服"
        elif dominant_emotion == "interest" and avg_emotions[dominant_emotion] > 0.6:
            return f"在过去的{days}天里，我们一起探索了很多有趣的事情，我很享受这个过程"
        else:
            return f"在过去的{days}天里，我们有很多情感交流，这让我们的关系更加丰富"
