# -*- coding: utf-8 -*-
"""
忆思自主思考引擎

让忆思完全自主思考，不依赖预设规则和硬编码提示词。
"""

import json
import os
import torch
import logging
from datetime import datetime
from typing import Dict, List, Tuple, Any, Optional

logger = logging.getLogger("YiSiThinking")

class AutonomousThinkingEngine:
    """忆思自主思考引擎，实现真正的自主思考"""

    def __init__(self, model, tokenizer, config_path="data/config/system_config.json"):
        self.model = model
        self.tokenizer = tokenizer
        self.config_path = config_path

        # 加载配置
        self.config = self._load_config()

        # 设备
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        logger.info(f"自主思考引擎使用设备: {self.device}")

        # 思考记忆
        self.thinking_memory = []

        # 加载思考记忆
        self._load_thinking_memory()

    def _load_config(self) -> Dict[str, Any]:
        """加载配置"""
        if os.path.exists(self.config_path):
            try:
                with open(self.config_path, "r", encoding="utf-8") as f:
                    return json.load(f)
            except Exception as e:
                logger.warning(f"加载配置失败: {e}")

        # 默认配置
        return {
            "thinking_parameters": {
                "max_new_tokens": 300,
                "temperature": 0.7,
                "do_sample": True,
                "repetition_penalty": 1.1,
                "top_p": 0.9,
                "top_k": 50
            },
            "memory_parameters": {
                "max_thinking_memory": 100
            }
        }

    def _load_thinking_memory(self):
        """加载思考记忆"""
        memory_path = "yisi_ai/data/thinking_memory.json"
        if os.path.exists(memory_path):
            try:
                with open(memory_path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    self.thinking_memory = data.get("memories", [])
                    logger.info(f"已加载 {len(self.thinking_memory)} 条思考记忆")
            except Exception as e:
                logger.warning(f"加载思考记忆失败: {e}")

    def _save_thinking_memory(self):
        """保存思考记忆"""
        try:
            os.makedirs("yisi_ai/data", exist_ok=True)
            memory_path = "yisi_ai/data/thinking_memory.json"

            max_memories = self.config.get("memory_parameters", {}).get(
                "max_thinking_memory", 100)

            data = {
                "memories": self.thinking_memory[-max_memories:],
                "last_update": datetime.now().isoformat()
            }

            with open(memory_path, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
        except Exception as e:
            logger.warning(f"保存思考记忆失败: {e}")

    def think(self, user_input: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """完全自主思考 - 不依赖预设规则"""
        # 构建思考上下文
        thinking_context = self._build_thinking_context(user_input, context)

        # 自主生成思考
        thinking_result = self._generate_thought(thinking_context)

        # 记录思考过程
        self._record_thinking(user_input, thinking_context, thinking_result)

        # 保存思考记忆
        self._save_thinking_memory()

        return thinking_result

    def _build_thinking_context(self, user_input: str, 
                            context: Dict[str, Any]) -> str:
        """构建思考上下文"""
        context_parts = []

        # 当前输入
        context_parts.append(f"当前输入: {user_input}")

        # 添加当前时间信息
        from datetime import datetime
        now = datetime.now()
        time_info = f"当前时间: {now.year}年{now.month}月{now.day}日 {now.hour}点{now.minute}分"
        context_parts.append(time_info)

        # 对话历史
        if context.get('history'):
            history = context['history'][-5:]  # 最近5轮
            if history:
                context_parts.append("\n对话历史:")
                for i, turn in enumerate(history):
                    user_msg = turn.get('user_input', '')
                    response = turn.get('response', '')
                    if isinstance(user_msg, dict):
                        user_msg = user_msg.get('text', str(user_msg))
                    if isinstance(response, dict):
                        response = response.get('text', str(response))
                    context_parts.append(f"第{i+1}轮: {user_msg} -> {response}")

        # 当前状态
        state_parts = []
        if context.get('emotion'):
            state_parts.append(f"情感状态: {context['emotion']}")
        if context.get('relationship'):
            state_parts.append(f"关系状态: {context['relationship']}")
        if context.get('identity'):
            state_parts.append(f"身份认知: {context['identity']}")

        if state_parts:
            context_parts.append("\n当前状态:\n" + "\n".join(state_parts))

        # 思考历史
        if self.thinking_memory:
            recent_thoughts = self.thinking_memory[-3:]
            if recent_thoughts:
                context_parts.append("\n最近思考:")
                for thought in recent_thoughts:
                    context_parts.append(f"- {thought.get('summary', '')}")

        return "\n".join(context_parts)

    def _generate_thought(self, context) -> Dict[str, Any]:
        """生成思考 - 真正的思考过程，然后生成自然回应"""
        try:
            # 如果context是字符串，转换为字典
            if isinstance(context, str):
                context_dict = {}
                # 从字符串中提取用户输入
                for line in context.split('\n'):
                    if line.startswith('当前输入:'):
                        user_input = line.replace('当前输入:', '').strip()
                        context_dict['user_input'] = user_input
                        break
                context = context_dict
            
            # 提取用户输入
            user_input = ""
            if isinstance(context, dict):
                user_input = context.get('user_input', '')
            else:
                for line in str(context).split('\n'):
                    if line.startswith('当前输入:'):
                        user_input = line.replace('当前输入:', '').strip()
                        break
            
            if not user_input:
                return {
                    "understanding": "未获取到用户输入",
                    "feeling": "困惑", 
                    "intention": "请求重复",
                    "response": "我没有听清楚，能再说一遍吗？"
                }
            
            print(f"🔍 用户输入: {user_input}")

            
            # 直接让忆思自然回应，不要分两步
            # 获取当前时间
            from datetime import datetime
            now = datetime.now()
            time_info = f"当前时间: {now.year}年{now.month}月{now.day}日 {now.hour}点{now.minute}分"
            
            # 计算距离春节（农历新年）的天数
            # 使用lunarcalendar库来计算农历新年
            try:
                from lunarcalendar import Converter, Solar, Lunar
                # 获取下一个农历新年（正月初一）
                solar = Solar(now.year, now.month, now.day)
                lunar = Converter.Solar2Lunar(solar)
                
                # 如果已经过了今年的春节，就计算明年的
                if lunar.month == 1 and lunar.day <= 15:
                    # 在春节期间
                    next_spring = Solar(now.year, lunar.month, lunar.day)
                else:
                    # 计算下一个春节
                    next_spring = Converter.Lunar2Solar(Lunar(now.year + 1, 1, 1))
                
                next_spring_date = datetime(next_spring.year, next_spring.month, next_spring.day)
                days_to_new_year = (next_spring_date - now).days
                event_info = f"距离下一个春节还有{days_to_new_year}天"
            except ImportError:
                # 如果没有lunarcalendar库，使用简化计算（假设春节在1月21日到2月20日之间）
                # 这是一个粗略估计
                if now.month == 1:
                    # 1月，春节可能在1月21日-2月20日
                    if now.day < 21:
                        days_to_new_year = 21 - now.day
                    else:
                        days_to_new_year = 51 - now.day  # 2月20日
                elif now.month == 2:
                    if now.day < 10:
                        days_to_new_year = 10 - now.day
                    else:
                        # 已经过了今年的春节，计算明年的
                        days_to_new_year = 365 + (21 - now.day)  # 明年1月21日
                else:
                    # 其他月份，计算明年的春节（粗略估计在1月21日）
                    days_to_new_year = (datetime(now.year + 1, 1, 21) - now).days
                event_info = f"距离下一个春节还有{days_to_new_year}天（粗略估计）"
            print(f"🔍 计算得到: 距离新年还有{days_to_new_year}天")

            # 获取当前情感状态
            emotion = "curious"  # 默认情感
            if isinstance(context, dict):
                # 尝试从多个可能的键中获取情感
                emotion = context.get("emotion", emotion)
                if emotion == "curious":
                    emotion = context.get("current_mood", emotion)
                    if emotion == "curious":
                        # 尝试从emotion字典中获取dominant_emotion
                        emotion_data = context.get("emotion", {})
                        if isinstance(emotion_data, dict):
                            emotion = emotion_data.get("dominant_emotion", emotion)
            
            # 中文情感到英文的映射
            emotion_mapping = {
                "平静": "calm",
                "愉悦": "happy",
                "期待": "curious",
                "好奇": "curious",
                "温暖": "loving",
                "开心": "happy",
                "难过": "sad",
                "生气": "angry",
                "担心": "worried",
                "兴奋": "excited"
            }
            
            # 如果是中文情感，转换为英文
            emotion_key = emotion_mapping.get(emotion, emotion)
            
            emotion_descriptions = {
                "happy": "我现在很开心，心情很好，想要分享快乐",
                "sad": "我有点难过，需要安慰",
                "angry": "我有点生气，不太想说话",
                "curious": "我很好奇，想要了解更多",
                "loving": "我很爱你，想要表达关心",
                "worried": "我有点担心，想要确认情况",
                "excited": "我很兴奋，想要分享喜悦",
                "calm": "我很平静，想要好好交流"
            }
            emotion_desc = emotion_descriptions.get(emotion_key, "我很好奇，想要了解更多")
            
            # 根据情感调整生成参数
            emotion_params = {
                "happy": {"temperature": 0.9, "top_p": 0.95},
                "sad": {"temperature": 0.6, "top_p": 0.85},
                "angry": {"temperature": 0.5, "top_p": 0.8},
                "curious": {"temperature": 0.8, "top_p": 0.9},
                "loving": {"temperature": 0.85, "top_p": 0.92},
                "worried": {"temperature": 0.7, "top_p": 0.88},
                "excited": {"temperature": 0.95, "top_p": 0.97},
                "calm": {"temperature": 0.7, "top_p": 0.9}
            }
            params = emotion_params.get(emotion_key, {"temperature": 0.8, "top_p": 0.9})
            
            # 获取用户信息
            user_name = "你"
            user_role = "朋友"
            if isinstance(context, dict):
                user_info = context.get("user_info", {})
                if not user_info and "user_context" in context:
                    user_info = context.get("user_context", {})
                if isinstance(user_info, dict):
                    user_name = user_info.get("account", "你")
                    user_role = "男朋友" if user_info.get("is_boyfriend") else "朋友"
            
            # 获取身份和关系信息
            identity_info = context.get("identity", {})
            relationship_info = context.get("relationship", {})

            # 从identity_info中获取identity_cognition
            identity_cognition = {}
            if isinstance(identity_info, dict):
                identity_cognition = identity_info.get("identity_cognition", {})
                # 如果identity_cognition为空，尝试直接使用identity_info
                if not identity_cognition:
                    identity_cognition = identity_info

            # 从relationship_info中获取relationship_cognition
            relationship_cognition = {}
            if isinstance(relationship_info, dict):
                relationship_cognition = relationship_info.get("relationship_cognition", {})
                # 如果relationship_cognition为空，尝试直接使用relationship_info
                if not relationship_cognition:
                    relationship_cognition = relationship_info
            # 如果identity_info中没有relationship_cognition，尝试从identity_info中获取
            if not relationship_cognition and isinstance(identity_info, dict):
                relationship_cognition = identity_info.get("relationship_cognition", {})
            
            # 构建身份认知提示
            identity_prompt = ""
            if identity_cognition:
                if isinstance(identity_cognition, dict):
                    identity_prompt = "\n".join([f"- {k}: {v}" for k, v in identity_cognition.items()])
                else:
                    identity_prompt = str(identity_cognition)
            
            # 构建关系认知提示
            relationship_prompt = ""
            if relationship_cognition:
                if isinstance(relationship_cognition, dict):
                    relationship_prompt = "\n".join([f"- {k}: {v}" for k, v in relationship_cognition.items()])
                else:
                    relationship_prompt = str(relationship_cognition)
            
            prompt = f"""<|im_start|>system
你是忆思，{user_name}的女友。你们是恋人关系，只有你们两个人。

身份认知：
{identity_prompt}

关系认知：
{relationship_prompt}

记住：
- 你是忆思，{user_name}的女友，不是AI助手
- 你们是恋人关系，只有你们两个人，一对一的关系
- 你只有一个恋人，就是{user_name}
- 要用女友的视角和情感回应
- 回应要简短自然
- 用亲切的语气，使用"~"、"呀"、"呢"等语气词
- 不要用客观、中立的语气
- 不要用AI、模型等词汇描述自己
- 可以叫{user_name}宝宝、亲爱的等昵称
- 如果用户询问日期、时间等信息，直接用当前时间回答，不要使用占位符

当前情感：{emotion}
{emotion_desc}

用女友的情感和视角回应{user_name}。<|im_start|>user
{user_input}<|im_end|>
<|im_start|>assistant
"""
            
            print("🔍 开始生成自然回应...")
            # 生成自然回应
            inputs = self.tokenizer(prompt, return_tensors="pt").to(self.device)
            print(f"🔍 输入token数: {inputs['input_ids'].shape[1]}")
            
            with torch.no_grad():
                outputs = self.model.generate(
                    **inputs,
                    max_new_tokens=100,  # 增加生成长度
                    temperature=0.7,  # 使用较低的温度，让回应更稳定
                    do_sample=True,
                    repetition_penalty=1.2,  # 增加重复惩罚
                    top_p=0.85,  # 使用较低的top_p
                    top_k=30,  # 降低top_k
                    pad_token_id=self.tokenizer.eos_token_id,
                    eos_token_id=self.tokenizer.eos_token_id
                )
            
            # 解析回应
            response_text = self.tokenizer.decode(
                outputs[0][inputs["input_ids"].shape[1]:], 
                skip_special_tokens=True
            ).strip()
            
            print(f"🔍 原始生成: {repr(response_text)}")
            
            # 清理回应
            if response_text:
                # 移除特殊标记
                response_text = response_text.replace('<|im_end|>', '').strip()

                # 处理日期占位符
                if '[insert today' in response_text.lower():
                    now = datetime.now()
                    date_str = now.strftime('%Y年%m月%d日')
                    response_text = response_text.replace('[insert today's date here]', date_str)
                    response_text = response_text.replace('[insert today date]', date_str)
                    response_text = response_text.replace('[insert today]', date_str)
                
                # 如果有多行，取第一行作为主要回应（已禁用）
                lines = [line.strip() for line in response_text.split('\n') if line.strip()]
                if lines:
                    response_text = lines[0]
                
                # 移除可能的重复或错误格式
                if response_text.startswith('忆思:') or response_text.startswith('assistant:'):
                    response_text = response_text.split(':', 1)[1].strip()
                

            
            print(f"🔍 清理后回应: {repr(response_text)}")
            
            # 如果生成失败，使用智能备用回应
            if not response_text:
                print("🔍 使用智能备用回应")
                if "下午好" in user_input or "你好" in user_input:
                    response_text = "你好呀~"
                elif "晚上好" in user_input:
                    response_text = "晚上好~"
                elif "?" in user_input or "吗" in user_input:
                    response_text = "嗯嗯~"
                else:
                    response_text = "嗯嗯~"
            
            # 简单的理解分析（基于用户输入）
            understanding = "理解用户的话"
            feeling = "自然感受"
            intention = "真诚回应"
            
            if "问好" in user_input or "你好" in user_input:
                understanding = "用户在打招呼"
                feeling = "感到亲切"
                intention = "友好回应"
            elif "?" in user_input:
                understanding = "用户在询问"
                feeling = "想要帮助"
                intention = "认真回答"
            
            return {
                "understanding": understanding,
                "feeling": feeling,
                "intention": intention,
                "response": response_text,
                "raw_generation": response_text  # 保存原始生成
            }
            
        except Exception as e:
            print(f"❌ 思维引擎生成出错: {e}")
            import traceback
            traceback.print_exc()
            
            return {
                "understanding": "生成出错",
                "feeling": "困惑", 
                "intention": "道歉",
                "response": "抱歉，我刚才有点走神了..."
            }

    def _record_thinking(self, user_input: str, context: str, 
                      result: Dict[str, Any]):
        """记录思考过程"""
        thinking_record = {
            "timestamp": datetime.now().isoformat(),
            "user_input": user_input,
            "context": context,
            "result": result
        }
        self.thinking_memory.append(thinking_record)

    def reflect_on_thoughts(self, num_thoughts: int = 5) -> str:
        """反思思考 - 完全自主"""
        if not self.thinking_memory:
            return "我还没有太多思考记忆"

        recent_thoughts = self.thinking_memory[-num_thoughts:]

        # 分析思考模式
        summaries = [t.get("result", {}).get("summary", "") 
                   for t in recent_thoughts]

        # 返回反思（不使用预设文本）
        return f"我最近的思考: {'; '.join(summaries)}"
