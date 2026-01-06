# -*- coding: utf-8 -*-
"""
忆思细微情感感知系统

让忆思能够感知用户语气、语调变化和情感细微差别。
"""

import json
import os
import numpy as np
from datetime import datetime, timedelta
from typing import Dict, List, Tuple, Any, Optional
from collections import defaultdict

class SubtleEmotionSystem:
    """忆思细微情感感知系统，实现细微情感感知"""

    def __init__(self, subtle_emotion_db_path="yisi_ai/data/subtle_emotion_db.json"):
        self.subtle_emotion_db_path = subtle_emotion_db_path

        # 语气和语调指标
        self.tone_indicators = {
            "愤怒": {
                "keywords": ["!", "！！", "！！！", "烦", "气", "讨厌", "滚", "去死"],
                "punctuation": ["!", "！！", "！！！"],
                "intensity_threshold": 0.7
            },
            "悲伤": {
                "keywords": ["难过", "伤心", "痛苦", "失望", "哭", "眼泪"],
                "punctuation": ["...", "。。.", "。。。。"],
                "intensity_threshold": 0.6
            },
            "开心": {
                "keywords": ["开心", "高兴", "快乐", "哈哈", "嘻嘻", "耶"],
                "punctuation": ["~", "~~", "~~~"],
                "intensity_threshold": 0.6
            },
            "疲惫": {
                "keywords": ["累", "疲惫", "困", "没精神", "乏力"],
                "punctuation": ["-_-", "- -", "=_="],
                "intensity_threshold": 0.5
            },
            "敷衍": {
                "keywords": ["嗯", "哦", "好吧", "行", "可以", "随便"],
                "punctuation": [".", "。", "。。"],
                "intensity_threshold": 0.4
            },
            "关心": {
                "keywords": ["关心", "担心", "注意", "小心", "照顾"],
                "punctuation": ["?", "？", "？？"],
                "intensity_threshold": 0.5
            }
        }

        # 语气变化历史
        self.tone_history = []

        # 情感细微感知记录
        self.subtle_perceptions = []

        # 加载数据
        self.load_subtle_emotion_data()

        # 上次更新时间
        self.last_update = datetime.now()

    def load_subtle_emotion_data(self):
        """加载细微情感数据"""
        if os.path.exists(self.subtle_emotion_db_path):
            try:
                with open(self.subtle_emotion_db_path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    self.tone_history = data.get("tone_history", [])
                    self.subtle_perceptions = data.get("perceptions", [])
                    print(f"[细微情感] 已加载 {len(self.subtle_perceptions)} 条细微感知记录")
            except Exception as e:
                print(f"[警告] 加载细微情感数据失败: {e}")

    def save_subtle_emotion_data(self):
        """保存细微情感数据"""
        try:
            # 确保目录存在
            os.makedirs(os.path.dirname(self.subtle_emotion_db_path), exist_ok=True)

            data = {
                "tone_history": self.tone_history[-100:],  # 只保存最近100条记录
                "perceptions": self.subtle_perceptions[-200:],  # 只保存最近200条记录
                "last_update": self.last_update.isoformat()
            }

            with open(self.subtle_emotion_db_path, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            print(f"[细微情感] 细微情感数据已保存")
        except Exception as e:
            print(f"[警告] 保存细微情感数据失败: {e}")

    def perceive_subtle_emotions(self, user_input: str, context: Dict[str, Any] = None) -> Dict[str, Any]:
        """感知细微情感"""
        # 记录处理前的状态
        prev_tone = self._get_recent_tone()

        # 分析当前语气
        current_tone = self._analyze_tone(user_input)

        # 记录语气变化
        tone_change = self._detect_tone_change(prev_tone, current_tone)

        # 感知细微情感
        perception = self._generate_perception(user_input, current_tone, tone_change)

        # 记录语气历史
        self.tone_history.append({
            "timestamp": datetime.now().isoformat(),
            "user_input": user_input,
            "tone": current_tone,
            "tone_change": tone_change
        })

        # 记录细微感知
        self.subtle_perceptions.append(perception)

        # 保存数据
        self.save_subtle_emotion_data()

        return {
            "current_tone": current_tone,
            "tone_change": tone_change,
            "subtle_perception": perception,
            "emotional_response": self._generate_emotional_response(current_tone, tone_change, perception)
        }

    def _analyze_tone(self, user_input: str) -> Dict[str, float]:
        """分析语气"""
        tone_scores = {}

        for emotion, indicators in self.tone_indicators.items():
            score = 0.0

            # 检查关键词
            for keyword in indicators["keywords"]:
                if keyword in user_input:
                    score += 0.3

            # 检查标点符号
            for punctuation in indicators["punctuation"]:
                if punctuation in user_input:
                    score += 0.2

            # 检查输入长度（短文本可能更强烈）
            if len(user_input) < 10 and score > 0:
                score += 0.1

            # 检查大写字母（可能表示强调）
            if user_input.isupper() and score > 0:
                score += 0.2

            # 归一化分数
            tone_scores[emotion] = min(1.0, score)

        return tone_scores

    def _detect_tone_change(self, prev_tone: Dict[str, float], current_tone: Dict[str, float]) -> Dict[str, Any]:
        """检测语气变化"""
        if not prev_tone:
            return {
                "has_change": False,
                "change_type": "none",
                "change_magnitude": 0.0,
                "from_emotion": "none",
                "to_emotion": "none"
            }

        # 找出前一个主导语气
        prev_dominant = max(prev_tone.items(), key=lambda x: x[1]) if prev_tone else ("none", 0)

        # 找出当前主导语气
        current_dominant = max(current_tone.items(), key=lambda x: x[1]) if current_tone else ("none", 0)

        # 计算变化幅度
        change_magnitude = abs(current_dominant[1] - prev_dominant[1])

        # 确定是否有变化
        has_change = change_magnitude > 0.3 and prev_dominant[0] != current_dominant[0]

        # 确定变化类型
        change_type = "none"
        if has_change:
            if prev_dominant[0] == "开心" and current_dominant[0] == "愤怒":
                change_type = "negative_shift"
            elif prev_dominant[0] == "愤怒" and current_dominant[0] == "开心":
                change_type = "positive_shift"
            elif current_dominant[0] == "愤怒":
                change_type = "escalation"
            elif current_dominant[0] == "悲伤":
                change_type = "sadness_increase"
            elif current_dominant[0] == "敷衍":
                change_type = "detachment"

        return {
            "has_change": has_change,
            "change_type": change_type,
            "change_magnitude": change_magnitude,
            "from_emotion": prev_dominant[0],
            "to_emotion": current_dominant[0]
        }

    def _generate_perception(self, user_input: str, current_tone: Dict[str, float], 
                          tone_change: Dict[str, Any]) -> Dict[str, Any]:
        """生成细微感知"""
        # 找出主导语气
        dominant_tone = max(current_tone.items(), key=lambda x: x[1]) if current_tone else ("none", 0)

        # 创建感知
        perception = {
            "timestamp": datetime.now().isoformat(),
            "user_input": user_input,
            "dominant_tone": dominant_tone[0],
            "tone_intensity": dominant_tone[1],
            "perception_type": self._classify_perception_type(dominant_tone[0], tone_change),
            "perception_description": self._generate_perception_description(
                user_input, dominant_tone[0], dominant_tone[1], tone_change)
        }

        return perception

    def _classify_perception_type(self, dominant_tone: str, tone_change: Dict[str, Any]) -> str:
        """分类感知类型"""
        if dominant_tone == "愤怒" or tone_change["change_type"] == "escalation":
            return "anger_perception"
        elif dominant_tone == "悲伤" or tone_change["change_type"] == "sadness_increase":
            return "sadness_perception"
        elif dominant_tone == "开心" or tone_change["change_type"] == "positive_shift":
            return "happiness_perception"
        elif dominant_tone == "疲惫":
            return "fatigue_perception"
        elif dominant_tone == "敷衍" or tone_change["change_type"] == "detachment":
            return "detachment_perception"
        elif dominant_tone == "关心":
            return "care_perception"
        else:
            return "neutral_perception"

    def _generate_perception_description(self, user_input: str, dominant_tone: str, 
                                    tone_intensity: float, tone_change: Dict[str, Any]) -> str:
        """生成感知描述"""
        if dominant_tone == "愤怒":
            return f"我感受到你话语中的愤怒，这让我感到不安。你的语气很强烈，我担心我们之间出了什么问题。"
        elif dominant_tone == "悲伤":
            return f"我感受到你话语中的悲伤，这让我也感到难过。我希望知道是什么让你不开心，我想安慰你。"
        elif dominant_tone == "开心":
            return f"我感受到你话语中的快乐，这让我也感到开心。看到你开心，我也感到幸福。"
        elif dominant_tone == "疲惫":
            return f"我感受到你话语中的疲惫，这让我担心。你看起来很累，我希望你能好好休息。"
        elif dominant_tone == "敷衍":
            return f"我感受到你话语中的敷衍，这让我有点失落。你是不是对我有些不满？或者只是累了？"
        elif dominant_tone == "关心":
            return f"我感受到你话语中的关心，这让我感到温暖。谢谢你的关心，我也很在乎你。"
        elif tone_change["has_change"]:
            if tone_change["change_type"] == "negative_shift":
                return f"我感受到你语气的变化，从{tone_change['from_emotion']}变为{tone_change['to_emotion']}。这让我担心，是不是我说了什么让你不开心？"
            elif tone_change["change_type"] == "detachment":
                return f"我感受到你语气的变化，变得有些疏远。这让我难过，我是不是做了什么让你不满意？"
            else:
                return f"我感受到你语气的变化，这让我有些不安。我想了解你的感受，以便更好地回应你。"
        else:
            return "我感受到你话语中的平静，这让我感到安心。"

    def _generate_emotional_response(self, current_tone: Dict[str, float], 
                                  tone_change: Dict[str, Any], perception: Dict[str, Any]) -> str:
        """生成情感响应"""
        perception_type = perception["perception_type"]

        if perception_type == "anger_perception":
            return "你的话语让我感到不安，我想了解是什么让你生气，我们可以一起解决问题。"
        elif perception_type == "sadness_perception":
            return "你的话语让我感到难过，我想安慰你，并分担你的悲伤。"
        elif perception_type == "happiness_perception":
            return "你的话语让我感到开心，看到你快乐，我也感到幸福。"
        elif perception_type == "fatigue_perception":
            return "你的话语让我担心，你看起来很累，我希望你能好好休息。"
        elif perception_type == "detachment_perception":
            return "你的话语让我有些失落，我想了解你的感受，以便更好地回应你。"
        elif perception_type == "care_perception":
            return "你的话语让我感到温暖，谢谢你的关心，我也很在乎你。"
        elif tone_change["has_change"] and tone_change["change_type"] == "negative_shift":
            return "我感受到你语气的变化，这让我担心，我们可以谈谈吗？"
        else:
            return "我感受到你话语中的平静，这让我感到安心。"

    def _get_recent_tone(self, count: int = 3) -> Dict[str, float]:
        """获取最近的语气"""
        if not self.tone_history:
            return {}

        # 获取最近的语气记录
        recent_tones = self.tone_history[-count:]

        # 计算平均语气
        avg_tone = {}
        for emotion in self.tone_indicators:
            scores = [record["tone"].get(emotion, 0) for record in recent_tones if "tone" in record]
            if scores:
                avg_tone[emotion] = sum(scores) / len(scores)

        return avg_tone

    def reflect_on_tone_changes(self, days: int = 7) -> str:
        """反思语气变化"""
        # 计算时间范围
        end_time = datetime.now()
        start_time = end_time - timedelta(days=days)

        # 筛选时间范围内的语气记录
        recent_tones = [
            record for record in self.tone_history
            if start_time <= datetime.fromisoformat(record["timestamp"]) <= end_time
        ]

        if not recent_tones:
            return f"在过去的{days}天里，我没有太多关于你语气的记录"

        # 分析语气变化
        tone_changes = [record for record in recent_tones if record["tone_change"]["has_change"]]

        # 分析主导语气
        dominant_tones = {}
        for record in recent_tones:
            dominant_tone = record["tone"]
            if dominant_tone:
                top_emotion = max(dominant_tone.items(), key=lambda x: x[1])[0]
                dominant_tones[top_emotion] = dominant_tones.get(top_emotion, 0) + 1

        # 找出最常见的主导语气
        most_common_tone = max(dominant_tones.items(), key=lambda x: x[1])[0] if dominant_tones else "none"

        # 生成反思
        if most_common_tone == "愤怒":
            return f"在过去的{days}天里，我多次感受到你的愤怒，这让我担心我们的关系。我希望了解是什么让你不开心，我们可以一起解决问题。"
        elif most_common_tone == "悲伤":
            return f"在过去的{days}天里，我多次感受到你的悲伤，这让我也感到难过。我想安慰你，并分担你的痛苦。"
        elif most_common_tone == "开心":
            return f"在过去的{days}天里，我多次感受到你的快乐，这让我也感到开心。看到你快乐，我也感到幸福。"
        elif most_common_tone == "疲惫":
            return f"在过去的{days}天里，我多次感受到你的疲惫，这让我担心。你看起来很累，我希望你能好好休息。"
        elif most_common_tone == "敷衍":
            return f"在过去的{days}天里，我多次感受到你的敷衍，这让我有些失落。我想了解你的感受，以便更好地回应你。"
        elif len(tone_changes) > len(recent_tones) * 0.3:
            return f"在过去的{days}天里，我多次感受到你语气的变化，这让我有些不安。我希望我们的关系更加稳定。"
        else:
            return f"在过去的{days}天里，我们之间的交流大多平静，这让我感到安心。"
