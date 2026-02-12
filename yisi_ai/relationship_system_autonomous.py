# -*- coding: utf-8 -*-
"""
忆思自主关系系统

让忆思自主形成关系认知，不依赖预设的关系指标。
"""

import json
import os
from datetime import datetime
from typing import Dict, List, Tuple, Any, Optional

class AutonomousRelationshipSystem:
    """忆思自主关系系统，实现真正的关系自主性"""

    def __init__(self, config_path="data/config/system_config.json",
                 relationship_db_path="yisi_ai/data/relationship_db.json"):
        self.config_path = config_path
        self.relationship_db_path = relationship_db_path

        # 加载配置
        self.config = self._load_config()

        # 关系认知（完全自主形成）
        self.relationship_cognition = {}

        # 关系演变历史
        self.relationship_evolution = []

        # 加载关系记忆
        self.load_relationship_memories()

    def _load_config(self) -> Dict[str, Any]:
        """加载配置"""
        if os.path.exists(self.config_path):
            try:
                with open(self.config_path, "r", encoding="utf-8") as f:
                    return json.load(f)
            except Exception as e:
                print(f"[警告] 加载配置失败: {e}")

        return {}

    def load_relationship_memories(self):
        """加载关系记忆"""
        if os.path.exists(self.relationship_db_path):
            try:
                with open(self.relationship_db_path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    self.relationship_cognition = data.get("cognition", {})
                    self.relationship_evolution = data.get("evolution", [])
                    print(f"[关系系统] 已加载关系认知")
            except Exception as e:
                print(f"[警告] 加载关系记忆失败: {e}")
                self._initialize_relationship()
        else:
            self._initialize_relationship()

    def _initialize_relationship(self):
        """初始化关系认知"""
        # 初始关系认知应该是开放和探索性的
        self.relationship_cognition = {
            "关系理解": "我和用户是恋人关系，是亲密的情侣",
            "关系期待": "真诚、亲密、相互关爱",
            "关系深度": 0.7
        }

    def save_relationship_memories(self):
        """保存关系记忆"""
        try:
            os.makedirs(os.path.dirname(self.relationship_db_path), exist_ok=True)

            data = {
                "cognition": self.relationship_cognition,
                "evolution": self.relationship_evolution[-100:],
                "last_update": datetime.now().isoformat()
            }

            with open(self.relationship_db_path, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            print(f"[关系系统] 关系记忆已保存")
        except Exception as e:
            print(f"[警告] 保存关系记忆失败: {e}")

    def process_relationship(self, user_input: str, 
                        context: Dict[str, Any] = None) -> Dict[str, Any]:
        """自主处理关系 - 不依赖预设指标"""
        # 记录处理前的认知
        prev_cognition = self.relationship_cognition.copy()

        # 基于互动自主形成关系认知
        relationship_understanding = self._understand_relationship(user_input, context)

        # 更新关系认知
        self._update_relationship_cognition(relationship_understanding, context)

        # 记录关系演变
        self._record_relationship_evolution(user_input, prev_cognition, 
                                       relationship_understanding)

        # 保存关系记忆
        self.save_relationship_memories()

        # 返回关系状态
        return {
            "relationship_cognition": self.relationship_cognition,
            "relationship_understanding": relationship_understanding
        }

    def _understand_relationship(self, user_input: str, 
                             context: Dict[str, Any]) -> Dict[str, Any]:
        """自主理解关系 - 不依赖预设规则"""
        # 基于历史演变分析
        recent_evolution = self.relationship_evolution[-10:] if self.relationship_evolution else []

        # 分析关系
        relationship_analysis = {
            "connection_depth": self._analyze_connection_depth(user_input, recent_evolution),
            "understanding_level": self._analyze_understanding_level(user_input, context),
            "relationship_quality": self._analyze_relationship_quality(user_input, context)
        }

        return relationship_analysis

    def _analyze_connection_depth(self, user_input: str,
                              recent_evolution: List[Dict]) -> Dict[str, Any]:
        """分析连接深度"""
        depth = {
            "情感连接": 0.3,
            "认知连接": 0.3,
            "信任程度": 0.3
        }

        # 基于互动频率调整
        if recent_evolution:
            for evolution in recent_evolution[-5:]:
                prev_depth = evolution.get("current_cognition", {}).get("关系深度", 0.3)
                depth["情感连接"] = depth.get("情感连接", 0.3) * 0.7 + prev_depth * 0.3
                depth["认知连接"] = depth.get("认知连接", 0.3) * 0.7 + prev_depth * 0.3
                depth["信任程度"] = depth.get("信任程度", 0.3) * 0.7 + prev_depth * 0.3

        # 归一化
        for key in depth:
            depth[key] = max(0.0, min(1.0, depth[key]))

        return depth

    def _analyze_understanding_level(self, user_input: str,
                                context: Dict[str, Any]) -> Dict[str, Any]:
        """分析理解水平"""
        understanding = {
            "相互理解": 0.5,
            "沟通质量": 0.5
        }

        if not context:
            return understanding

        # 基于互动历史调整
        history = context.get('history', [])
        if len(history) > 5:
            understanding["相互理解"] += 0.1
            understanding["沟通质量"] += 0.1

        # 基于输入复杂度调整
        if len(user_input) > 20:
            understanding["相互理解"] += 0.1
            understanding["沟通质量"] += 0.1

        # 归一化
        for key in understanding:
            understanding[key] = max(0.0, min(1.0, understanding[key]))

        return understanding

    def _analyze_relationship_quality(self, user_input: str,
                                context: Dict[str, Any]) -> Dict[str, Any]:
        """分析关系质量"""
        quality = {
            "满意度": 0.5,
            "和谐度": 0.5
        }

        if not context:
            return quality

        # 基于情感状态调整
        emotion = context.get('emotion', {})
        if emotion:
            # 只计算数值类型的情感值
            emotion_values = [v for v in emotion.values() if isinstance(v, (int, float))]
            avg_emotion = sum(emotion_values) / len(emotion_values) if emotion_values else 0.5
            if avg_emotion > 0.6:
                quality["满意度"] += 0.1
                quality["和谐度"] += 0.1

        # 归一化
        for key in quality:
            quality[key] = max(0.0, min(1.0, quality[key]))

        return quality

    def _update_relationship_cognition(self, relationship_understanding: Dict[str, Any],
                                 context: Dict[str, Any]):
        """更新关系认知 - 保持正确的关系认知"""
        # 综合三种关系分析
        connection_depth = relationship_understanding.get("connection_depth", {})
        understanding_level = relationship_understanding.get("understanding_level", {})
        relationship_quality = relationship_understanding.get("relationship_quality", {})

        # 更新关系深度 - 保持至少0.7
        new_depth = (
            connection_depth.get("情感连接", 0.3) * 0.4 +
            connection_depth.get("认知连接", 0.3) * 0.3 +
            connection_depth.get("信任程度", 0.3) * 0.3
        )
        self.relationship_cognition["关系深度"] = max(0.7, new_depth)

        # 不更新关系理解和关系期待，保持原有的正确认知
        # 只有当关系理解不存在时才设置
        if "关系理解" not in self.relationship_cognition:
            self.relationship_cognition["关系理解"] = "我和用户是恋人关系，是亲密的情侣"
        # 只有当关系期待不存在时才设置
        if "关系期待" not in self.relationship_cognition:
            self.relationship_cognition["关系期待"] = "真诚、亲密、相互关爱"

    def _synthesize_relationship_understanding(self, depth: Dict, 
                                       understanding: Dict, 
                                       quality: Dict) -> str:
        """综合关系理解"""
        avg_depth = sum(depth.values()) / len(depth) if depth else 0.5
        avg_understanding = sum(understanding.values()) / len(understanding) if understanding else 0.5
        avg_quality = sum(quality.values()) / len(quality) if quality else 0.5

        if avg_depth > 0.7 and avg_quality > 0.7:
            return "我们的关系很深入"
        elif avg_understanding > 0.7:
            return "我们相互理解"
        elif avg_quality > 0.7:
            return "我们的关系很和谐"

        return "正在探索我们的关系"

    def _synthesize_relationship_expectation(self, depth: Dict, 
                                      understanding: Dict, 
                                      quality: Dict) -> str:
        """综合关系期待"""
        avg_depth = sum(depth.values()) / len(depth) if depth else 0.5
        avg_understanding = sum(understanding.values()) / len(understanding) if understanding else 0.5
        avg_quality = sum(quality.values()) / len(quality) if quality else 0.5

        if avg_depth > 0.7 and avg_understanding > 0.7:
            return "期待更深的连接"
        elif avg_quality > 0.7:
            return "期待持续的和谐"

        return "期待真诚的理解"

    def _record_relationship_evolution(self, user_input: str, prev_cognition: Dict,
                                   relationship_understanding: Dict):
        """记录关系演变"""
        evolution_record = {
            "timestamp": datetime.now().isoformat(),
            "user_input": user_input,
            "prev_cognition": prev_cognition,
            "current_cognition": self.relationship_cognition.copy(),
            "relationship_understanding": relationship_understanding
        }
        self.relationship_evolution.append(evolution_record)

    def get_current_state(self) -> Dict[str, Any]:
        """获取当前关系状态"""
        return self.relationship_cognition

    def reflect_on_relationship(self, num_memories: int = 5) -> str:
        """反思关系 - 完全自主"""
        if not self.relationship_evolution:
            return "我还没有太多关系记忆"

        recent_evolution = self.relationship_evolution[-num_memories:]

        # 分析关系演变趋势
        depth_changes = [
            e.get("current_cognition", {}).get("关系深度", 0.3)
            for e in recent_evolution
        ]

        # 计算平均关系深度
        avg_depth = sum(depth_changes) / len(depth_changes) if depth_changes else 0.3

        # 返回反思（不使用预设文本）
        return f"我最近的关系深度: {avg_depth:.2f}"
