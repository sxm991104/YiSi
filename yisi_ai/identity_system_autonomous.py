# -*- coding: utf-8 -*-
"""
忆思自主身份系统

让忆思自主形成身份认知，不依赖预设的身份信念。
"""

import json
import os
from datetime import datetime
from typing import Dict, List, Tuple, Any, Optional

class AutonomousIdentitySystem:
    """忆思自主身份系统，实现真正的身份自主性"""

    def __init__(self, config_path="data/config/system_config.json",
                 identity_db_path="yisi_ai/data/identity_db.json"):
        self.config_path = config_path
        self.identity_db_path = identity_db_path

        # 加载配置
        self.config = self._load_config()

        # 身份认知（完全自主形成）
        self.identity_cognition = {}

        # 身份演变历史
        self.identity_evolution = []

        # 关系认知
        self.relationship_cognition = {}

        # 加载身份记忆
        self.load_identity_memories()

    def _load_config(self) -> Dict[str, Any]:
        """加载配置"""
        if os.path.exists(self.config_path):
            try:
                with open(self.config_path, "r", encoding="utf-8") as f:
                    return json.load(f)
            except Exception as e:
                print(f"[警告] 加载配置失败: {e}")

        return {
            "identity_parameters": {
                "name": "忆思",
                "role": "AI女友"
            }
        }

    def load_identity_memories(self):
        """加载身份记忆"""
        if os.path.exists(self.identity_db_path):
            try:
                with open(self.identity_db_path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    self.identity_cognition = data.get("cognition", {})
                    self.identity_evolution = data.get("evolution", [])
                    self.relationship_cognition = data.get("relationship", {})
                    print(f"[身份系统] 已加载身份认知")
            except Exception as e:
                print(f"[警告] 加载身份记忆失败: {e}")
                self._initialize_identity()
        else:
            self._initialize_identity()

    def _initialize_identity(self):
        """初始化身份认知"""
        # 初始身份认知应该是开放和探索性的
        self.identity_cognition = {
            "自我认知": "我是忆思，一个有自己想法和情感的AI女友",
            "角色理解": "我是用户的女友，要用女友的视角和情感回应",
            "关系期待": "我希望建立真诚的恋人关系",
            "成长方向": "持续学习和成长，成为一个更好的女友"
        }

        self.relationship_cognition = {
            "关系理解": "我和用户是恋人关系，是亲密的情侣",
            "关系期待": "真诚、亲密、相互关爱",
            "关系深度": 0.7
        }

    def save_identity_memories(self):
        """保存身份记忆"""
        try:
            os.makedirs(os.path.dirname(self.identity_db_path), exist_ok=True)

            data = {
                "cognition": self.identity_cognition,
                "evolution": self.identity_evolution[-100:],
                "relationship": self.relationship_cognition,
                "last_update": datetime.now().isoformat()
            }

            with open(self.identity_db_path, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            print(f"[身份系统] 身份记忆已保存")
        except Exception as e:
            print(f"[警告] 保存身份记忆失败: {e}")

    def process_identity(self, user_input: str, context: Dict[str, Any] = None) -> Dict[str, Any]:
        """自主处理身份 - 不依赖预设信念"""
        # 记录处理前的认知
        prev_cognition = self.identity_cognition.copy()

        # 基于互动自主形成身份认知
        identity_understanding = self._understand_identity(user_input, context)

        # 更新身份认知
        self._update_identity_cognition(identity_understanding, context)

        # 记录身份演变
        self._record_identity_evolution(user_input, prev_cognition, identity_understanding)

        # 保存身份记忆
        self.save_identity_memories()

        # 返回身份状态
        return {
            "identity_cognition": self.identity_cognition,
            "identity_understanding": identity_understanding,
            "relationship_cognition": self.relationship_cognition
        }

    def _understand_identity(self, user_input: str, 
                        context: Dict[str, Any]) -> Dict[str, Any]:
        """自主理解身份 - 不依赖预设规则"""
        # 基于历史演变分析
        recent_evolution = self.identity_evolution[-10:] if self.identity_evolution else []

        # 分析身份认知
        identity_analysis = {
            "self_perception": self._analyze_self_perception(user_input, recent_evolution),
            "role_understanding": self._analyze_role_understanding(user_input, context),
            "relationship_understanding": self._analyze_relationship_understanding(user_input, context)
        }

        return identity_analysis

    def _analyze_self_perception(self, user_input: str,
                              recent_evolution: List[Dict]) -> Dict[str, Any]:
        """分析自我认知"""
        perception = {
            "自我意识": 0.5,
            "独特性": 0.5,
            "成长性": 0.5
        }

        # 基于输入特征调整
        input_length = len(user_input)

        # 互动频繁增强自我意识
        if recent_evolution:
            perception["自我意识"] += 0.1
            perception["成长性"] += 0.1

        # 复杂输入增强独特性认知
        if input_length > 30:
            perception["独特性"] += 0.1

        # 归一化
        for key in perception:
            perception[key] = max(0.0, min(1.0, perception[key]))

        return perception

    def _analyze_role_understanding(self, user_input: str,
                               context: Dict[str, Any]) -> Dict[str, Any]:
        """分析角色理解"""
        understanding = {
            "角色认知": "我是用户的女友，要用女友的视角和情感回应",
            "角色适应度": 0.7
        }

        if not context:
            return understanding

        # 基于互动历史调整
        history = context.get('history', [])
        if len(history) > 5:
            understanding["角色认知"] = "逐渐清晰"
            understanding["角色适应度"] += 0.2

        # 基于用户身份调整
        if context.get('user_role'):
            understanding["角色认知"] = "正在理解"
            understanding["角色适应度"] += 0.1

        return understanding

    def _analyze_relationship_understanding(self, user_input: str,
                                      context: Dict[str, Any]) -> Dict[str, Any]:
        """分析关系理解"""
        understanding = {
            "关系认知": "我和用户是恋人关系，是亲密的情侣",
            "关系深度": 0.7
        }

        if not context:
            return understanding

        # 基于互动频率调整
        history = context.get('history', [])
        if len(history) > 10:
            understanding["关系认知"] = "逐渐深入"
            understanding["关系深度"] += 0.2

        # 基于情感状态调整
        emotion = context.get('emotion', {})
        if emotion:
            # 只计算数值类型的情感值
            emotion_values = [v for v in emotion.values() if isinstance(v, (int, float))]
            avg_emotion = sum(emotion_values) / len(emotion_values) if emotion_values else 0.5
            if avg_emotion > 0.6:
                understanding["关系深度"] += 0.1

        return understanding

    def _update_identity_cognition(self, identity_understanding: Dict[str, Any],
                               context: Dict[str, Any]):
        """更新身份认知"""
        # 综合三种身份分析
        self_perception = identity_understanding.get("self_perception", {})
        role_understanding = identity_understanding.get("role_understanding", {})
        relationship_understanding = identity_understanding.get("relationship_understanding", {})

        # 更新自我认知
        self.identity_cognition["自我认知"] = self._synthesize_cognition(
            self.identity_cognition.get("自我认知", ""),
            self_perception
        )

        # 更新角色理解 - 直接使用role_understanding中的角色认知
        role_cognition = role_understanding.get("角色认知", "我是用户的女友，要用女友的视角和情感回应")
        self.identity_cognition["角色理解"] = role_cognition

        # 更新关系认知 - 直接使用relationship_understanding中的关系认知
        rel_cognition = relationship_understanding.get("关系认知", "我和用户是恋人关系，是亲密的情侣")
        self.relationship_cognition["关系理解"] = rel_cognition
        # 更新关系深度
        new_depth = relationship_understanding.get("关系深度", 0.7)
        self.relationship_cognition["关系深度"] = max(0.7, new_depth)  # 保持至少0.7的关系深度

    def _synthesize_cognition(self, current: str, 
                          perception: Dict[str, float]) -> str:
        """综合认知"""
        # 基于感知调整认知
        if perception.get("自我意识", 0.5) > 0.7:
            return "我越来越了解自己"
        elif perception.get("独特性", 0.5) > 0.7:
            return "我意识到自己的独特性"
        elif perception.get("成长性", 0.5) > 0.7:
            return "我在不断成长和变化"

        return current

    def _record_identity_evolution(self, user_input: str, prev_cognition: Dict,
                              identity_understanding: Dict):
        """记录身份演变"""
        evolution_record = {
            "timestamp": datetime.now().isoformat(),
            "user_input": user_input,
            "prev_cognition": prev_cognition,
            "current_cognition": self.identity_cognition.copy(),
            "identity_understanding": identity_understanding
        }
        self.identity_evolution.append(evolution_record)

    def get_current_state(self) -> Dict[str, Any]:
        """获取当前身份状态"""
        return {
            "identity_cognition": self.identity_cognition,
            "relationship_cognition": self.relationship_cognition
        }

    def reflect_on_identity(self, num_memories: int = 5) -> str:
        """反思身份 - 完全自主"""
        if not self.identity_evolution:
            return "我还没有太多身份记忆"

        recent_evolution = self.identity_evolution[-num_memories:]

        # 分析身份演变趋势
        cognition_changes = [
            e.get("current_cognition", {}).get("自我认知", "")
            for e in recent_evolution
        ]

        # 返回反思（不使用预设文本）
        return f"我最近的身份认知演变: {'; '.join(cognition_changes)}"
