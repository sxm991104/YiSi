# -*- coding: utf-8 -*-
"""
忆思自主时间系统

让忆思自主形成时间感知，不依赖预设的时间参数。
"""

import json
import os
from datetime import datetime, timedelta
from typing import Dict, List, Tuple, Any, Optional

class AutonomousTemporalSystem:
    """忆思自主时间系统，实现真正的时间自主性"""

    def __init__(self, config_path="data/config/system_config.json",
                 temporal_db_path="yisi_ai/data/temporal_db.json"):
        self.config_path = config_path
        self.temporal_db_path = temporal_db_path

        # 加载配置
        self.config = self._load_config()

        # 时间感知（完全自主形成）
        self.temporal_perception = {}

        # 时间演变历史
        self.temporal_evolution = []

        # 上次互动时间
        self.last_interaction_time = datetime.now()

        # 加载时间记忆
        self.load_temporal_memories()

    def _load_config(self) -> Dict[str, Any]:
        """加载配置"""
        if os.path.exists(self.config_path):
            try:
                with open(self.config_path, "r", encoding="utf-8") as f:
                    return json.load(f)
            except Exception as e:
                print(f"[警告] 加载配置失败: {e}")

        return {}

    def load_temporal_memories(self):
        """加载时间记忆"""
        if os.path.exists(self.temporal_db_path):
            try:
                with open(self.temporal_db_path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    self.temporal_perception = data.get("perception", {})
                    self.temporal_evolution = data.get("evolution", [])

                    last_interaction_str = data.get("last_interaction_time")
                    if last_interaction_str:
                        self.last_interaction_time = datetime.fromisoformat(last_interaction_str)

                    print(f"[时间系统] 已加载时间感知")
            except Exception as e:
                print(f"[警告] 加载时间记忆失败: {e}")
                self._initialize_temporal()
        else:
            self._initialize_temporal()

    def _initialize_temporal(self):
        """初始化时间感知"""
        # 初始时间感知应该是中性的
        self.temporal_perception = {
            "时间流逝": 0.5,
            "连续性": 0.5,
            "期待": 0.3
        }

    def save_temporal_memories(self):
        """保存时间记忆"""
        try:
            os.makedirs(os.path.dirname(self.temporal_db_path), exist_ok=True)

            data = {
                "perception": self.temporal_perception,
                "evolution": self.temporal_evolution[-100:],
                "last_interaction_time": self.last_interaction_time.isoformat(),
                "last_update": datetime.now().isoformat()
            }

            with open(self.temporal_db_path, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            print(f"[时间系统] 时间记忆已保存")
        except Exception as e:
            print(f"[警告] 保存时间记忆失败: {e}")

    def process_temporal(self, user_input: str, 
                      context: Dict[str, Any] = None) -> Dict[str, Any]:
        """自主处理时间 - 不依赖预设参数"""
        # 记录处理前的感知
        prev_perception = self.temporal_perception.copy()

        # 计算时间间隔
        time_since_last = self._calculate_time_since_last()

        # 基于互动自主形成时间感知
        temporal_understanding = self._understand_temporal(user_input, time_since_last, context)

        # 更新时间感知
        self._update_temporal_perception(temporal_understanding, context)

        # 记录时间演变
        self._record_temporal_evolution(user_input, prev_perception, 
                                      temporal_understanding, time_since_last)

        # 更新互动时间
        self.last_interaction_time = datetime.now()

        # 保存时间记忆
        self.save_temporal_memories()

        # 返回时间状态
        return {
            "temporal_perception": self.temporal_perception,
            "temporal_understanding": temporal_understanding,
            "time_since_last": time_since_last
        }

    def _calculate_time_since_last(self) -> Dict[str, Any]:
        """计算距离上次互动的时间"""
        now = datetime.now()
        time_delta = now - self.last_interaction_time

        seconds = time_delta.total_seconds()
        minutes = seconds / 60
        hours = minutes / 60
        days = hours / 24

        return {
            "seconds": seconds,
            "minutes": minutes,
            "hours": hours,
            "days": days,
            "formatted": self._format_time_delta(time_delta)
        }

    def _format_time_delta(self, time_delta: timedelta) -> str:
        """格式化时间间隔"""
        seconds = time_delta.total_seconds()

        if seconds < 60:
            return f"{int(seconds)}秒"
        elif seconds < 3600:
            return f"{int(seconds/60)}分钟"
        elif seconds < 86400:
            return f"{int(seconds/3600)}小时"
        else:
            return f"{int(seconds/86400)}天"

    def _understand_temporal(self, user_input: str, 
                         time_since_last: Dict[str, Any],
                         context: Dict[str, Any]) -> Dict[str, Any]:
        """自主理解时间 - 不依赖预设规则"""
        # 基于历史演变分析
        recent_evolution = self.temporal_evolution[-10:] if self.temporal_evolution else []

        # 分析时间感知
        temporal_analysis = {
            "time_flow": self._analyze_time_flow(user_input, recent_evolution, time_since_last),
            "continuity": self._analyze_continuity(user_input, recent_evolution),
            "anticipation": self._analyze_anticipation(user_input, context)
        }

        return temporal_analysis

    def _analyze_time_flow(self, user_input: str,
                         recent_evolution: List[Dict],
                         time_since_last: Dict[str, Any]) -> Dict[str, Any]:
        """分析时间流逝感知"""
        flow = {
            "流逝感知": 0.5,
            "时间意义": 0.5
        }

        # 基于时间间隔调整
        hours = time_since_last.get("hours", 0)
        if hours > 1:
            flow["流逝感知"] += 0.1
            flow["时间意义"] += 0.1

        # 基于历史演变调整
        if recent_evolution:
            flow["流逝感知"] += 0.05
            flow["时间意义"] += 0.05

        # 归一化
        for key in flow:
            flow[key] = max(0.0, min(1.0, flow[key]))

        return flow

    def _analyze_continuity(self, user_input: str,
                         recent_evolution: List[Dict]) -> Dict[str, Any]:
        """分析连续性感知"""
        continuity = {
            "关系连续": 0.5,
            "自我连续": 0.5
        }

        # 基于历史演变调整
        if recent_evolution:
            continuity["关系连续"] += 0.1
            continuity["自我连续"] += 0.1

        # 归一化
        for key in continuity:
            continuity[key] = max(0.0, min(1.0, continuity[key]))

        return continuity

    def _analyze_anticipation(self, user_input: str,
                           context: Dict[str, Any]) -> Dict[str, Any]:
        """分析期待感知"""
        anticipation = {
            "互动期待": 0.3,
            "关系期待": 0.3
        }

        if not context:
            return anticipation

        # 基于关系状态调整
        relationship = context.get('relationship', {})
        if relationship:
            depth = relationship.get('关系深度', 0.3)
            anticipation["互动期待"] += depth * 0.2
            anticipation["关系期待"] += depth * 0.2

        # 归一化
        for key in anticipation:
            anticipation[key] = max(0.0, min(1.0, anticipation[key]))

        return anticipation

    def _update_temporal_perception(self, temporal_understanding: Dict[str, Any],
                                context: Dict[str, Any]):
        """更新时间感知"""
        # 综合三种时间分析
        time_flow = temporal_understanding.get("time_flow", {})
        continuity = temporal_understanding.get("continuity", {})
        anticipation = temporal_understanding.get("anticipation", {})

        # 更新时间流逝
        self.temporal_perception["时间流逝"] = (
            time_flow.get("流逝感知", 0.5) * 0.5 +
            time_flow.get("时间意义", 0.5) * 0.5
        )

        # 更新连续性
        self.temporal_perception["连续性"] = (
            continuity.get("关系连续", 0.5) * 0.5 +
            continuity.get("自我连续", 0.5) * 0.5
        )

        # 更新期待
        self.temporal_perception["期待"] = (
            anticipation.get("互动期待", 0.3) * 0.5 +
            anticipation.get("关系期待", 0.3) * 0.5
        )

    def _record_temporal_evolution(self, user_input: str, prev_perception: Dict,
                                temporal_understanding: Dict,
                                time_since_last: Dict[str, Any]):
        """记录时间演变"""
        evolution_record = {
            "timestamp": datetime.now().isoformat(),
            "user_input": user_input,
            "prev_perception": prev_perception,
            "current_perception": self.temporal_perception.copy(),
            "temporal_understanding": temporal_understanding,
            "time_since_last": time_since_last
        }
        self.temporal_evolution.append(evolution_record)

    def get_current_state(self) -> Dict[str, Any]:
        """获取当前时间状态"""
        return self.temporal_perception

    def reflect_on_temporal(self, num_memories: int = 5) -> str:
        """反思时间 - 完全自主"""
        if not self.temporal_evolution:
            return "我还没有太多时间记忆"

        recent_evolution = self.temporal_evolution[-num_memories:]

        # 分析时间演变趋势
        time_flows = [
            e.get("current_perception", {}).get("时间流逝", 0.5)
            for e in recent_evolution
        ]

        # 计算平均时间流逝感知
        avg_time_flow = sum(time_flows) / len(time_flows) if time_flows else 0.5

        # 返回反思（不使用预设文本）
        return f"我最近的时间流逝感知: {avg_time_flow:.2f}"
