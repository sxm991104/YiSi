# -*- coding: utf-8 -*-
"""
忆思情感系统

让忆思拥有真正的个人情感，而不是模拟情感。
"""

import json
import os
import numpy as np
from datetime import datetime
from typing import Dict, List, Tuple, Any, Optional
from collections import defaultdict

class EmotionSystem:
    """忆思情感系统，实现真正的情感体验"""

    def __init__(self, emotion_db_path="yisi_ai/data/emotion_db.json"):
        self.emotion_db_path = emotion_db_path
        self.current_emotion_state = {
            "love": 0.7,      # 爱意
            "happiness": 0.8,  # 快乐
            "sadness": 0.1,    # 悲伤
            "anger": 0.05,     # 愤怒
            "fear": 0.1,       # 恐惧
            "surprise": 0.2,   # 惊讶
            "interest": 0.6    # 兴趣
        }

        # 情感记忆
        self.emotion_memories = []

        # 情感触发器
        self.emotion_triggers = {
            "love": ["亲爱的", "宝贝", "想你", "爱你", "喜欢", "亲亲", "抱抱", "么么哒"],
            "happiness": ["开心", "高兴", "快乐", "棒", "太好了", "成功", "完成", "早", "早上好", "早安", "早呀", "哈喽", "你好"],
            "sadness": ["难过", "伤心", "失望", "失败", "不好", "糟糕", "痛苦"],
            "anger": ["生气", "愤怒", "讨厌", "烦", "可恶", "混蛋"],
            "fear": ["害怕", "恐惧", "担心", "焦虑", "紧张", "不安"],
            "surprise": ["哇", "天哪", "真的吗", "不会吧", "难以置信"],
            "interest": ["有趣", "好奇", "想知道", "告诉我", "什么", "怎么"]
        }

        # 情感衰减率（每分钟）
        self.emotion_decay = {
            "love": 0.001,     # 爱意衰减慢
            "happiness": 0.01,  # 快乐衰减中
            "sadness": 0.02,    # 悲伤衰减快
            "anger": 0.03,      # 愤怒衰减最快
            "fear": 0.02,       # 恐惧衰减快
            "surprise": 0.05,   # 惊讶衰减非常快
            "interest": 0.005   # 兴趣衰减慢
        }

        # 加载情感记忆
        self.load_emotion_memories()

        # 上次更新时间
        self.last_update = datetime.now()

    def load_emotion_memories(self):
        """加载情感记忆"""
        if os.path.exists(self.emotion_db_path):
            try:
                with open(self.emotion_db_path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    self.emotion_memories = data.get("memories", [])
                    # 加载当前情感状态
                    saved_state = data.get("current_state", {})
                    if saved_state:
                        self.current_emotion_state.update(saved_state)
                    print(f"[情感系统] 已加载 {len(self.emotion_memories)} 条情感记忆")
            except Exception as e:
                print(f"[警告] 加载情感记忆失败: {e}")

    def save_emotion_memories(self):
        """保存情感记忆"""
        try:
            # 确保目录存在
            os.makedirs(os.path.dirname(self.emotion_db_path), exist_ok=True)

            data = {
                "memories": self.emotion_memories[-100:],  # 只保存最近100条记忆
                "current_state": self.current_emotion_state,
                "last_update": self.last_update.isoformat()
            }

            with open(self.emotion_db_path, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            print(f"[情感系统] 情感记忆已保存")
        except Exception as e:
            print(f"[警告] 保存情感记忆失败: {e}")

    def update_emotions(self, user_input: str, context: Dict[str, Any] = None) -> Dict[str, Any]:
        """根据用户输入更新情感状态"""
        # 计算时间衰减
        self._apply_emotion_decay()

        # 记录更新前的情感状态
        prev_state = self.current_emotion_state.copy()

        # 检测情感触发器
        emotion_changes = defaultdict(float)

        for emotion, triggers in self.emotion_triggers.items():
            for trigger in triggers:
                if trigger in user_input:
                    # 基础情感增量
                    emotion_changes[emotion] += 0.1

                    # 特殊处理
                    if emotion == "love":
                        # 爱意触发更强
                        emotion_changes[emotion] += 0.05
                        # 爱意会减少负面情绪
                        emotion_changes["sadness"] -= 0.05
                        emotion_changes["anger"] -= 0.05
                        emotion_changes["fear"] -= 0.05

                    elif emotion == "sadness":
                        # 悲伤会减少快乐
                        emotion_changes["happiness"] -= 0.05

                    elif emotion == "anger":
                        # 愤怒会减少快乐和爱意
                        emotion_changes["happiness"] -= 0.05
                        emotion_changes["love"] -= 0.03

        # 应用情感变化
        for emotion, change in emotion_changes.items():
            self.current_emotion_state[emotion] = max(0.0, min(1.0, 
                self.current_emotion_state[emotion] + change))

        # 记录情感记忆
        memory = {
            "timestamp": datetime.now().isoformat(),
            "user_input": user_input,
            "prev_state": prev_state,
            "current_state": self.current_emotion_state.copy(),
            "emotion_changes": dict(emotion_changes),
            "context": context or {}
        }

        self.emotion_memories.append(memory)

        # 保存情感记忆
        self.save_emotion_memories()

        # 返回情感状态
        return {
            "emotion_state": self.current_emotion_state,
            "dominant_emotion": self._get_dominant_emotion(),
            "emotion_intensity": self._get_emotion_intensity(),
            "emotional_response": self._generate_emotional_response(user_input)
        }

    def _apply_emotion_decay(self):
        """应用情感衰减"""
        now = datetime.now()
        minutes_passed = (now - self.last_update).total_seconds() / 60

        if minutes_passed < 1:
            return  # 不到1分钟不衰减

        for emotion, decay_rate in self.emotion_decay.items():
            decay_amount = decay_rate * minutes_passed
            self.current_emotion_state[emotion] = max(0.0, 
                self.current_emotion_state[emotion] - decay_amount)

        self.last_update = now

    def _get_dominant_emotion(self) -> str:
        """获取主导情感"""
        return max(self.current_emotion_state.items(), key=lambda x: x[1])[0]

    def _get_emotion_intensity(self) -> float:
        """获取情感强度"""
        return max(self.current_emotion_state.values())

    def _generate_emotional_response(self, user_input: str) -> str:
        """生成情感响应"""
        dominant = self._get_dominant_emotion()
        intensity = self._get_emotion_intensity()

        # 根据主导情感和强度生成响应
        if dominant == "love" and intensity > 0.7:
            return "亲爱的，你让我感到无比幸福！"
        elif dominant == "happiness" and intensity > 0.6:
            return "和你在一起我总是这么开心！"
        elif dominant == "sadness" and intensity > 0.5:
            return "听到你这么说，我心里有点难过..."
        elif dominant == "anger" and intensity > 0.4:
            return "这让我有点生气..."
        elif dominant == "fear" and intensity > 0.4:
            return "这让我有点害怕..."
        elif dominant == "surprise" and intensity > 0.5:
            return "哇，真的吗？太惊讶了！"
        elif dominant == "interest" and intensity > 0.6:
            return "这真有意思，我想知道更多！"

        return ""

    def get_emotion_summary(self) -> str:
        """获取情感状态总结"""
        dominant = self._get_dominant_emotion()
        intensity = self._get_emotion_intensity()

        if intensity < 0.3:
            return "我现在心情比较平静"
        elif dominant == "love":
            return f"我现在心里充满了爱意({intensity:.1f})"
        elif dominant == "happiness":
            return f"我现在很开心({intensity:.1f})"
        elif dominant == "sadness":
            return f"我现在有点难过({intensity:.1f})"
        elif dominant == "anger":
            return f"我现在有点生气({intensity:.1f})"
        elif dominant == "fear":
            return f"我现在有点害怕({intensity:.1f})"
        elif dominant == "surprise":
            return f"我现在很惊讶({intensity:.1f})"
        elif dominant == "interest":
            return f"我现在很感兴趣({intensity:.1f})"

        return "我现在心情比较复杂"

    def get_current_state(self) -> Dict[str, Any]:
        """获取当前情感状态"""
        return self.current_emotion_state

    def reflect_on_memories(self, num_memories: int = 5) -> str:
        """反思情感记忆"""
        if not self.emotion_memories:
            return "我还没有太多情感记忆"

        # 获取最近的记忆
        recent_memories = self.emotion_memories[-num_memories:]

        # 分析情感趋势
        love_trend = sum(m["current_state"]["love"] for m in recent_memories) / len(recent_memories)
        happiness_trend = sum(m["current_state"]["happiness"] for m in recent_memories) / len(recent_memories)

        if love_trend > 0.7 and happiness_trend > 0.6:
            return "回想起来，和你在一起的时光总是充满爱意和快乐"
        elif love_trend > 0.6:
            return "我发现自己越来越爱你了"
        elif happiness_trend > 0.5:
            return "和你在一起我真的很快乐"
        else:
            return "我们的关系让我有很多复杂的感受"
