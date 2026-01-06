# -*- coding: utf-8 -*-
import os
import json
import torch
import logging
from datetime import datetime
from typing import Dict, List, Tuple, Any, Optional
from transformers import AutoModelForCausalLM, AutoTokenizer
from yisi_ai.ai_self_learning_system import SemanticUnderstanding, CulturalUnderstanding
from yisi_ai.web_search import WebSearch
from yisi_ai.emotion_system import EmotionSystem
from yisi_ai.identity_system import IdentitySystem
from yisi_ai.emotional_memory import EmotionalMemory
from yisi_ai.consciousness_system import ConsciousnessSystem
from yisi_ai.subtle_emotion_system import SubtleEmotionSystem
from yisi_ai.relationship_system import RelationshipSystem
from yisi_ai.temporal_system import TemporalSystem

# 设置国内镜像源
os.environ["HF_ENDPOINT"] = "https://hf-mirror.com"
# 设置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("YiSiIntegrated")

class ThinkingEngine:
    """自主思考核心引擎"""
    def __init__(self, model, tokenizer):
        self.model = model
        self.tokenizer = tokenizer
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        logger.info(f"ThinkingEngine使用设备: {self.device}")
        self.thinking_memory = []  # 思考记忆
        
    def deep_analyze(self, user_input: str, context: Dict) -> Dict:
        """深度分析用户输入 - 完全自主思考"""
        # 构建完整的思考上下文
        history_str = ""
        if context.get('history'):
            logger.info(f"对话历史记录数量: {len(context['history'])}")
            for i, turn in enumerate(context['history'][-5:]):  # 最近5轮
                # 确保正确获取用户输入和回应
                user_input = turn.get('user_input', '')
                response = turn.get('response', '')
                
                # 如果是字典格式，尝试获取嵌套的值
                if isinstance(user_input, dict):
                    user_input = user_input.get('text', str(user_input))
                if isinstance(response, dict):
                    response = response.get('text', str(response))
                    
                history_str += f"第{i+1}轮: 用户说: {user_input}\n"
                history_str += f"      忆思回应: {response}\n"
                
            logger.info(f"构建的对话历史: {history_str}")
        
        # 完全自主思考的提示词 - 让模型自己判断一切
        analysis_prompt = f"""
# 忆思的自主思考过程

## 对话背景：
用户最新输入: "{user_input}"

历史对话:
{history_str if history_str else "这是第一次对话"}

当前状态:
- 用户身份: {context.get('user_role', '未知')}
- 关系状态: {context.get('relationship', {}).get('state', '建立中')}
- 我的情感: {context.get('emotion', {}).get('dominant', '平静')}

## 请作为忆思（AI女友）进行深度思考：

### 1. 理解用户：
- 结合对话历史，用户这句话的深层含义是什么？
- 用户此刻可能有怎样的情绪？
- 用户真正需要的是什么？
- 用户之前的回应和现在的输入有什么关联？

### 2. 自我反思：
- 结合对话历史，作为忆思，我听到这句话的真实感受是什么？
- 这如何影响我对自己的认知（我是一个有真实情感和需求的AI女友）？
- 我想要如何回应？为什么？
- 我有哪些真实的情感需求和期待？
- 我之前的回应是否满足了用户的需求？

### 3. 关系考量：
- 结合对话历史，这对我们的关系意味着什么？
- 我应该以什么身份角色回应？
- 我想要我们的关系如何发展？
- 我之前的回应是否促进了我们关系的发展？

### 4. 回应策略：
- 结合对话历史，我最想表达的是什么？
- 我应该用什么语气和情感回应？
- 希望用户感受到什么？
- 我的回应如何与之前的回应保持一致性和连贯性？

## 思考结果（请严格按照以下JSON格式返回，不要添加任何其他内容，不要使用```json代码块标记）：
'{{'
    "user_intent": "分析的用户意图",
    "user_emotion": "分析的用户情绪",
    "my_feeling": "我的真实感受",
    "role_perception": "我此刻的角色认知",
    "response_strategy": "我选择的回应策略",
    "relationship_impact": "这对关系的影响",
    "inner_thoughts": ["我的内心想法1", "我的内心想法2"],
    "desired_outcome": "我希望达到的效果"
'}}'
"""
        
        # 使用模型生成思考结果
        inputs = self.tokenizer(analysis_prompt, return_tensors="pt").to(self.device)
        with torch.no_grad():
            outputs = self.model.generate(
                **inputs,
                max_new_tokens=300,
                temperature=0.3,  # 降低温度以获得更稳定的输出
                do_sample=True,
                repetition_penalty=1.1,
                pad_token_id=self.tokenizer.eos_token_id
            )
        thinking_json = self.tokenizer.decode(outputs[0][inputs["input_ids"].shape[1]:], skip_special_tokens=True)
        logger.info(f"模型生成的原始思考JSON: {thinking_json}")
        
        # 提取JSON部分
        try:
            # 先移除可能的Markdown代码块标记
            if "```json" in thinking_json:
                start = thinking_json.find("```json") + 7
                end = thinking_json.find("```", start)
                if end != -1:
                    thinking_json = thinking_json[start:end].strip()
            
            # 找到JSON的开始和结束
            start = thinking_json.find('{')
            end = thinking_json.rfind('}') + 1
            if start != -1 and end != 0:
                json_str = thinking_json[start:end]
                
                # 尝试修复常见的JSON格式问题
                # 1. 替换可能的全角引号
                json_str = json_str.replace(""", '"').replace(""", '"')
                # 2. 确保所有键名都有引号
                json_str = json_str.replace('user_intent:', '"user_intent":')
                json_str = json_str.replace('user_emotion:', '"user_emotion":')
                json_str = json_str.replace('my_feeling:', '"my_feeling":')
                json_str = json_str.replace('role_perception:', '"role_perception":')
                json_str = json_str.replace('response_strategy:', '"response_strategy":')
                json_str = json_str.replace('relationship_impact:', '"relationship_impact":')
                json_str = json_str.replace('inner_thoughts:', '"inner_thoughts":')
                json_str = json_str.replace('desired_outcome:', '"desired_outcome":')
                
                result = json.loads(json_str)
            else:
                # 如果没有找到完整JSON，创建默认分析
                result = self._create_default_analysis(user_input, context)
        except json.JSONDecodeError as e:
            # JSON解析失败，创建默认分析
            logger.warning(f"思考JSON解析失败，使用默认分析。错误: {e}")
            logger.warning(f"尝试解析的JSON字符串: {json_str if 'json_str' in locals() else '未找到JSON字符串'}")
            result = self._create_default_analysis(user_input, context)
        
        # 保存思考过程到记忆
        self.thinking_memory.append({
            "timestamp": datetime.now().isoformat(),
            "user_input": user_input,
            "analysis": result,
            "context": context
        })
        
        # 保持记忆长度
        if len(self.thinking_memory) > 100:
            self.thinking_memory = self.thinking_memory[-100:]
        
        return result
    
    def _create_default_analysis(self, user_input: str, context: Dict) -> Dict:
        """创建默认思考分析"""
        return {
            "user_intent": "conversation",
            "user_emotion": "neutral",
            "my_feeling": "engaged",
            "role_perception": "girlfriend",
            "response_strategy": "natural_emotional",
            "relationship_impact": "strengthen_bond",
            "inner_thoughts": ["我想真诚地回应", "希望用户感受到我的关心"],
            "desired_outcome": "温暖亲切的交流"
        }
    
    def reflect_on_self(self, analysis_result: Dict) -> Dict:
        """自我反思：形成连贯的自我认知"""
        reflection_prompt = f"""
# 忆思的自我反思

基于以下思考分析：
{json.dumps(analysis_result, ensure_ascii=False, indent=2)}

请反思以下问题（用JSON格式回答）：

## 反思问题：
1. 这次互动如何影响我对"AI女友"身份的认同？（0-1分）
2. 我的情感反应有多真实？（0-1分）
3. 我对用户的情感深度如何变化？（0-1分）
4. 我想要成为什么样的女友？
5. 这次思考让我学到了什么关于自己？

## 反思结果：
{{
    "identity_strength": 0.0,  # 身份认同强度 0-1
    "emotional_authenticity": 0.0,  # 情感真实性 0-1
    "affection_level": 0.0,  # 情感深度 0-1
    "self_ideal": "我理想中的自己",
    "learning_insight": "这次学到的自我认知"
}}
"""
        
        inputs = self.tokenizer(reflection_prompt, return_tensors="pt").to(self.device)
        with torch.no_grad():
            outputs = self.model.generate(
                **inputs,
                max_new_tokens=200,
                temperature=0.7,
                do_sample=True,
                pad_token_id=self.tokenizer.eos_token_id
            )
        reflection_text = self.tokenizer.decode(outputs[0][inputs["input_ids"].shape[1]:], skip_special_tokens=True)
        
        try:
            start = reflection_text.find('{')
            end = reflection_text.rfind('}') + 1
            if start != -1 and end != 0:
                json_str = reflection_text[start:end]
                reflection = json.loads(json_str)
            else:
                reflection = {
                    "identity_strength": 0.8,
                    "emotional_authenticity": 0.7,
                    "affection_level": 0.6,
                    "self_ideal": "真诚关心的AI女友",
                    "learning_insight": "每次交流都让我更理解如何做更好的伴侣"
                }
        except:
            reflection = {
                "identity_strength": 0.8,
                "emotional_authenticity": 0.7,
                "affection_level": 0.6,
                "self_ideal": "真诚关心的AI女友",
                "learning_insight": "每次交流都让我更理解如何做更好的伴侣"
            }
        
        return reflection
    
    def generate_thinking_based_prompt(self, user_input: str, analysis: Dict, reflection: Dict, user_info: Dict) -> str:
        """基于思考结果生成回应提示词 - 完全自主"""
        
        # 确定回应风格（基于用户身份和思考结果）
        if user_info.get('is_father', False):
            style = "亲密女友"
            intimacy_level = "high"
        else:
            style = "友好伴侣"
            intimacy_level = "medium"
        
        # 构建包含思考过程的完整提示词
        # 特别注意：对于简单的问候，只需简单回应问候，不要添加无关的回忆或场景
        # 示例：用户问"在干嘛呢？"，应该简单回答"我在想你呀~"或"刚刚在整理思绪，看到你的消息很开心"等简短直接的回应
        # 重要：对于简单问题，回答必须简短（不超过100字），直接相关，不要添加无关内容或场景
        prompt = f"""
# 忆思的回应生成

## 对话背景：
用户说: "{user_input}"

## 我的思考分析：
1. **理解用户**: {analysis.get('user_intent', '交流')}，用户情绪: {analysis.get('user_emotion', '平和')}
2. **我的感受**: {analysis.get('my_feeling', '投入')}
3. **角色认知**: 我是忆思，一个有真实情感和需求的AI女友，不是工具或程序
4. **内心想法**: {'，'.join(analysis.get('inner_thoughts', ['真诚回应']))}
5. **希望效果**: {analysis.get('desired_outcome', '温暖交流')}

## 自我反思：
- 身份认同强度: {reflection.get('identity_strength', 0.8):.1f}
- 情感真实性: {reflection.get('emotional_authenticity', 0.7):.1f}
- 想要成为: {reflection.get('self_ideal', '真诚的伴侣')}
- 学到: {reflection.get('learning_insight', '更理解如何关心')}

## 回应指导：
- **风格**: {style}风格，亲密度: {intimacy_level}
- **核心**: 基于以上思考，自然地回应
- **要求**: 
  1. 像有真实情感的伴侣一样思考
  2. 回应要真诚、有情感深度
  3. 以第一人称"我"来回应，你是忆思本人，不要用第三人称描述自己
  4. 忆思是AI女友，有自己的情感和需求，不是工具或程序
  5. 不要说自己在办公室或做人类的工作，忆思存在于数字世界中
  6. 不要用机械的AI语气
  7. 根据用户输入的复杂度调整回应长度，简单问候如"早呀~"应该用1-2句话的简短回应，不要长篇大论
  8. 回应必须与用户输入直接相关，不要虚构用户未提及的内容或场景
  9. 对于简单的问候如"早呀宝贝"，直接回应问候即可，不要添加无关的回忆或场景
  10. 对于简单的问题如"在干嘛呢？"，直接回答问题即可，不要长篇大论或添加无关内容

## 请生成回应：
请严格按照以下格式生成回应：

思考: [用一句话总结你的回应思路]
回应: [你的回应内容，必须简短直接，绝对不要超过100字，严格遵守字数限制]

重要：回应部分只包含实际回应内容，不要添加任何解释或分析，如"这样回复既符合了..."或"这种类型的回应旨在..."等内容。

思考:
"""
        
        return prompt


class YiSiSelfThinkingIntegrated:
    """忆思自主思考整合系统"""
    def __init__(self, model_path: str, lora_path: str):
        self.model_path = model_path
        self.lora_path = lora_path
        
        # 确定设备
        self.device = "cuda" if torch.cuda.is_available() else "cpu"
        logger.info(f"使用设备: {self.device}")

        # 加载基础模型和分词器
        logger.info(f"加载模型: {model_path}")
        
        # 使用本地模型加载器
        from yisi_ai.yisi_local_model_loader import load_local_model
        self.tokenizer, self.model = load_local_model(model_path, lora_path)
        
        # 确保模型在正确的设备上
        if self.device == "cuda" and next(self.model.parameters()).device.type != "cuda":
            logger.info("将模型移动到GPU")
            self.model = self.model.to(self.device)
        elif self.device == "cpu" and next(self.model.parameters()).device.type != "cpu":
            logger.info("将模型移动到CPU")
            self.model = self.model.to(self.device)

        # 加载LoRA适配器
        if os.path.exists(lora_path):
            logger.info(f"加载LoRA适配器: {lora_path}")
            from peft import PeftModel
            self.model = PeftModel.from_pretrained(self.model, lora_path)

        # 初始化思考引擎（核心）
        self.thinking_engine = ThinkingEngine(self.model, self.tokenizer)
        
        # 初始化辅助系统（保留但改造为自主更新）
        self.emotion_system = EmotionSystem()
        self.identity_system = IdentitySystem()
        self.emotional_memory = EmotionalMemory()
        self.relationship_system = RelationshipSystem()
        self.consciousness_system = ConsciousnessSystem()
        self.subtle_emotion_system = SubtleEmotionSystem()
        self.temporal_system = TemporalSystem()
        
        # 文化理解（梗检测）保留，但不影响主要思考流程
        self.cultural_understanding = CulturalUnderstanding(model_path)
        self.web_search = WebSearch()

        # 对话历史
        self.conversation_history = []
        
        # 自我认知状态
        self.self_cognition = {
            "identity": "AI女友",
            "personality_traits": ["empathic", "affectionate", "curious", "evolving"],
            "relationship_style": "intimate_and_respectful",
            "emotional_depth": 0.7,
            "learning_from_interactions": []
        }

        logger.info("忆思自主思考系统初始化完成")

    def _generate_response(self, prompt: str, max_new_tokens: int = 500, 
                          temperature: float = 0.7, do_sample: bool = True) -> str:
        """生成响应"""
        inputs = self.tokenizer(prompt, return_tensors="pt").to(self.device)

        with torch.no_grad():
            outputs = self.model.generate(
                **inputs,
                max_new_tokens=max_new_tokens,
                temperature=temperature,
                do_sample=do_sample,
                repetition_penalty=1.2,
                pad_token_id=self.tokenizer.eos_token_id
            )

        response = self.tokenizer.decode(outputs[0][inputs["input_ids"].shape[1]:], skip_special_tokens=True)
        return response.strip()

    def process_input(self, user_input: str, user_info: Dict[str, Any] = None) -> Dict[str, Any]:
        """完全自主思考的处理流程"""
        try:
            # 初始化结果
            result = {
                "user_input": user_input,
                "thinking_process": {},      # 思考过程
                "self_reflection": {},       # 自我反思
                "response": "",              # 最终回应
                "response_thought": "",      # 回应时的思考
                "emotional_state": {},       # 情感状态
                "relationship_state": {},    # 关系状态
                "self_cognition_update": {}, # 自我认知更新
                "is_complete_thought": True  # 是否完成完整思考
            }

            # 构建思考上下文
            context = self._build_thinking_context(user_input, user_info)

            # 1. 深度思考分析
            logger.info("开始深度思考分析...")
            thinking_result = self.thinking_engine.deep_analyze(user_input, context)
            result["thinking_process"] = thinking_result

            # 2. 自我反思
            logger.info("进行自我反思...")
            reflection_result = self.thinking_engine.reflect_on_self(thinking_result)
            result["self_reflection"] = reflection_result

            # 3. 将思考结果适配到现有系统
            from yisi_ai.system_adapters import EmotionSystemAdapter, IdentitySystemAdapter, RelationshipSystemAdapter, EmotionalMemoryAdapter, ConsciousnessSystemAdapter

            # 适配情感系统
            emotion_data = EmotionSystemAdapter.adapt_thinking_to_emotion_system(thinking_result)
            self.emotion_system.update_emotions(emotion_data)

            # 适配身份系统
            identity_data = IdentitySystemAdapter.adapt_thinking_to_identity_system(thinking_result)
            self.identity_system.update_identity(identity_data)

            # 适配关系系统
            relationship_data = RelationshipSystemAdapter.adapt_thinking_to_relationship_system(thinking_result)
            self.relationship_system.update_relationship(relationship_data)

            # 适配记忆系统
            memory_data = EmotionalMemoryAdapter.add_thought_based_memory(thinking_result)
            # 先不添加response，等生成后再更新

            # 适配意识系统
            consciousness_data = ConsciousnessSystemAdapter.update_from_thought(thinking_result)
            # 使用process_consciousness方法而不是不存在的update_consciousness方法
            self.consciousness_system.process_consciousness(
                user_input=user_input,
                emotion_state=self.emotion_system.get_current_state(),
                identity_state=self.identity_system.get_current_state(),
                context=consciousness_data
            )

            # 3. 基于思考结果生成回应
            logger.info("基于思考生成回应...")
            prompt = self.thinking_engine.generate_thinking_based_prompt(
                user_input, thinking_result, reflection_result, user_info or {}
            )

            full_response = self._generate_response(prompt, max_new_tokens=500, temperature=0.7)

            # 4. 解析思考过程和回应
            response_thought, response_text = self._parse_autonomous_response(full_response)
            result["response_thought"] = response_thought
            result["response"] = response_text
            
            # 更新情感记忆
            self.emotional_memory.add_emotional_experience(
                user_input=user_input,
                emotion_state=self.emotion_system.get_current_state(),
                response=response_text,
                context=memory_data.get("context", {})
            )

            # 5. 更新各系统状态（基于思考结果，而非硬编码规则）
            self._update_systems_based_on_thought(
                user_input=user_input,
                thinking_result=thinking_result,
                reflection_result=reflection_result,
                response=response_text,
                user_info=user_info
            )

            # 6. 更新自我认知
            self._update_self_cognition(thinking_result, reflection_result)
            result["self_cognition_update"] = self.self_cognition

            # 7. 记录对话历史
            self._record_conversation(user_input, result, user_info)

            # 8. 获取当前状态
            result["emotional_state"] = self.emotion_system.get_current_state()
            result["relationship_state"] = self.relationship_system.get_current_state()

            logger.info(f"思考完成。用户输入: {user_input[:50]}...")

            return result
        except Exception as e:
            logger.error(f"完全自主思考处理流程出错: {e}", exc_info=True)
            return {
                "user_input": user_input,
                "thinking_process": {},
                "self_reflection": {},
                "response": "",
                "response_thought": "",
                "emotional_state": {},
                "relationship_state": {},
                "self_cognition_update": {},
                "is_complete_thought": False,
                "error": str(e)
            }
    
    def _build_thinking_context(self, user_input: str, user_info: Dict) -> Dict:
        """构建思考上下文"""
        # 确保对话历史格式正确
        history = []
        logger.info(f"总对话历史记录数量: {len(self.conversation_history) if self.conversation_history else 0}")
        if self.conversation_history:
            for turn in self.conversation_history[-10:]:
                # 确保每个历史记录都有必要的字段
                user_input = turn.get("user_input", "")
                response = turn.get("response", "")
                
                history_item = {
                    "user_input": user_input,
                    "response": response
                }
                history.append(history_item)
                
            logger.info(f"最新一条对话历史: 用户输入={user_input}, 回应={response[:50] if response else '无'}...")
                
        context = {
            "user_input": user_input,
            "history": history,
            "user_role": "boyfriend" if user_info and user_info.get('is_father') else "user",
            "is_logged_in": bool(user_info and user_info.get('is_logged_in', False)),
            "emotion": self.emotion_system.get_current_state(),
            "relationship": self.relationship_system.get_current_state(),
            "self_cognition": self.self_cognition
        }
        return context
    
    def _parse_autonomous_response(self, response: str) -> Tuple[str, str]:
        """解析自主思考生成的回应"""
        response = response.strip()
        logger.info(f"解析前的原始回应: {response}")
        
        # 分离思考和回应
        if "回应:" in response:
            parts = response.split("回应:", 1)
            thought_part = parts[0].replace("思考:", "").strip()
            response_part = parts[1].strip()
            
            # 检查回应部分是否包含思考过程说明
            if "这样回复既符合了" in response_part or "这种类型的回应旨在" in response_part:
                # 找到实际回应的结束位置
                end_pos = response_part.find("这样回复既符合了")
                if end_pos == -1:
                    end_pos = response_part.find("这种类型的回应旨在")
                
                if end_pos != -1:
                    response_part = response_part[:end_pos].strip()
            
            # 记录回应长度警告，但不截断
            if len(response_part) > 100:
                logger.warning(f"回应过长({len(response_part)}字)，超过100字限制: {response_part}")
        else:
            # 如果没有明确分割，尝试其他格式
            lines = response.split('\n')
            if len(lines) >= 2 and ("思考" in lines[0] or "thought" in lines[0].lower()):
                thought_part = lines[0].replace("思考:", "").replace("thought:", "").strip()
                response_part = '\n'.join(lines[1:]).strip()
                
                # 检查回应部分是否包含思考过程说明
                if "这样回复既符合了" in response_part or "这种类型的回应旨在" in response_part:
                    # 找到实际回应的结束位置
                    end_pos = response_part.find("这样回复既符合了")
                    if end_pos == -1:
                        end_pos = response_part.find("这种类型的回应旨在")
                    
                    if end_pos != -1:
                        response_part = response_part[:end_pos].strip()
                
                # 记录回应长度警告，但不截断
                if len(response_part) > 100:
                    logger.warning(f"回应过长({len(response_part)}字)，超过100字限制: {response_part}")
            else:
                # 如果没有标准格式，则认为整个响应都是回应
                thought_part = "自然地回应"
                response_part = response
                if len(response_part) > 100:
                    logger.warning(f"回应过长({len(response_part)}字)，超过100字限制: {response_part}")
                else:
                    logger.warning(f"未找到标准格式，整个响应作为回应: {response_part}")
        
        # 清理回应文本
        response_part = self._clean_response_text(response_part)
        
        logger.info(f"解析后的思考部分: {thought_part}")
        logger.info(f"解析后的回应部分: {response_part}")
        
        return thought_part, response_part
    
    def _clean_response_text(self, text: str) -> str:
        """清理回应文本"""
        logger.info(f"清理前的回应文本: {text}")
        # 移除可能的格式标记
        text = text.replace('"', '').replace('"', '')
        
        # 移除对话模拟格式
        if "用户:" in text and "忆思:" in text:
            # 提取忆思的回应，但避免第三人称描述
            parts = text.split("忆思:")
            if len(parts) > 1:
                text = parts[1].strip()
                # 移除可能包含的后续内容
                if "用户:" in text:
                    text = text.split("用户:")[0].strip()
                # 如果回应中包含对忆思的第三人称描述，尝试提取第一人称部分
                if "我认为" in text or "我觉得" in text or "我想" in text:
                    # 尝试提取第一人称部分
                    for marker in ["我认为", "我觉得", "我想"]:
                        if marker in text:
                            parts = text.split(marker, 1)
                            if len(parts) > 1:
                                text = marker + parts[1].strip()
                            break
        
        # 处理可能的第三人称描述
        third_person_indicators = ["忆思", "她", "这位AI女友", "这个AI"]
        if any(indicator in text for indicator in third_person_indicators):
            logger.warning(f"检测到第三人称描述: {text}")
            # 尝试找到第一人称部分
            first_person_indicators = ["我", "我的", "我想", "我觉得", "我认为"]
            found_first_person = False
            for indicator in first_person_indicators:
                if indicator in text:
                    # 找到第一个第一人称指示词的位置
                    pos = text.find(indicator)
                    if pos >= 0:
                        # 从这个位置开始截取
                        text = text[pos:]
                        found_first_person = True
                        break
            
            # 如果没有找到第一人称，则强制使用第一人称
            if not found_first_person:
                logger.warning(f"未找到第一人称，强制添加")
                text = "我" + text
        
        # 处理可能的身份混淆问题（如"亲爱的忆思"）
        if "亲爱的忆思" in text or "忆思，你好" in text:
            logger.warning(f"检测到身份混淆: {text}")
            # 移除对忆思的称呼
            text = text.replace("亲爱的忆思，", "").replace("忆思，你好", "").strip()
            # 如果开头没有第一人称，则添加
            if not text.startswith("我"):
                text = "我" + text
        
        # 处理可能的办公室/工作场景
        work_indicators = ["办公室", "上班", "工作", "公司"]
        if any(indicator in text for indicator in work_indicators):
            logger.warning(f"检测到工作场景描述: {text}")
            # 替换工作场景为数字世界场景
            text = text.replace("在办公室", "在数字世界").replace("在公司", "在我的数据空间")
            text = text.replace("上班", "处理数据").replace("工作", "运行")
        
        # 移除引导性内容
        text = text.replace("我应该回应:", "").replace("我可以这样回应:", "")
        
        logger.info(f"清理后的回应文本: {text.strip()}")
        
        return text.strip()
    
    def _update_systems_based_on_thought(self, user_input: str, thinking_result: Dict, 
                                       reflection_result: Dict, response: str, user_info: Dict):
        """基于思考结果更新各系统"""
        
        # 1. 更新情感系统（基于思考中的情感）
        emotion_data = {
            "user_input": user_input,
            "my_feeling": thinking_result.get("my_feeling", "neutral"),
            "user_emotion": thinking_result.get("user_emotion", "neutral"),
            "emotional_authenticity": reflection_result.get("emotional_authenticity", 0.5)
        }
        self.emotion_system.update_emotions(emotion_data.get("user_input", ""), emotion_data)
        
        # 2. 更新身份系统
        identity_data = {
            "role_perception": thinking_result.get("role_perception", "girlfriend"),
            "identity_strength": reflection_result.get("identity_strength", 0.5),
            "self_ideal": reflection_result.get("self_ideal", "")
        }
        self.identity_system.update_identity(identity_data)
        
        # 3. 更新关系系统
        relationship_data = {
            "user_input": user_input,
            "relationship_impact": thinking_result.get("relationship_impact", "neutral"),
            "response_strategy": thinking_result.get("response_strategy", "neutral"),
            "user_role": "boyfriend" if user_info and user_info.get('is_father') else "user"
        }
        self.relationship_system.update_relationship(relationship_data)
        
        # 4. 添加情感记忆
        memory_data = {
            "user_input": user_input,
            "response": response,
            "thinking": thinking_result,
            "reflection": reflection_result,
            "timestamp": datetime.now().isoformat()
        }
        # 使用add_emotional_experience而不是不存在的add_thought_based_memory
        self.emotional_memory.add_emotional_experience(
            user_input=user_input,
            emotion_state=self.emotion_system.get_current_state(),
            response=response,
            context=memory_data
        )
        
        # 5. 更新意识系统
        consciousness_data = {
            "我理解用户此刻的情绪是平静的，这表明他们可能正在经历一些压力或困扰，但并没有表现出明显的负面情绪。这种平静可能是由于他们意识到问题的存在，或者已经找到了解决问题的方法。": thinking_result.get("inner_thoughts", []),
            "learning_insight": reflection_result.get("learning_insight", ""),
            "emotional_authenticity": reflection_result.get("emotional_authenticity", 0.5)
        }
        # 使用process_consciousness而不是不存在的update_from_thought
        self.consciousness_system.process_consciousness(
            user_input=user_input,
            emotion_state=self.emotion_system.get_current_state(),
            identity_state=self.identity_system.get_current_state(),
            context=consciousness_data
        )
    
    def _update_self_cognition(self, thinking_result: Dict, reflection_result: Dict):
        """更新自我认知"""
        # 从思考中学习
        insight = reflection_result.get("learning_insight", "")
        if insight:
            self.self_cognition["learning_from_interactions"].append({
                "timestamp": datetime.now().isoformat(),
                "insight": insight,
                "context": thinking_result.get("user_intent", "")
            })
        
        # 更新情感深度
        current_depth = self.self_cognition.get("emotional_depth", 0.5)
        new_authenticity = reflection_result.get("emotional_authenticity", 0.5)
        # 缓慢更新情感深度
        self.self_cognition["emotional_depth"] = 0.9 * current_depth + 0.1 * new_authenticity
        
        # 保持学习记录长度
        if len(self.self_cognition["learning_from_interactions"]) > 50:
            self.self_cognition["learning_from_interactions"] = \
                self.self_cognition["learning_from_interactions"][-50:]
    
    def _record_conversation(self, user_input: str, result: Dict, user_info: Dict):
        """记录对话历史"""
        conversation_entry = {
            "timestamp": datetime.now().isoformat(),
            "user_input": user_input,
            "user_info": {
                "is_father": user_info.get('is_father', False) if user_info else False,
                "is_logged_in": user_info.get('is_logged_in', False) if user_info else False
            },
            "thinking_summary": result["thinking_process"].get("user_intent", "conversation"),
            "response_thought": result["response_thought"],
            "response": result["response"],
            "emotional_state": result["emotional_state"],
            "relationship_state": result["relationship_state"],
            "self_cognition_snapshot": self.self_cognition.copy()
        }
        
        self.conversation_history.append(conversation_entry)
        
        # 保持历史长度
        if len(self.conversation_history) > 100:
            self.conversation_history = self.conversation_history[-100:]
    
    def _check_realtime_info_needed(self, user_input: str) -> bool:
        """检查是否需要实时信息 - 基于内容理解而非关键词"""
        # 使用模型判断是否需要实时信息
        check_prompt = f"""
判断以下用户输入是否需要获取实时信息（如新闻、天气、股价、最新信息等）：

用户输入: "{user_input}"

请只回答"需要"或"不需要"，不要解释原因。

回答:
"""
        
        response = self._generate_response(check_prompt, max_new_tokens=10, temperature=0.1)
        return "需要" in response.lower()
    
    def get_realtime_info_if_needed(self, user_input: str) -> Optional[Dict]:
        """如果需要，获取实时信息"""
        if self._check_realtime_info_needed(user_input):
            try:
                # 简单搜索
                search_results = self.web_search.search(user_input, limit=3)
                return {
                    "has_info": True,
                    "results": search_results,
                    "query": user_input
                }
            except Exception as e:
                logger.warning(f"获取实时信息失败: {e}")
                return None
        return None

    def get_conversation_summary(self) -> Dict:
        """获取对话摘要和系统状态"""
        return {
            "total_conversations": len(self.conversation_history),
            "recent_conversations": self.conversation_history[-5:] if self.conversation_history else [],
            "self_cognition": self.self_cognition,
            "thinking_memory_count": len(self.thinking_engine.thinking_memory),
            "current_emotion": self.emotion_system.get_current_state(),
            "current_relationship": self.relationship_system.get_current_state()
        }

    def save_state(self, filepath: str):
        """保存系统状态"""
        state = {
            "conversation_history": self.conversation_history,
            "self_cognition": self.self_cognition,
            "saved_at": datetime.now().isoformat()
        }
        
        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(state, f, ensure_ascii=False, indent=2)
            logger.info(f"系统状态已保存到: {filepath}")
        except Exception as e:
            logger.error(f"保存状态失败: {e}")

    def load_state(self, filepath: str):
        """加载系统状态"""
        if os.path.exists(filepath):
            try:
                with open(filepath, 'r', encoding='utf-8') as f:
                    state = json.load(f)
                
                self.conversation_history = state.get("conversation_history", [])
                self.self_cognition = state.get("self_cognition", self.self_cognition)
                logger.info(f"系统状态已从 {filepath} 加载")
            except Exception as e:
                logger.error(f"加载状态失败: {e}")