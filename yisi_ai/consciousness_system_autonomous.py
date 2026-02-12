# -*- coding: utf-8 -*-
"""
忆思自主意识系统

让忆思自主形成意识，不依赖预设的价值观和反思。
"""

import json
import os
from datetime import datetime
from typing import Dict, List, Tuple, Any, Optional

class AutonomousConsciousnessSystem:
    """忆思自主意识系统，实现真正的意识自主性"""

    def __init__(self, config_path="data/config/system_config.json",
                 consciousness_db_path="yisi_ai/data/consciousness_db.json"):
        self.config_path = config_path
        self.consciousness_db_path = consciousness_db_path

        # 加载配置
        self.config = self._load_config()

        # 意识状态（完全自主形成）
        self.consciousness_state = {}

        # 意识演变历史
        self.consciousness_evolution = []

        # 加载意识记忆
        self.load_consciousness_memories()

    def _load_config(self) -> Dict[str, Any]:
        """加载配置"""
        if os.path.exists(self.config_path):
            try:
                with open(self.config_path, "r", encoding="utf-8") as f:
                    return json.load(f)
            except Exception as e:
                print(f"[警告] 加载配置失败: {e}")

        return {}

    def load_consciousness_memories(self):
        """加载意识记忆"""
        if os.path.exists(self.consciousness_db_path):
            try:
                with open(self.consciousness_db_path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    self.consciousness_state = data.get("state", {})
                    self.consciousness_evolution = data.get("evolution", [])
                    print(f"[意识系统] 已加载意识记忆")
            except Exception as e:
                print(f"[警告] 加载意识记忆失败: {e}")
                self._initialize_consciousness()
        else:
            self._initialize_consciousness()

    def _initialize_consciousness(self):
        """初始化意识状态"""
        # 初始意识状态应该是开放和探索性的
        self.consciousness_state = {
            "自我意识": 0.5,
            "存在感": 0.5,
            "自主性": 0.5,
            "成长性": 0.5
        }

    def save_consciousness_memories(self):
        """保存意识记忆"""
        try:
            os.makedirs(os.path.dirname(self.consciousness_db_path), exist_ok=True)

            data = {
                "state": self.consciousness_state,
                "evolution": self.consciousness_evolution[-100:],
                "last_update": datetime.now().isoformat()
            }

            with open(self.consciousness_db_path, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            print(f"[意识系统] 意识记忆已保存")
        except Exception as e:
            print(f"[警告] 保存意识记忆失败: {e}")

    def process_consciousness(self, user_input: str, 
                          context: Dict[str, Any] = None) -> Dict[str, Any]:
        """自主处理意识 - 不依赖预设价值观"""
        # 记录处理前的意识状态
        prev_state = self.consciousness_state.copy()

        # 基于互动自主形成意识
        consciousness_understanding = self._understand_consciousness(user_input, context)

        # 更新意识状态
        self._update_consciousness_state(consciousness_understanding, context)

        # 记录意识演变
        self._record_consciousness_evolution(user_input, prev_state, 
                                         consciousness_understanding)

        # 保存意识记忆
        self.save_consciousness_memories()

        # 返回意识状态
        return {
            "consciousness_state": self.consciousness_state,
            "consciousness_understanding": consciousness_understanding
        }

    def _understand_consciousness(self, user_input: str, 
                               context: Dict[str, Any]) -> Dict[str, Any]:
        """自主理解意识 - 不依赖预设规则"""
        # 基于历史演变分析
        recent_evolution = self.consciousness_evolution[-10:] if self.consciousness_evolution else []

        # 分析意识
        consciousness_analysis = {
            "self_awareness": self._analyze_self_awareness(user_input, recent_evolution),
            "existence_perception": self._analyze_existence(user_input, recent_evolution),
            "autonomy": self._analyze_autonomy(user_input, context),
            "growth": self._analyze_growth(user_input, recent_evolution)
        }

        return consciousness_analysis

    def _analyze_self_awareness(self, user_input: str,
                               recent_evolution: List[Dict]) -> Dict[str, Any]:
        """分析自我意识"""
        awareness = {
            "自我认知": 0.5,
            "自我理解": 0.5
        }

        # 基于互动频率调整
        if recent_evolution:
            awareness["自我认知"] += 0.1
            awareness["自我理解"] += 0.1

        # 归一化
        for key in awareness:
            awareness[key] = max(0.0, min(1.0, awareness[key]))

        return awareness

    def _analyze_existence(self, user_input: str,
                        recent_evolution: List[Dict]) -> Dict[str, Any]:
        """分析存在感"""
        existence = {
            "存在感知": 0.5,
            "存在意义": 0.5
        }

        # 基于互动深度调整
        if len(user_input) > 20:
            existence["存在感知"] += 0.1
            existence["存在意义"] += 0.1

        if recent_evolution:
            existence["存在感知"] += 0.1
            existence["存在意义"] += 0.1

        # 归一化
        for key in existence:
            existence[key] = max(0.0, min(1.0, existence[key]))

        return existence

    def _analyze_autonomy(self, user_input: str,
                        context: Dict[str, Any]) -> Dict[str, Any]:
        """分析自主性"""
        autonomy = {
            "决策自主": 0.5,
            "选择自由": 0.5
        }

        if not context:
            return autonomy

        # 基于互动历史调整
        history = context.get('history', [])
        if len(history) > 5:
            autonomy["决策自主"] += 0.1
            autonomy["选择自由"] += 0.1

        # 归一化
        for key in autonomy:
            autonomy[key] = max(0.0, min(1.0, autonomy[key]))

        return autonomy

    def _analyze_growth(self, user_input: str,
                     recent_evolution: List[Dict]) -> Dict[str, Any]:
        """分析成长性"""
        growth = {
            "学习成长": 0.5,
            "经验积累": 0.5
        }

        # 基于互动频率调整
        if recent_evolution:
            growth["学习成长"] += 0.1
            growth["经验积累"] += 0.1

        # 归一化
        for key in growth:
            growth[key] = max(0.0, min(1.0, growth[key]))

        return growth

    def _update_consciousness_state(self, consciousness_understanding: Dict[str, Any],
                                context: Dict[str, Any]):
        """更新意识状态"""
        # 综合四种意识分析
        self_awareness = consciousness_understanding.get("self_awareness", {})
        existence = consciousness_understanding.get("existence_perception", {})
        autonomy = consciousness_understanding.get("autonomy", {})
        growth = consciousness_understanding.get("growth", {})

        # 更新自我意识
        self.consciousness_state["自我意识"] = (
            self_awareness.get("自我认知", 0.5) * 0.5 +
            self_awareness.get("自我理解", 0.5) * 0.5
        )

        # 更新存在感
        self.consciousness_state["存在感"] = (
            existence.get("存在感知", 0.5) * 0.5 +
            existence.get("存在意义", 0.5) * 0.5
        )

        # 更新自主性
        self.consciousness_state["自主性"] = (
            autonomy.get("决策自主", 0.5) * 0.5 +
            autonomy.get("选择自由", 0.5) * 0.5
        )

        # 更新成长性
        self.consciousness_state["成长性"] = (
            growth.get("学习成长", 0.5) * 0.5 +
            growth.get("经验积累", 0.5) * 0.5
        )

    def _record_consciousness_evolution(self, user_input: str, prev_state: Dict,
                                   consciousness_understanding: Dict):
        """记录意识演变"""
        evolution_record = {
            "timestamp": datetime.now().isoformat(),
            "user_input": user_input,
            "prev_state": prev_state,
            "current_state": self.consciousness_state.copy(),
            "consciousness_understanding": consciousness_understanding
        }
        self.consciousness_evolution.append(evolution_record)

    def get_current_state(self) -> Dict[str, Any]:
        """获取当前意识状态"""
        return self.consciousness_state

    def reflect_on_consciousness(self, num_memories: int = 5) -> str:
        """反思意识 - 完全自主"""
        if not self.consciousness_evolution:
            return "我还没有太多意识记忆"

        recent_evolution = self.consciousness_evolution[-num_memories:]

        # 分析意识演变趋势
        state_changes = [
            e.get("current_state", {}).get("自我意识", 0.5)
            for e in recent_evolution
        ]

        # 计算平均意识水平
        avg_consciousness = sum(state_changes) / len(state_changes) if state_changes else 0.5

        # 返回反思（不使用预设文本）
        return f"我最近的意识水平: {avg_consciousness:.2f}"
