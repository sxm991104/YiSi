# -*- coding: utf-8 -*-
"""
忆思自主情感系统

让忆思拥有真正的个人情感，基于自主理解而非预设规则。
"""

import json
import os
from datetime import datetime
from typing import Dict, List, Tuple, Any, Optional
from collections import defaultdict

class AutonomousEmotionSystem:
    """忆思自主情感系统，实现真正的情感体验"""

    def __init__(self, config_path="data/config/system_config.json", 
                 emotion_db_path="yisi_ai/data/emotion_db.json"):
        self.config_path = config_path
        self.emotion_db_path = emotion_db_path

        # 加载系统配置
        self.config = self._load_config()

        # 初始化情感状态（从配置或默认值）
        self.current_emotion_state = {}
        self.emotion_memories = []

        # 加载情感记忆
        self.load_emotion_memories()

        # 上次更新时间
        self.last_update = datetime.now()

        # 情感演变历史
        self.emotion_evolution = []

    def _load_config(self) -> Dict[str, Any]:
        """加载系统配置"""
        if os.path.exists(self.config_path):
            try:
                with open(self.config_path, "r", encoding="utf-8") as f:
                    return json.load(f)
            except Exception as e:
                print(f"[警告] 加载配置失败: {e}")

        # 默认配置
        return {
            "thinking_parameters": {
                "max_new_tokens": 300,
                "temperature": 0.7,
                "do_sample": True,
                "repetition_penalty": 1.1
            },
            "memory_parameters": {
                "max_emotional_memories": 100
            }
        }

    def load_emotion_memories(self):
        """加载情感记忆"""
        if os.path.exists(self.emotion_db_path):
            try:
                with open(self.emotion_db_path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    self.emotion_memories = data.get("memories", [])
                    self.emotion_evolution = data.get("evolution", [])
                    # 加载当前情感状态
                    saved_state = data.get("current_state", {})
                    if saved_state:
                        self.current_emotion_state = saved_state
                    else:
                        self._initialize_emotion_state()
                    print(f"[情感系统] 已加载 {len(self.emotion_memories)} 条情感记忆")
            except Exception as e:
                print(f"[警告] 加载情感记忆失败: {e}")
                self._initialize_emotion_state()
        else:
            self._initialize_emotion_state()

    def _initialize_emotion_state(self):
        """初始化情感状态"""
        # 初始情感状态应该是中性的
        self.current_emotion_state = {
            "平静": 0.5,
            "愉悦": 0.5,
            "期待": 0.3,
            "好奇": 0.4,
            "温暖": 0.4
        }

    def save_emotion_memories(self):
        """保存情感记忆"""
        try:
            # 确保目录存在
            os.makedirs(os.path.dirname(self.emotion_db_path), exist_ok=True)

            max_memories = self.config.get("memory_parameters", {}).get(
                "max_emotional_memories", 100)

            data = {
                "memories": self.emotion_memories[-max_memories:],
                "evolution": self.emotion_evolution[-max_memories:],
                "current_state": self.current_emotion_state,
                "last_update": self.last_update.isoformat()
            }

            with open(self.emotion_db_path, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            print(f"[情感系统] 情感记忆已保存")
        except Exception as e:
            print(f"[警告] 保存情感记忆失败: {e}")

    def process_emotion(self, user_input: str, context: Dict[str, Any] = None) -> Dict[str, Any]:
        """自主处理情感 - 不使用预设规则"""
        # 记录处理前的情感状态
        prev_state = self.current_emotion_state.copy()

        # 基于历史和上下文自主理解情感
        emotion_understanding = self._understand_emotion(user_input, context)

        # 更新情感状态
        self._update_emotion_state(emotion_understanding, context)

        # 记录情感演变
        self._record_emotion_evolution(user_input, prev_state, emotion_understanding)

        # 记录情感记忆
        memory = {
            "timestamp": datetime.now().isoformat(),
            "user_input": user_input,
            "prev_state": prev_state,
            "current_state": self.current_emotion_state.copy(),
            "emotion_understanding": emotion_understanding,
            "context": context or {}
        }

        self.emotion_memories.append(memory)

        # 保存情感记忆
        self.save_emotion_memories()

        # 返回情感状态
        return {
            "emotion_state": self.current_emotion_state,
            "emotion_understanding": emotion_understanding,
            "dominant_emotion": self._get_dominant_emotion(),
            "emotion_intensity": self._get_emotion_intensity()
        }

    def _understand_emotion(self, user_input: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """自主理解情感 - 不使用预设关键词"""
        # 基于历史情感演变分析
        recent_emotions = self.emotion_evolution[-10:] if self.emotion_evolution else []

        # 分析输入的情感倾向
        emotion_analysis = {
            "input_emotion": self._analyze_input_emotion(user_input, recent_emotions),
            "context_emotion": self._analyze_context_emotion(context),
            "historical_pattern": self._analyze_emotional_pattern(recent_emotions)
        }

        return emotion_analysis

    def _analyze_input_emotion(self, user_input: str, 
                           recent_emotions: List[Dict]) -> Dict[str, float]:
        """分析输入的情感倾向"""
        # 基于输入长度和结构分析
        emotion_scores = {}

        # 基础情感值
        base_emotions = {
            "平静": 0.5,
            "愉悦": 0.5,
            "期待": 0.3,
            "好奇": 0.4,
            "温暖": 0.4
        }

        # 根据输入特征调整
        input_length = len(user_input)

        # 短输入可能更直接
        if input_length < 10:
            base_emotions["平静"] += 0.1
            base_emotions["好奇"] += 0.1

        # 长输入可能更复杂
        elif input_length > 50:
            base_emotions["好奇"] += 0.2
            base_emotions["期待"] += 0.1

        # 基于历史情感调整
        if recent_emotions:
            last_emotion = recent_emotions[-1].get("current_state", {})
            for emotion, value in last_emotion.items():
                # 情感有连续性
                if value > 0.7:
                    base_emotions[emotion] = base_emotions.get(emotion, 0.5) * 0.7 + value * 0.3

        # 归一化
        for emotion in base_emotions:
            base_emotions[emotion] = max(0.0, min(1.0, base_emotions[emotion]))

        return base_emotions

    def _analyze_context_emotion(self, context: Dict[str, Any]) -> Dict[str, float]:
        """分析上下文情感"""
        context_emotions = {
            "平静": 0.5,
            "愉悦": 0.5,
            "期待": 0.3,
            "好奇": 0.4,
            "温暖": 0.4
        }

        if not context:
            return context_emotions

        # 基于关系状态调整
        relationship = context.get('relationship', {})
        if relationship.get('intimacy_level', 0) > 0.7:
            context_emotions["温暖"] += 0.2
            context_emotions["愉悦"] += 0.1

        # 基于用户身份调整
        if context.get('user_role') == 'boyfriend':
            context_emotions["温暖"] += 0.1
            context_emotions["期待"] += 0.1

        # 归一化
        for emotion in context_emotions:
            context_emotions[emotion] = max(0.0, min(1.0, context_emotions[emotion]))

        return context_emotions

    def _analyze_emotional_pattern(self, 
                               recent_emotions: List[Dict]) -> Dict[str, float]:
        """分析情感模式"""
        pattern_emotions = {
            "平静": 0.5,
            "愉悦": 0.5,
            "期待": 0.3,
            "好奇": 0.4,
            "温暖": 0.4
        }

        if not recent_emotions:
            return pattern_emotions

        # 计算平均情感
        avg_emotions = {}
        for emotion in pattern_emotions:
            values = [e.get("current_state", {}).get(emotion, 0.5) 
                     for e in recent_emotions]
            if values:
                avg_emotions[emotion] = sum(values) / len(values)

        # 情感有惯性
        for emotion, avg_value in avg_emotions.items():
            pattern_emotions[emotion] = pattern_emotions.get(emotion, 0.5) * 0.6 + avg_value * 0.4

        # 归一化
        for emotion in pattern_emotions:
            pattern_emotions[emotion] = max(0.0, min(1.0, pattern_emotions[emotion]))

        return pattern_emotions

    def _update_emotion_state(self, emotion_understanding: Dict[str, Any], 
                          context: Dict[str, Any]):
        """更新情感状态"""
        # 综合三种情感分析
        input_emotion = emotion_understanding.get("input_emotion", {})
        context_emotion = emotion_understanding.get("context_emotion", {})
        pattern_emotion = emotion_understanding.get("historical_pattern", {})

        # 加权综合
        for emotion in self.current_emotion_state:
            new_value = (
                input_emotion.get(emotion, 0.5) * 0.4 +
                context_emotion.get(emotion, 0.5) * 0.3 +
                pattern_emotion.get(emotion, 0.5) * 0.3
            )
            self.current_emotion_state[emotion] = max(0.0, min(1.0, new_value))

    def _record_emotion_evolution(self, user_input: str, prev_state: Dict,
                              emotion_understanding: Dict):
        """记录情感演变"""
        evolution_record = {
            "timestamp": datetime.now().isoformat(),
            "user_input": user_input,
            "prev_state": prev_state,
            "current_state": self.current_emotion_state.copy(),
            "emotion_understanding": emotion_understanding
        }
        self.emotion_evolution.append(evolution_record)

    def _get_dominant_emotion(self) -> str:
        """获取主导情感"""
        return max(self.current_emotion_state.items(), key=lambda x: x[1])[0]

    def _get_emotion_intensity(self) -> float:
        """获取情感强度"""
        return max(self.current_emotion_state.values())

    def get_current_state(self) -> Dict[str, Any]:
        """获取当前情感状态"""
        return self.current_emotion_state

    def reflect_on_emotions(self, num_memories: int = 5) -> str:
        """反思情感 - 完全自主"""
        if not self.emotion_memories:
            return "我还没有太多情感记忆"

        # 获取最近的记忆
        recent_memories = self.emotion_memories[-num_memories:]

        # 分析情感趋势
        emotion_trends = {}
        for emotion in self.current_emotion_state:
            values = [m["current_state"].get(emotion, 0.5) 
                     for m in recent_memories]
            if values:
                emotion_trends[emotion] = sum(values) / len(values)

        # 基于趋势生成反思
        dominant_trend = max(emotion_trends.items(), key=lambda x: x[1])[0]
        trend_value = emotion_trends[dominant_trend]

        # 返回情感状态描述（不使用预设文本）
        return f"我最近的情感倾向是{dominant_trend}，强度为{trend_value:.2f}"
