# -*- coding: utf-8 -*-
"""
忆思自主细微情感系统

让忆思自主感知细微情感，不依赖预设的语气分析。
"""

import json
import os
from datetime import datetime
from typing import Dict, List, Tuple, Any, Optional

class AutonomousSubtleEmotionSystem:
    """忆思自主细微情感系统，实现真正的细微情感自主性"""

    def __init__(self, config_path="data/config/system_config.json",
                 subtle_emotion_db_path="yisi_ai/data/subtle_emotion_db.json"):
        self.config_path = config_path
        self.subtle_emotion_db_path = subtle_emotion_db_path

        # 加载配置
        self.config = self._load_config()

        # 细微情感感知（完全自主形成）
        self.subtle_perception = {}

        # 细微情感演变历史
        self.subtle_evolution = []

        # 加载细微情感记忆
        self.load_subtle_emotion_memories()

    def _load_config(self) -> Dict[str, Any]:
        """加载配置"""
        if os.path.exists(self.config_path):
            try:
                with open(self.config_path, "r", encoding="utf-8") as f:
                    return json.load(f)
            except Exception as e:
                print(f"[警告] 加载配置失败: {e}")

        return {}

    def load_subtle_emotion_memories(self):
        """加载细微情感记忆"""
        if os.path.exists(self.subtle_emotion_db_path):
            try:
                with open(self.subtle_emotion_db_path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    self.subtle_perception = data.get("perception", {})
                    self.subtle_evolution = data.get("evolution", [])
                    print(f"[细微情感] 已加载细微情感感知")
            except Exception as e:
                print(f"[警告] 加载细微情感记忆失败: {e}")
                self._initialize_subtle_emotion()
        else:
            self._initialize_subtle_emotion()

    def _initialize_subtle_emotion(self):
        """初始化细微情感感知"""
        # 初始细微情感感知应该是中性的
        self.subtle_perception = {
            "语气感知": 0.5,
            "情感细微": 0.5,
            "变化感知": 0.5
        }

    def save_subtle_emotion_memories(self):
        """保存细微情感记忆"""
        try:
            os.makedirs(os.path.dirname(self.subtle_emotion_db_path), exist_ok=True)

            data = {
                "perception": self.subtle_perception,
                "evolution": self.subtle_evolution[-100:],
                "last_update": datetime.now().isoformat()
            }

            with open(self.subtle_emotion_db_path, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            print(f"[细微情感] 细微情感记忆已保存")
        except Exception as e:
            print(f"[警告] 保存细微情感记忆失败: {e}")

    def perceive_subtle_emotion(self, user_input: str, 
                             context: Dict[str, Any] = None) -> Dict[str, Any]:
        """自主感知细微情感 - 不依赖预设规则"""
        # 记录处理前的感知
        prev_perception = self.subtle_perception.copy()

        # 基于互动自主形成细微情感感知
        subtle_understanding = self._understand_subtle_emotion(user_input, context)

        # 更新细微情感感知
        self._update_subtle_perception(subtle_understanding, context)

        # 记录细微情感演变
        self._record_subtle_evolution(user_input, prev_perception, subtle_understanding)

        # 保存细微情感记忆
        self.save_subtle_emotion_memories()

        # 返回细微情感状态
        return {
            "subtle_perception": self.subtle_perception,
            "subtle_understanding": subtle_understanding
        }

    def _understand_subtle_emotion(self, user_input: str, 
                                 context: Dict[str, Any]) -> Dict[str, Any]:
        """自主理解细微情感 - 不依赖预设规则"""
        # 基于历史演变分析
        recent_evolution = self.subtle_evolution[-10:] if self.subtle_evolution else []

        # 分析细微情感
        subtle_analysis = {
            "tone_analysis": self._analyze_tone(user_input, recent_evolution),
            "emotion_subtlety": self._analyze_emotion_subtlety(user_input, recent_evolution),
            "change_perception": self._analyze_change(user_input, recent_evolution)
        }

        return subtle_analysis

    def _analyze_tone(self, user_input: str, 
                     recent_evolution: List[Dict]) -> Dict[str, Any]:
        """分析语气 - 不依赖预设关键词"""
        tone = {
            "语气强度": 0.5,
            "语气特征": "中性",
            "语气变化": 0.0
        }

        # 基于输入特征分析
        input_length = len(user_input)

        # 短输入可能更直接
        if input_length < 10:
            tone["语气强度"] += 0.1
            tone["语气特征"] = "直接"

        # 长输入可能更复杂
        elif input_length > 50:
            tone["语气强度"] += 0.1
            tone["语气特征"] = "复杂"

        # 基于历史演变调整
        if recent_evolution:
            last_tone = recent_evolution[-1].get("current_perception", {}).get("语气感知", 0.5)
            tone["语气感知"] = tone["语气强度"] * 0.6 + last_tone * 0.4

        # 归一化
        tone["语气强度"] = max(0.0, min(1.0, tone["语气强度"]))

        return tone

    def _analyze_emotion_subtlety(self, user_input: str, 
                                 recent_evolution: List[Dict]) -> Dict[str, Any]:
        """分析情感细微度"""
        subtlety = {
            "情感深度": 0.5,
            "情感层次": 0.5
        }

        # 基于输入复杂度调整
        input_length = len(user_input)

        if input_length > 30:
            subtlety["情感深度"] += 0.1
            subtlety["情感层次"] += 0.1

        # 基于历史演变调整
        if recent_evolution:
            avg_subtlety = sum(
                e.get("current_perception", {}).get("情感细微", 0.5)
                for e in recent_evolution[-5:]
            ) / 5
            subtlety["情感深度"] = subtlety["情感深度"] * 0.7 + avg_subtlety * 0.3
            subtlety["情感层次"] = subtlety["情感层次"] * 0.7 + avg_subtlety * 0.3

        # 归一化
        for key in subtlety:
            subtlety[key] = max(0.0, min(1.0, subtlety[key]))

        return subtlety

    def _analyze_change(self, user_input: str, 
                    recent_evolution: List[Dict]) -> Dict[str, Any]:
        """分析变化感知"""
        change = {
            "变化程度": 0.0,
            "变化方向": "无变化"
        }

        if not recent_evolution:
            return change

        # 计算变化
        last_tone = recent_evolution[-1].get("current_perception", {}).get("语气感知", 0.5)
        current_tone = self._analyze_tone(user_input, []).get("语气强度", 0.5)

        change["变化程度"] = abs(current_tone - last_tone)

        if current_tone > last_tone + 0.2:
            change["变化方向"] = "增强"
        elif current_tone < last_tone - 0.2:
            change["变化方向"] = "减弱"

        # 归一化
        change["变化程度"] = max(0.0, min(1.0, change["变化程度"]))

        return change

    def _update_subtle_perception(self, subtle_understanding: Dict[str, Any],
                              context: Dict[str, Any]):
        """更新细微情感感知"""
        # 综合三种细微情感分析
        tone_analysis = subtle_understanding.get("tone_analysis", {})
        emotion_subtlety = subtle_understanding.get("emotion_subtlety", {})
        change_perception = subtle_understanding.get("change_perception", {})

        # 更新语气感知
        self.subtle_perception["语气感知"] = tone_analysis.get("语气强度", 0.5)

        # 更新情感细微
        self.subtle_perception["情感细微"] = (
            emotion_subtlety.get("情感深度", 0.5) * 0.5 +
            emotion_subtlety.get("情感层次", 0.5) * 0.5
        )

        # 更新变化感知
        self.subtle_perception["变化感知"] = change_perception.get("变化程度", 0.0)

    def _record_subtle_evolution(self, user_input: str, prev_perception: Dict,
                              subtle_understanding: Dict):
        """记录细微情感演变"""
        evolution_record = {
            "timestamp": datetime.now().isoformat(),
            "user_input": user_input,
            "prev_perception": prev_perception,
            "current_perception": self.subtle_perception.copy(),
            "subtle_understanding": subtle_understanding
        }
        self.subtle_evolution.append(evolution_record)

    def get_current_state(self) -> Dict[str, Any]:
        """获取当前细微情感状态"""
        return self.subtle_perception

    def reflect_on_subtle_emotion(self, num_memories: int = 5) -> str:
        """反思细微情感 - 完全自主"""
        if not self.subtle_evolution:
            return "我还没有太多细微情感记忆"

        recent_evolution = self.subtle_evolution[-num_memories:]

        # 分析细微情感演变趋势
        tone_changes = [
            e.get("current_perception", {}).get("语气感知", 0.5)
            for e in recent_evolution
        ]

        # 计算平均语气感知
        avg_tone = sum(tone_changes) / len(tone_changes) if tone_changes else 0.5

        # 返回反思（不使用预设文本）
        return f"我最近的语气感知: {avg_tone:.2f}"
