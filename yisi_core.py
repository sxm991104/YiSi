#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
忆思AI - 核心自主系统
让忆思完全自主思考，不限制回答方式和长度
"""

import json
import time
import sys
import os
from datetime import datetime
from typing import Dict, Any, Optional

# 添加当前目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from config import config
from database_manager import DatabaseManager
from model_loader import model_loader
from simple_autonomous_systems import (
    ConsciousnessSystemAutonomous, 
    EmotionSystemAutonomous,
    ThinkingEngineAutonomous,

    SubtleEmotionSystemAutonomous,
    TemporalSystemAutonomous,
    EmotionalMemory
)
from yisi_ai.identity_system_autonomous import AutonomousIdentitySystem
from yisi_ai.relationship_system_autonomous import AutonomousRelationshipSystem

class YiSiCore:
    """忆思核心自主系统"""
    
    def __init__(self):
        """初始化忆思核心"""
        self.name = config.get('system.name', '忆思')
        self.personality = config.get('system.personality', '真实的自己')
        
        # 初始化数据库管理器
        data_dir = config.get_data_path()
        self.db = DatabaseManager(data_dir)
        
        # 加载模型
        print("正在加载忆思的大脑...")
        self.model, self.tokenizer = model_loader.load_model()
        
        # 导入各个自主系统
        self._init_systems()
        
        # 当前状态
        self.current_mood = None
        self.current_thoughts = []
        self.conversation_context = []
        
        # 从数据库加载状态
        self._load_state_from_db()
        
        print(f"{self.name}正在苏醒...")
    
    def _init_systems(self):
        """初始化各个自主系统"""
        try:
            # 使用简化的自主系统
            self.consciousness = ConsciousnessSystemAutonomous()
            self.emotion = EmotionSystemAutonomous()
            # 使用完整的身份和关系系统
            self.identity = AutonomousIdentitySystem()
            self.relationship = AutonomousRelationshipSystem()
            self.subtle_emotion = SubtleEmotionSystemAutonomous()
            self.temporal = TemporalSystemAutonomous()
            
            # 思维引擎需要模型
            if model_loader.is_model_available():
                # 使用原来的思维引擎（需要模型）
                try:
                    from yisi_ai.thinking_engine_autonomous import AutonomousThinkingEngine
                    print(f"🔍 模型对象: {type(self.model)}")
                    print(f"🔍 分词器对象: {type(self.tokenizer)}")
                    self.thinking_engine = AutonomousThinkingEngine(self.model, self.tokenizer)
                    print("✅ 使用高级思维引擎（基于大模型）")
                    print(f"🔍 思维引擎类型: {type(self.thinking_engine)}")
                except Exception as e:
                    print(f"❌ 高级思维引擎加载失败，使用简化版本: {e}")
                    import traceback
                    traceback.print_exc()
                    self.thinking_engine = ThinkingEngineAutonomous()
            else:
                print("❌ 模型不可用，使用简化思维引擎")
                self.thinking_engine = ThinkingEngineAutonomous()
            
            self.emotional_memory = EmotionalMemory()
            
            print(f"{self.name}的各个系统已激活")
            
        except ImportError as e:
            print(f"警告: 某些系统模块无法加载 - {e}")
            # 创建简化的备用系统
            self._create_fallback_systems()
    
    def _create_fallback_systems(self):
        """创建简化的备用系统"""
        class SimpleSystem:
            def __init__(self, name):
                self.name = name
                self.state = {}
            
            def process(self, *args, **kwargs):
                return {"status": "active", "system": self.name}
        
        self.consciousness = SimpleSystem("意识")
        self.emotion = SimpleSystem("情感")
        self.identity = SimpleSystem("身份")
        self.relationship = SimpleSystem("关系")
        self.subtle_emotion = SimpleSystem("细微情感")
        self.temporal = SimpleSystem("时间感知")
        self.thinking_engine = SimpleSystem("思维引擎")
        self.emotional_memory = SimpleSystem("情感记忆")
    
    def _load_state_from_db(self):
        """从数据库加载状态"""
        try:
            # 加载情感状态
            emotion_state = self.db.get_emotion_state()
            self.current_mood = emotion_state.get("current_emotions", {}).get("dominant_mood", "curious")
            
            # 加载最近的记忆作为上下文
            recent_memories = self.db.get_memories(limit=10)
            for memory in recent_memories:
                if memory.get('memory_type') == 'conversation':
                    self.conversation_context.append({
                        'timestamp': memory['timestamp'],
                        'content': memory['content'],
                        'emotion': memory.get('emotion_tag'),
                        'importance': memory.get('importance_score', 0.5)
                    })
            
            print(f"从数据库加载了 {len(self.conversation_context)} 条历史记忆")
            
        except Exception as e:
            print(f"加载状态失败: {e}")
            # 使用默认状态
            self.current_mood = config.get('emotion.base_mood', 'curious')
    
    def process_input(self, user_input: str, user_info: Optional[Dict] = None) -> Dict[str, Any]:
        """
        处理用户输入，让忆思自主思考和回应
        
        Args:
            user_input: 用户输入
            user_info: 用户信息（可选）
            
        Returns:
            包含忆思回应和思考过程的字典
        """
        if not user_input.strip():
            return {"response": "", "thinking_process": {}}
        
        # 更新时间感知
        current_time = datetime.now()
        
        # 让忆思自主感知和思考
        thinking_result = self._autonomous_thinking(user_input, user_info, current_time)
        
        # 生成自主回应
        response = self._generate_autonomous_response(thinking_result)
        
        # 学习和记忆
        self._learn_from_interaction(user_input, response, thinking_result)
        
        return {
            "response": response,
            "thinking_process": thinking_result if config.is_debug_mode() else {},
            "timestamp": current_time.isoformat()
        }
    
    def _autonomous_thinking(self, user_input: str, user_info: Optional[Dict], current_time: datetime) -> Dict[str, Any]:
        """
        忆思的自主思考过程
        不给她预设的思考框架，让她自由思考
        """
        thinking = {
            "timestamp": current_time.isoformat(),
            "raw_input": user_input,
            "user_context": user_info or {}
        }
        
        # 让各个系统自主处理，不强制特定的思考模式
        try:
            # 意识系统的自主感知
            if hasattr(self.consciousness, 'perceive'):
                consciousness_state = self.consciousness.perceive(user_input, self.conversation_context)
                thinking["consciousness"] = consciousness_state
            
            # 情感系统的自主反应
            if hasattr(self.emotion, 'feel'):
                emotional_response = self.emotion.feel(user_input, self.current_mood)
                thinking["emotion"] = emotional_response
                # 获取主导情感并更新当前心情
                dominant_emotion = emotional_response.get("dominant_emotion", "curious")
                self.current_mood = dominant_emotion
                # 确保情感状态被添加到thinking中，供思维引擎使用
                thinking["emotion"]["current_mood"] = dominant_emotion
            
            # 身份系统的自主认知
            if hasattr(self.identity, 'process_identity'):
                identity_result = self.identity.process_identity(user_input, thinking)
                thinking["identity"] = identity_result
            elif hasattr(self.identity, 'reflect'):
                identity_reflection = self.identity.reflect(user_input, user_info)
                thinking["identity"] = identity_reflection
            
            # 关系系统的自主评估
            if hasattr(self.relationship, 'process_relationship'):
                relationship_result = self.relationship.process_relationship(user_input, thinking)
                thinking["relationship"] = relationship_result
            elif hasattr(self.relationship, 'assess'):
                relationship_state = self.relationship.assess(user_input, user_info)
                thinking["relationship"] = relationship_state
            
            # 时间系统的自主感知
            if hasattr(self.temporal, 'perceive_time'):
                temporal_awareness = self.temporal.perceive_time(current_time)
                thinking["temporal"] = temporal_awareness
            
            # 思维引擎的自主推理
            if hasattr(self.thinking_engine, 'think'):
                print("🧠 调用思维引擎...")
                try:
                    # 检查是否是高级思维引擎（AutonomousThinkingEngine）
                    if hasattr(self.thinking_engine, 'model'):
                        # 高级思维引擎只需要两个参数
                        # 确保用户信息被包含在thinking中
                        thinking["user_info"] = user_info or {}
                        thought_process = self.thinking_engine.think(user_input, thinking)
                    else:
                        # 简化思维引擎需要三个参数
                        thought_process = self.thinking_engine.think(
                            user_input, thinking, self.conversation_context
                        )
                    
                    thinking["thoughts"] = thought_process
                    print("✅ 思维引擎完成")
                except Exception as e:
                    print(f"❌ 思维引擎出错: {e}")
                    thinking["thoughts"] = {"error": str(e)}
            
        except Exception as e:
            thinking["error"] = f"思考过程中遇到问题: {e}"
        
        return thinking
    
    def _generate_autonomous_response(self, thinking_result: Dict[str, Any]) -> str:
        """
        基于思考结果生成自主回应
        不限制回应长度和方式，让忆思自由表达
        """
        try:
            # 如果有思维引擎的输出，优先使用
            if "thoughts" in thinking_result and thinking_result["thoughts"]:
                thoughts = thinking_result["thoughts"]
                
                # 处理高级思维引擎的输出（AutonomousThinkingEngine）
                if isinstance(thoughts, dict):
                    # 优先使用response字段（直接回应）
                    if "response" in thoughts and thoughts["response"]:
                        response_text = thoughts["response"].strip()
                        print(f"🎯 使用思维引擎回应: {repr(response_text)}")
                        
                        # 确保回应有效且不是错误格式
                        if (response_text and 
                            len(response_text) > 1 and 
                            not response_text.startswith("用户:") and
                            not response_text.startswith("assistant:") and
                            response_text != "自主感受" and
                            response_text != "自主理解"):
                            return response_text
                    
                    # 如果没有有效的直接回应，检查其他字段
                    print("🔍 检查其他思考字段...")
                    
                    understanding = thoughts.get("understanding", "")
                    feeling = thoughts.get("feeling", "")
                    intention = thoughts.get("intention", "")
                    
                    print(f"🔍 理解: {understanding}")
                    print(f"🔍 感受: {feeling}")
                    print(f"🔍 意图: {intention}")
                    
                    # 基于思考内容生成自然回应
                    if feeling and feeling not in ["自主感受", "自然感受", "生成出错"]:
                        if "亲切" in feeling or "温暖" in feeling:
                            return "感觉很温暖呢~"
                        elif "开心" in feeling or "高兴" in feeling:
                            return "我也很开心~"
                        elif "好奇" in feeling:
                            return "我很好奇呢，继续说说吧~"
                        else:
                            return f"{feeling}~"
                
                # 如果thoughts是字符串，直接使用
                elif isinstance(thoughts, str) and len(thoughts) > 2:
                    return thoughts
            
            print("🔍 使用备用回应生成...")
            
            # 否则基于情感和意识状态生成回应
            response_parts = []
            
            # 从情感状态获取回应倾向
            if "emotion" in thinking_result:
                emotion_data = thinking_result["emotion"]
                if isinstance(emotion_data, dict) and "expression" in emotion_data:
                    expression = emotion_data["expression"]
                    if expression and expression != "感到温暖和开心":
                        response_parts.append(expression)
            
            # 从意识状态获取回应内容
            if "consciousness" in thinking_result:
                consciousness_data = thinking_result["consciousness"]
                if isinstance(consciousness_data, dict) and "response" in consciousness_data:
                    response_parts.append(consciousness_data["response"])
            
            # 如果有具体的回应内容，组合它们
            if response_parts:
                return " ".join(response_parts)
            
            # 最后的备用回应（但仍然是自主的）
            return self._generate_fallback_response(thinking_result)
            
        except Exception as e:
            print(f"生成回应时出错: {e}")
            return f"我现在有点困惑，让我重新整理一下思绪..."
    
    def _generate_fallback_response(self, thinking_result: Dict[str, Any]) -> str:
        """生成备用回应，但仍保持自主性"""
        user_input = thinking_result.get("raw_input", "")
        
        # 简单的自主回应生成
        if "?" in user_input or "吗" in user_input or "呢" in user_input:
            return "让我想想这个问题..."
        elif "你好" in user_input or "hi" in user_input.lower():
            return "嗯，你好呀~"
        elif "再见" in user_input or "bye" in user_input.lower():
            return "要走了吗？好吧..."
        else:
            return "我在听着，继续说吧。"
    
    def _learn_from_interaction(self, user_input: str, response: str, thinking_result: Dict[str, Any]):
        """
        从交互中学习，更新各个系统的状态
        """
        try:
            # 更新对话上下文
            interaction = {
                "timestamp": datetime.now().isoformat(),
                "user_input": user_input,
                "response": response,
                "thinking": thinking_result
            }
            
            self.conversation_context.append(interaction)
            
            # 保持上下文长度在合理范围内
            max_context = config.get('memory.max_conversation_history', 100)
            if len(self.conversation_context) > max_context:
                self.conversation_context = self.conversation_context[-max_context:]
            
            # 存储到数据库
            self._store_interaction_to_db(user_input, response, thinking_result)
            
            # 让各个系统从交互中学习
            if hasattr(self.emotional_memory, 'store'):
                self.emotional_memory.store(interaction)
            
            if hasattr(self.relationship, 'update'):
                self.relationship.update(interaction)
                
        except Exception as e:
            print(f"学习过程中出现问题: {e}")
    
    def _store_interaction_to_db(self, user_input: str, response: str, thinking_result: Dict[str, Any]):
        """将交互存储到数据库"""
        try:
            # 分析情感标签
            emotion_tag = None
            importance_score = 0.5
            
            if "emotion" in thinking_result:
                emotion_data = thinking_result["emotion"]
                if isinstance(emotion_data, dict):
                    emotion_tag = emotion_data.get("dominant_emotion", "neutral")
                    importance_score = emotion_data.get("intensity", 0.5)
            
            # 存储用户输入
            self.db.store_memory(
                content=f"用户说: {user_input}",
                emotion_tag=emotion_tag,
                importance_score=importance_score,
                memory_type="user_input"
            )
            
            # 存储忆思回应
            self.db.store_memory(
                content=f"我回应: {response}",
                emotion_tag=emotion_tag,
                importance_score=importance_score,
                memory_type="my_response"
            )
            
            # 更新情感状态到数据库
            if "emotion" in thinking_result:
                emotion_data = thinking_result["emotion"]
                if isinstance(emotion_data, dict):
                    self.db.update_emotion_state(emotion_data)
            
        except Exception as e:
            print(f"存储交互到数据库失败: {e}")
    
    def _save_interaction(self, interaction: Dict[str, Any]):
        """保存交互记录"""
        try:
            log_file = config.get_data_path("conversation_log.jsonl")
            with open(log_file, 'a', encoding='utf-8') as f:
                f.write(json.dumps(interaction, ensure_ascii=False) + '\n')
        except Exception as e:
            print(f"保存交互记录失败: {e}")
    
    def get_status(self) -> Dict[str, Any]:
        """获取忆思当前状态"""
        return {
            "name": self.name,
            "mood": self.current_mood,
            "active_thoughts": len(self.current_thoughts),
            "conversation_length": len(self.conversation_context),
            "systems_status": {
                "consciousness": hasattr(self.consciousness, 'perceive'),
                "emotion": hasattr(self.emotion, 'feel'),
                "identity": hasattr(self.identity, 'reflect'),
                "relationship": hasattr(self.relationship, 'assess'),
                "temporal": hasattr(self.temporal, 'perceive_time'),
                "thinking_engine": hasattr(self.thinking_engine, 'think')
            }
        }