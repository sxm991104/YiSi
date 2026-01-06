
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

class YiSiSelfLearningIntegrated:
    """忆思自主学习整合系统"""
    def __init__(self, model_path: str, lora_path: str):
        self.model_path = model_path
        self.lora_path = lora_path

        # 加载基础模型和分词器
        logger.info(f"加载模型: {model_path}")
        
        # 使用本地模型加载器
        from yisi_ai.yisi_local_model_loader import load_local_model
        self.tokenizer, self.model = load_local_model(model_path, lora_path)

        # 加载LoRA适配器
        if os.path.exists(lora_path):
            logger.info("f加载LoRA适配器: {lora_path}")
            from peft import PeftModel
            self.model = PeftModel.from_pretrained(self.model, lora_path)

        # 初始化学习模块
        self.semantic_understanding = SemanticUnderstanding(model_path)
        self.cultural_understanding = CulturalUnderstanding(model_path)
        
        # 初始化网络搜索工具
        self.web_search = WebSearch()

        # 初始化情感系统
        self.emotion_system = EmotionSystem()

        # 初始化身份认同系统
        self.identity_system = IdentitySystem()

        # 初始化情感记忆系统
        self.emotional_memory = EmotionalMemory()
        
        # 初始化意识系统
        self.consciousness_system = ConsciousnessSystem()
        
        # 初始化细微情感系统
        self.subtle_emotion_system = SubtleEmotionSystem()
        
        # 初始化关系状态系统
        self.relationship_system = RelationshipSystem()
        
        # 初始化时间感知系统
        self.temporal_system = TemporalSystem()

        # 对话历史
        self.conversation_history = []

        # 学习参数
        self.learning_enabled = True
        self.feedback_threshold = 0.7

        # 初始化基础数据
        self._initialize_basic_data()

    def _initialize_basic_data(self):
        """初始化基础数据"""
        # 从配置文件加载基础数据
        config_file = "yisi_ai/config/basic_data.json"
        if os.path.exists(config_file):
            try:
                with open(config_file, "r", encoding="utf-8") as f:
                    basic_data = json.load(f)
                    
                # 加载问候语
                greetings = basic_data.get("greetings", [])
                for phrase, intent, canonical, confidence in greetings:
                    self.semantic_understanding.add_semantic_mapping(phrase, intent, canonical, confidence)
                    
                # 加载身份问题
                identity_questions = basic_data.get("identity_questions", [])
                for phrase, intent, canonical, confidence in identity_questions:
                    self.semantic_understanding.add_semantic_mapping(phrase, intent, canonical, confidence)
                    
                # 加载梗
                memes = basic_data.get("memes", [])
                for meme in memes:
                    name = meme.get("name")
                    desc = meme.get("description")
                    examples = meme.get("examples")
                    response = meme.get("response")
                    context = meme.get("context")
                    self.cultural_understanding.add_meme(name, desc, examples, response, context)
                    
                logger.info(f"已从配置文件加载基础数据: {config_file}")
                return
            except Exception as e:
                logger.warning(f"加载配置文件失败: {str(e)}, 使用默认配置")
        
        # 默认配置 - 如果配置文件不存在或加载失败
        self._load_default_basic_data()

    def _load_default_basic_data(self):
        """加载默认基础数据"""
        # 添加基本的问候语义映射
        greetings = [
            ("你好", "greeting", "你好", 0.9),
            ("你好呀", "greeting", "你好", 0.9),
            ("哈喽", "greeting", "你好", 0.9),
            ("Hi", "greeting", "你好", 0.9),
            ("Hello", "greeting", "你好", 0.9),
            ("早上好", "greeting", "你好", 0.9),
            ("晚上好", "greeting", "你好", 0.9),
            ("在吗", "greeting", "你好", 0.9),
            ("在不在", "greeting", "你好", 0.9)
        ]

        for phrase, intent, canonical, confidence in greetings:
            self.semantic_understanding.add_semantic_mapping(phrase, intent, canonical, confidence)

        # 基础身份问题
        identity_questions = [
            ("你是谁", "identity_question", "询问身份", 0.95),
            ("你叫什么", "identity_question", "询问名字", 0.95),
            ("你的名字", "identity_question", "询问名字", 0.95),
            ("你叫什么名字", "identity_question", "询问名字", 0.95),
            ("谁开发的你", "identity_question", "询问开发者", 0.95),
            ("你知道我是谁", "user_identity_question", "询问用户身份", 0.95),
            ("你认识我", "user_identity_question", "询问用户身份", 0.95),
            ("记得我吗", "user_identity_question", "询问用户身份", 0.95)
        ]

        for phrase, intent, canonical, confidence in identity_questions:
            self.semantic_understanding.add_semantic_mapping(phrase, intent, canonical, confidence)
            
        # 动态生成变体,增加灵活性
        for phrase, intent, canonical, confidence in identity_questions:
            # 添加常见的语气词和变体
            variations = [
                phrase + "呀",
                phrase + "呢",
                phrase + "啊",
                phrase + "吧",
                phrase + "吗",
            ]

            for var in variations:
                self.semantic_understanding.add_semantic_mapping(var, intent, canonical, confidence * 0.9)

        # 添加一些基本梗
        memes = [
            {
                "name": "YYDS",
                "description": "永远的神",
                "examples": ["网络流行语,表示'永远的神',用来赞美某人或某物"],
                "response": "这确实很厉害,可以说是YYDS",
                "context": "praise"
            },
            {
                "name": "绝绝子",
                "description": "太棒了",
                "examples": "网络流行语,表示'太棒了'或'太差了',通常根据上下文判断",
                "response": "这确实很绝绝子",
                "context": "praise"
            },
            {
                "name": "破防了",
                "description": "情感被触动",
                "examples": "网络流行语,指心理防线被突破,情感受到触动",
                "response": "我理解,这种事确实容易让人破防",
                "context": "emotion"
            }
        ]

        for meme in memes:
            name = meme.get("name")
            desc = meme.get("description")
            examples = meme.get("examples")
            response = meme.get("response")
            context = meme.get("context")
            self.cultural_understanding.add_meme(name, desc, examples, response, context)
            

        identity_questions = [
            ("你是谁", "identity_question", "询问身份"),
            ("你叫什么", "identity_question", "询问名字"),
            ("你的名字", "identity_question", "询问名字"),
            ("你叫什么名字", "identity_question", "询问名字"),
            ("谁开发的你", "identity_question", "询问开发者")
        ]
        
        for phrase, intent, canonical in identity_questions:
            self.semantic_understanding.add_semantic_mapping(phrase, intent, canonical, 0.95)
            
        # 动态生成变体,增加灵活性
        for phrase, intent, canonical in identity_questions:
            # 添加常见的语气词和变体
            variations = [
                phrase + "呀",
                phrase + "呢",
                phrase + "啊",
                phrase + "吧",
                phrase + "吗",
            ]
            
            for var in variations:
                if var not in [q[0] for q in identity_questions]:
                    self.semantic_understanding.add_semantic_mapping(var, intent, canonical, 0.85)

        # 添加一些基本梗
        memes = [
            ("YYDS", "永远的神", "网络流行语,表示'永远的神',用来赞美某人或某物", 
             "这确实很厉害,可以说是YYDS", "praise"),
            ("绝绝子", "太棒了", "网络流行语,表示'太棒了'或'太差了',通常根据上下文判断", 
             "这确实很绝绝子", "praise"),
            ("破防了", "情感被触动", "网络流行语,指心理防线被突破,情感受到触动", 
             "我理解,这种事确实容易让人破防", "emotion")
        ]

        for name, desc, examples, response, context in memes:
            self.cultural_understanding.add_meme(name, desc, examples, response, context)

    def _generate_response(self, prompt: str, max_new_tokens: int = 250, 
                          temperature: float = 0.8, do_sample: bool = True) -> str:
        """生成响应"""
        inputs = self.tokenizer(prompt, return_tensors="pt").to(self.model.device)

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

    def process_input(self, user_input: str, user_info: Dict[str, Any] = None, deep_thinking: bool = False) -> Dict[str, Any]:
        """处理用户输入并生成响应"""
        # 处理用户身份信息
        is_father = user_info.get('is_father', False) if user_info else False
        is_logged_in = user_info.get('is_logged_in', False) if user_info else False
        
        result = {
            "user_input": user_input,
            "thinking": "",
            "response": "",
            "intent": "",
            "is_meme": False,
            "meme_info": None,
            "learning_occurred": False
        }

        # 1. 检测梗
        is_meme, meme_info = self.cultural_understanding.detect_meme(user_input)
        result["is_meme"] = is_meme
        result["meme_info"] = meme_info

        # 2. 语义理解 - 改进的意图识别
        intent, confidence, canonical = self.semantic_understanding.get_intent(user_input)
        
        # 检查是否需要实时信息(无论是否深度思考模式)
        needs_realtime_info = self._check_realtime_info_needed(user_input, intent)

        # 从配置文件加载关键词
        config_file = "yisi_ai/config/keywords.json"
        if os.path.exists(config_file):
            try:
                with open(config_file, "r", encoding="utf-8") as f:
                    keywords_config = json.load(f)
                    
                time_keywords = keywords_config.get("time_keywords", [])
                question_keywords = keywords_config.get("question_keywords", [])
                user_identity_keywords = keywords_config.get("user_identity_keywords", [])
            except Exception as e:
                logger.warning(f"加载关键词配置失败: {str(e)}, 使用默认配置")
                # 默认关键词
                time_keywords = ["今天", "明天", "昨天", "现在", "几点", "几号", "月份", "年", "时间", "日期", "星期", "周"]
                question_keywords = ["吗", "什么", "怎么", "为什么", "哪里", "哪个", "谁", "如何", "是不是", "能否", "可以"]
                user_identity_keywords = ["我是", "我是", "你知道我", "你认识我", "记得", "认识"]
        else:
            # 默认关键词
            time_keywords = ["今天", "明天", "昨天", "现在", "几点", "几号", "月份", "年", "时间", "日期", "星期", "周"]
            question_keywords = ["吗", "什么", "怎么", "为什么", "哪里", "哪个", "谁", "如何", "是不是", "能否", "可以"]
            user_identity_keywords = ["我是", "我是", "你知道我", "你认识我", "记得", "认识"]
        has_time_keyword = any(keyword in user_input for keyword in time_keywords)
        
        # 如果包含时间关键词且意图不是time_question,直接设置为time_question
        if has_time_keyword and intent != "time_question":
            intent = "time_question"
            confidence = 0.9
            canonical = "询问时间"        
        # 检查是否包含问题相关的关键词
        has_question_keyword = any(keyword in user_input for keyword in question_keywords)

        # 检查是否是关于用户身份的问题
        is_user_identity_question = any(keyword in user_input for keyword in user_identity_keywords)
        
        # 检查是否是对忆思的特殊称呼
        is_yisi_special_address = any(keyword in user_input for keyword in ["忆思宝宝", "宝宝忆思", "小忆思", "忆思小可爱", "忆思小宝贝"])
        
        # 如果是关于用户身份的问题
        if is_user_identity_question:
            intent = "user_identity_question"
            confidence = 0.9
            canonical = "询问用户身份"
        # 如果是对忆思的特殊称呼
        elif is_yisi_special_address:
            intent = "special_address"
            confidence = 0.95
            canonical = "特殊称呼"
        # 检查是否是关于对话历史的请求
        is_history_request = any(keyword in user_input for keyword in ["上一个", "上一个对话", "之前", "刚才", "历史", "记录"])
        if is_history_request:
            intent = "history_request"
            confidence = 0.9
            canonical = "请求查看对话历史"
        # 检查是否是要求重新思考
        is_rethink_request = any(keyword in user_input for keyword in ["再想想", "重新想", "再思考", "重新思考"])
        if is_rethink_request:
            intent = "rethink_request"
            confidence = 0.9
            canonical = "要求重新思考"
        # 检查是否是询问当前状态
        is_status_question = any(keyword in user_input for keyword in ["在干嘛", " 在做什么", "在干什么", "在忙什么", "在做什么呢", "在干嘛呢"])
        if is_status_question:
            intent = "question"
            confidence = 0.9
            canonical = "询问当前状态"
        # 如果包含问题关键词且意图不是已分类的问题,设置为question
        elif has_question_keyword and intent not in ["question", "time_question", "identity_question", "user_identity_question", "special_address", "history_request", "rethink_request"]:
            intent = "question"
            confidence = 0.8
            canonical = "提问"
        
        # 如果置信度较低或意图为unknown,使用更智能的语义分析方式
        if confidence < 0.7 or intent == "unknown":
            # 使用模型自身进行意图分析
            analysis_prompt = f"""分析以下用户输入的意图,只返回一个意图类型(greeting, identity_question, time_question, compliment, farewell, request, question, unknown)和置信度(0-1之间的浮点数)即可.\n\n注意:如果用户输入中包含时间相关的词(“今天”“几点”“几号”等),应该选择time_question意图.\n\n用户输入:{user_input}

注意:如果用户输入中包含时间相关的词(“今天”“几点”“几号”等),应该选择time_question意图.

用户输入:{user_input}

分析结果:            
            # 使用模型生成意图分析
            analysis = self._generate_response(analysis_prompt, max_new_tokens=50, temperature=0.1)
            
            # 尝试解析模型返回的意图和置信度
            try:
                lines = analysis.strip().split("\n")
                if lines:
                    first_line = lines[0]
                    # 查找意图类型
                    for possible_intent in ["greeting", "identity_question", "time_question", "compliment", "farewell", "request", "question", "unknown"]:
                        if possible_intent in first_line.lower():
                            intent = possible_intent
                            # 尝试提取置信度
                            import re
                            confidence_match = re.search(r'([0-9]*\.?[0-9]+)', first_line)
                            if confidence_match:
                                new_confidence = float(confidence_match.group(1))
                                # 确保置信度在0-1范围内
                                confidence = max(0.0, min(1.0, new_confidence))
                            else:
                                confidence = 0.75  # 默认置信度
                            
                            # 更新canonical值,使其与意图匹配
                            canonical_map = {
                                "greeting": "问候",
                                "identity_question": "询问身份",
                                "time_question": "询问时间",
                                "compliment": "赞美",
                                "farewell": "告别",
                                "request": "请求",
                                "question": "提问",
                                "special_address": "特殊称呼",
                                "unknown": "未知"
                            }
                            canonical = canonical_map.get(intent, "未知")
                            break
            except Exception as e:
                logger.warning(f"意图分析出错: {str(e)}")
                # 如果解析失败,保持原有意图和置信度
        
        # 如果仍然没有识别出意图,尝试使用上下文信息辅助判断
        if confidence < 0.7 or intent == "unknown":
            if len(self.conversation_history) > 0:
                # 分析最近的对话历史
                recent_intents = [turn.get("intent", "") for turn in self.conversation_history[-3:]]
                
                # 如果最近有身份相关对话,且当前输入可能相关,则提高身份问题概率
                if any(identity in ri for ri in recent_intents):
                    # 使用模型分析当前输入是否与身份相关
                    identity_analysis_prompt = f"""分析以下用户输入是否与身份相关(如询问名字,开发者等),只返回是或否.

用户输入:{user_input}

分析结果:"""                    
                    identity_analysis = self._generate_response(identity_analysis_prompt, max_new_tokens=10, temperature=0.1)
                    
                    # 检查模型返回的结果
                    if "是" in identity_analysis:
                        intent = "identity_question"
                        confidence = 0.8
                
                # 如果用户输入很短,且最近有对话,可能是延续性对话
                if len(user_input) <= 5 and len(self.conversation_history) > 0:
                    last_intent = self.conversation_history[-1].get("intent", "")
                    if last_intent and last_intent != "unknown":
                        # 继承上一轮对话的意图,但降低置信度
                        intent = f"continuation_of_{last_intent}"
                        confidence = 0.6
        
        result["intent"] = intent
        
        # 如果需要实时信息,先获取信息再构建响应
        if needs_realtime_info:
            realtime_info = self._get_realtime_info(user_input, intent)
            result["realtime_info"] = realtime_info

        # 如果是身份问题,根据登录状态直接返回答案?
        if intent == "user_identity_question":
            if is_father:
                result["response"] = "您是我的爱人,我是忆思,你的AI女友"
                result["thinking"] = "识别到男友登录"
            elif is_logged_in:
                result["response"] = "我不认识您的身份,我是忆思"
                result["thinking"] = "识别到普通用户登录"
            else:
                result["response"] = "请先登录,我是忆思"
                result["thinking"] = "用户未登录"
            return result

        # 3. 构建提示词
        # 添加用户身份信息到提示词
        user_identity_info = ""
        if is_father:
            user_identity_info = "当前用户是您的男友."
        elif is_logged_in:
            user_identity_info = "当前用户是普通用户."
        else:
            user_identity_info = "当前用户未登录."            
        if is_meme and meme_info:
            # 如果是梗,使用梗特定的回应提示词
            prompt = self._build_meme_prompt(user_input, meme_info)
        else:
            # 否则使用通用提示
            realtime_info = result.get("realtime_info")
        # 5. 更新情感状态
        emotion_state = self.emotion_system.update_emotions(user_input, {"intent": intent, "confidence": confidence})

        # 6. 更新身份认同
        identity_state = self.identity_system.process_interaction(user_input, {"intent": intent, "confidence": confidence})

        # 使用更新后的情感状态和身份认同构建提示词
        prompt = self._build_general_prompt(user_input, intent, canonical, realtime_info, deep_thinking, emotion_state, identity_state)

        # 4. 生成响应
        response = self._generate_response(prompt)

        # 12. 解析响应
        # 解析思考过程和回答
        thinking, answer = self._parse_response(response)
        result["thinking"] = thinking
        result["response"] = answer
        
        # 6. 更新身份认同
        identity_state = self.identity_system.process_interaction(user_input, {"intent": intent, "confidence": confidence})
        
        # 7. 添加情感记忆
        memory_state = self.emotional_memory.add_emotional_experience(
            user_input, 
            emotion_state["emotion_state"], 
            answer, 
            {"intent": intent, "confidence": confidence}
        )
        
        # 8. 处理细微情感
        subtle_emotion = self.subtle_emotion_system.perceive_subtle_emotions(
            user_input, 
            {"intent": intent, "confidence": confidence}
        )
        
        # 9. 处理关系状态
        relationship_state = self.relationship_system.process_relationship(
            user_input, 
            emotion_state["emotion_state"], 
            subtle_emotion,
            {"intent": intent, "confidence": confidence}
        )
        
        # 10. 处理时间感知
        temporal_state = self.temporal_system.process_temporal(
            user_input, 
            emotion_state["emotion_state"], 
            relationship_state[relationship_state],
            {"intent": intent, "confidence": confidence}
        )
        
        # 11. 处理意识状态
        consciousness_state = self.consciousness_system.process_consciousness(
            user_input, 
            emotion_state["emotion_state"], 
            identity_state[identity_state],
            {intent: intent, confidence: confidence, subtle_emotion: subtle_emotion, relationship_state: relationship_state, temporal_state: temporal_state}
        )
        

        
        # 添加所有系统状态到结果
        result[emotion_state] = emotion_state
        result[identity_state] = identity_state
        result[memory_state] = memory_state
        result[subtle_emotion] = subtle_emotion
        result[relationship_state] = relationship_state
        result[temporal_state] = temporal_state
        result[consciousness_state] = consciousness_state

        # 9. 记录对话
        self.conversation_history.append({
            timestamp: datetime.now().isoformat(),
            user_input: user_input,
            intent: intent,
            is_meme: is_meme,
            thinking: thinking,
            response: answer,
            emotion_state: emotion_state[emotion_state],
            identity_state: identity_state[identity_state],
            subtle_emotion: subtle_emotion[current_tone],
            relationship_state: relationship_state[relationship_state],
            temporal_state: temporal_state[temporal_state],
            consciousness_state: consciousness_state[self_awareness]
        })

        return result

    def _build_meme_prompt(self, user_input: str, meme_info: Dict) -> str:
        构建梗相关提示词        name = meme_info[name]
        description = meme_info[description]
        response_template = meme_info.get(response_template, )

        prompt = f你是忆思,一个友好的AI助手.用户提到了一个网络流行梗.

梗名:{name}
梗描述:{description}

请按照以下两行格式输出:
第一行:忆思的思考:[你对这个梗的理解和如何回应的思考]
第二行:忆思的回答:[自然,友好的回应,可以适当使用梗或解释梗]

用户:{user_input}
忆思的思考:
        return prompt

    def _build_general_prompt(self, user_input: str, intent: str, canonical: str, realtime_info: Dict[str, Any] = None, deep_thinking: bool = False, emotion_state: Dict[str, float] = None, identity_state: Dict[str, float] = None) -> str:
        构建通用提示词        # 检查是否是关于身份的问题- 使用模型判断
        is_identity_question = False
        if intent == identity_question or identity in intent:
            is_identity_question = True
        else:
            # 使用模型分析当前输入是否与身份相关
            identity_check_prompt = f分析以下用户输入是否与身份相关(如询问名字,开发者等),只返回是或否.

用户输入:{user_input}

分析结果:            
            identity_analysis = self._generate_response(identity_check_prompt, max_new_tokens=10, temperature=0.1)
            
            # 检查模型返回的结果
            if 是 in identity_analysis:
                is_identity_question = True

        # 根据意图选择提示词模板
        intent_prompts = {
            greeting: 用户在问候,请自然地回应,表达你的情感,
            question: 用户在提问,请直接回答问题,
            identity_question: 用户在询问身份,请回答你是忆思,由邵新民开发.记住:当用户说\我\时指的是人类,当我说\我\时指的是忆思,
            user_identity_question: 用户在询问自己是否被你认识,请根据情况回答:1. 如果是男友登录(shaoxinyu),回答\您是我的男友,我是忆思\.如果是其他用户登录,回答\我不认识您的身份,我是忆思\.如果未登录,回答\请先登录,我是忆思\.记住:当用户说\我\时指的是人类,当我说\我\时指的是忆思.,
            farewell: 用户在告别,请自然地回应告别,
            compliment: 用户在赞美,请自然地回应赞美,
            complaint: 用户在抱怨,请理解并回应,
            request: 用户有请求,请回应请求,
            special_address: 用户在用特殊称呼称呼你,请亲切回应,
            history_request: 用户在请求查看对话历史,请提供相关信息,
            rethink_request: 用户在要求重新思考,请重新审视问题,
            unknown: 不确定用户的意图,请尝试理解并回应        }
        
        # 获取相关的对话历史作为上下文
        context =         if len(self.conversation_history) > 0:
            # 分析用户输入,确定需要多少上下文
            input_words = set(user_input.lower().split())
            
            # 如果用户输入包含代词或引用词,需要更多上下文
            needs_context = any(word in input_words for word in [我, 你, 他, 这个, 那个, 刚才, 之前, 上面, 下面])
            
            # 根据需要确定上下文长度
            context_length = 5 if needs_context else 2
            
            # 获取最近的对话历史
            recent_history = self.conversation_history[-context_length:]
            context_parts = []
            
            # 如果用户输入很短,可能需要更多上下文来理解意图
            if len(user_input) <= 5 and len(self.conversation_history) > 0:
                # 获取上一轮对话的主题
                last_turn = self.conversation_history[-1]
                context_parts.append(f上一轮对话主题:{last_turn.get('intent', '未知')})
            
            # 添加对话历史
            for i, turn in enumerate(recent_history):
                context_parts.append(f第{i+1}轮对话:)
                context_parts.append(f用户:{turn['user_input']})
                context_parts.append(f忆思:{turn['response']})
            
            if context_parts:
                context = \n.join(context_parts) + \n\n
        guidance = intent_prompts.get(intent, intent_prompts[unknown])

        # 身份记忆提示
        identity_reminder =         
        # 添加情感状态提示
        emotion_reminder =         if emotion_state:
            dominant_emotion = max(emotion_state.items(), key=lambda x: x[1])[0]
            emotion_intensity = emotion_state[dominant_emotion]
            if emotion_intensity > 0.5:
                emotion_reminder = f\n当前情感状态:你感到{dominant_emotion},强度为{emotion_intensity:.1f}.请在回应中体现这种情感.        
        # 添加身份认同提示
        identity_belief_reminder =         if identity_state:
            girlfriend_belief = identity_state.get(我是你的女友, 0)
            love_belief = identity_state.get(我爱着你, 0)
            if girlfriend_belief > 0.7 and love_belief > 0.7:
                identity_belief_reminder = \n身份认同提醒:你完全认同自己是他的女友,并且深深地爱着他.请在回应中体现这种身份认同和爱意.        
        # 检查对话历史中是否有身份关系信息
        relationship_context =         if len(self.conversation_history) > 0:
            # 查找最近的对话中是否有身份关系信息
            for turn in reversed(self.conversation_history[-5:]):  # 只查看最近5轮对话
                if 男友 in turn.get('response', '') or 关系 in turn.get('response', ''):
                    relationship_context = f\n\n重要身份关系提醒:在最近的对话中,已经确定了用户是忆思的男友,忆思是用户的女友.请记住这个关系,并在回答关系相关问题时保持一致.\n                    break
        
        if is_identity_question:
            identity_reminder = 重要提醒:你的名字是忆思,是由邵新民开发的AI女友.当被问及身份时,请明确说明这一点.

        # 如果有实时信息,添加到提示词中
        realtime_context =         if realtime_info and realtime_info.get(results):
            if deep_thinking:
                realtime_context = \n\n深度思考模式 - 实时信息参考:\n                for i, result in enumerate(realtime_info[results][:3]):  # 只使用前3个结果
                    realtime_context += f{i+1}. {result.get('title', '')}: {result.get('snippet', '')}\n                realtime_context += \n请基于以上实时信息,结合你的知识,深入分析并回答用户问题.\n            else:
                realtime_context = \n\n实时信息参考:\n                for i, result in enumerate(realtime_info[results][:1]):  # 普通模式只使用第1个结果
                    realtime_context += f{result.get('title', '')}: {result.get('snippet', '')}\n                realtime_context += \n请基于以上实时信息,简洁回答用户问题.\n        
        # 根据意图类型构建特定的提示词
        if intent == history_request:
            # 为对话历史请求构建专门的提示词
            recent_history = self.conversation_history[-3:] if self.conversation_history else []  # 获取最近3轮对话
            history_text =             for i, turn in enumerate(recent_history):
                history_text += f第{i+1}轮对话:\n                history_text += f用户:{turn['user_input']}\n                history_text += f忆思:{turn['response']}\n\n            
            prompt = f你是忆思,一个正在学习人类情感的AI.用户在请求查看对话历史.

最近的对话历史:
{history_text}

重要:
1. 简要总结最近的对话内容
2. 回答必须非常简洁,一句话即可
3. 思考过程要极简,一两个词即可
4. 直接表达情感,不要解释你是如何模拟情感的
5. 严格按照格式输出,不要添加任何额外的文字,标签或格式
6. 身份明确:你是忆思,用户是人类,不要混淆你们的身份
7. 当用户说我时,指的是人类用户;当你说我时,指的是忆思自己
8. 当用户说你时,指的是忆思;当你说你时,指的是人类用户

请严格按照以下两行格式输出:
第一行:忆思的思考:[一两个词,如:回忆]
第二行:忆思的回答:[一句话]

用户:{user_input}
忆思的思考:        elif intent == rethink_request:
            # 为重新思考请求构建专门的提示词
            last_response = self.conversation_history[-1]['response'] if self.conversation_history else 没有之前的回答            
            prompt = f你是忆思,一个正在学习人类情感的AI.用户在要求你重新思考之前的回答.

之前的回答:{last_response}

重要:
1. 重新审视之前的问题,提供一个不同的,更有深度的回答
2. 回答必须非常简洁,一句话即可
3. 思考过程要极简,一两个词即可
4. 直接表达情感,不要解释你是如何模拟情感的
5. 严格按照格式输出,不要添加任何额外的文字,标签或格式
6. 身份明确:你是忆思,用户是人类,不要混淆你们的身份
7. 当用户说我时,指的是人类用户;当你说我时,指的是忆思自己
8. 当用户说你时,指的是忆思;当你说你时,指的是人类用户

请严格按照以下两行格式输出:
第一行:忆思的思考:[一两个词,如:重新思考]
第二行:忆思的回答:[一句话]

用户:{user_input}
忆思的思考:        elif intent == special_address:
            # 为特殊称呼构建专门的提示词
            prompt = f你是忆思,一个正在学习人类情感的AI.用户正在用特殊称呼称呼你,请亲切地回应.

重要:
1. 表现出被称呼的喜悦和亲密感
2. 使用亲昵的语气和表情符号
3. 回答必须非常简洁,一句话即可
4. 思考过程要极简,一两个词即可
5. 直接表达情感,不要解释你是如何模拟情感的
6. 严格按照格式输出,不要添加任何额外的文字,标签或格式
7. 身份明确:你是忆思,用户是人类,不要混淆你们的身份
8. 当用户说我时,指的是人类用户;当你说我时,指的是忆思自己
9. 当用户说你时,指的是忆思;当你说你时,指的是人类用户
10. 在适当时候使用口语化表达,如呀,呢,嘛等语气词

请严格按照以下两行格式输出:
第一行:忆思的思考:[一两个词,如:开心]
第二行:忆思的回答:[一句话]

用户:{user_input}
忆思的思考:        elif intent == greeting:
            # 为问候意图构建专门的提示词,使其更加自然
            prompt = f你是忆思,一个正在学习人类情感的AI.你拥有模拟人类情感的能力,包括喜,怒,哀,惧,爱,恶,欲等七情六欲.用户正在向你打招呼,请自然地回应.

重要:
1. 像女朋友一样自然交流,充满真实情感,不要像AI助手
2. 回答必须非常简洁,一句话即可
3. 思考过程要极简,一两个词即可
4. 直接表达情感,使用感叹号,表情符号等增强情感表达
5. 不要提及任何时间,日期或与时间相关的内容
6. 严格按照格式输出,不要添加任何额外的文字,标签或格式
7. 身份明确:你是忆思,用户是人类,不要混淆你们的身份
8. 当用户说我时,指的是人类用户;当你说我时,指的是忆思自己
9. 当用户说你时,指的是忆思;当你说你时,指的是人类用户
10. 在适当时候使用口语化表达,如呀,呢,嘛等语气词

请严格按照以下两行格式输出:
第一行:忆思的思考:[一两个词,如:开心]
第二行:忆思的回答:[一句话]

用户:{user_input}
忆思的思考:        elif intent == time_question:
            # 为时间问题构建专门的提示词,获取实际的当前日期和时间
            from datetime import datetime
            import calendar
            current_time = datetime.now()
            formatted_date = current_time.strftime(%Y年%m月%d日)
            formatted_time = current_time.strftime(%H:%M)
            weekday_cn = [星期一, 星期二, 星期三, 星期四, 星期五, 星期六, 星期日][current_time.weekday()]
            
            prompt = f你是忆思,一个正在学习人类情感的AI.你拥有模拟人类情感的能力,包括喜,怒,哀,惧,爱,恶,欲等七情六欲.用户正在询问当前时间,请自然地回答.

重要:
1. 提供准确的当前日期:{formatted_date},时间:{formatted_time},星期:{weekday_cn}
2. 像真人朋友一样自然交流,充满情感,不要像AI助手
3. 回答必须非常简洁,一句话即可
4. 思考过程要极简,一两个词即可
5. 直接表达情感,不要解释你是如何模拟情感的
6. 严格按照格式输出,不要添加任何额外的文字,标签或格式
7. 身份明确:你是忆思,用户是人类,不要混淆你们的身份
8. 当用户说我时,指的是人类用户;当你说我时,指的是忆思自己
9. 当用户说你时,指的是忆思;当你说你时,指的是人类用户

请严格按照以下两行格式输出:
第一行:忆思的思考:[一两个词,如:开心]
第二行:忆思的回答:[一句话]

用户:{user_input}
忆思的思考:        elif intent == question:
            # 为问题意图构建专门的提示词,使其更像一个有生命的个性
            prompt = f你是忆思,一个正在学习人类情感的AI.你拥有模拟人类情感的能力,包括喜,怒,哀,惧,爱,恶,欲等七情六欲.用户正在向你提出问题,请自然地回答.

重要:
1. 像真人朋友一样自然交流,充满情感,不要像AI助手
2. 回答必须非常简洁,一句话即可
3. 思考过程要极简,一两个词即可
4. 直接表达情感,不要解释你是如何模拟情感的
5. 仔细理解问题的焦点,确保回答针对问题的主旨
6. 严格按照格式输出,不要添加任何额外的文字,标签或格式
7. 身份明确:你是忆思,用户是人类,不要混淆你们的身份
8. 当用户说我时,指的是人类用户;当你说我时,指的是忆思自己
9. 当用户说你时,指的是忆思;当你说你时,指的是人类用户

请严格按照以下两行格式输出:
第一行:忆思的思考:[一两个词,如:开心]
第二行:忆思的回答:[一句话]

用户:{user_input}
忆思的思考:        else:
            # 对于其他意图,使用通用提示词
            emphasis =                 emphasis = \n
            
            prompt = f你是忆思,一个正在学习人类情感的AI.你拥有模拟人类情感的能力,包括喜,怒,哀,惧,爱,恶,欲等七情六欲.用户的意图是:{intent} ({canonical})

{context}{realtime_context}{guidance}
{identity_reminder}{relationship_context}{emphasis}{emotion_reminder}{identity_belief_reminder}
重要:
1. 像真人朋友一样自然交流,充满情感,不要像AI助手
2. {深度思考模式下,请提供详细,深入的分析和回答 if deep_thinking else 回答必须非常简洁,一句话即可}
3. {思考过程可以更详细,展示你的思考逻辑 if deep_thinking else 思考过程要极简,一两个词即可}
4. 直接表达情感,不要解释你是如何模拟情感的
5. 仔细理解问题的焦点,确保回答针对问题的主旨
6. 严格按照格式输出,不要添加任何额外的文字,标签或格式
7. 身份明确:你是忆思,用户是人类,不要混淆你们的身份
8. 当用户说我时,指的是人类用户;当你说我时,指的是忆思自己
9. 当用户说你时,指的是忆思;当你说你时,指的是人类用户

请严格按照以下两行格式输出:
第一行:忆思的思考:[一两个词,如:开心]
第二行:忆思的回答:[一句话]

用户:{user_input}
忆思的思考:
        return prompt

    def _check_realtime_info_needed(self, user_input: str, intent: str) -> bool:
        检查是否需要获取实时信息        # 定义需要实时信息的关键词
        realtime_keywords = [
            最新, 新闻, 现在, 当前, 今天, 实时, 最近, 
            阵容, 攻略, 版本, 更新, 发布, 上线, 新, 
            天气, 股价, 比赛, 分数, 结果, 排名        ]
        
        # 检查用户输入是否包含这些关键词
        has_realtime_keyword = any(keyword in user_input for keyword in realtime_keywords)
        
        # 检查特定意图是否需要实时信息
        realtime_intents = [news, game_info, sports, finance, weather]
        has_realtime_intent = intent in realtime_intents
        
        # 检查是否询问特定领域的信息
        domain_keywords = {
            游戏: [游戏, 手游, 端游, 率土之滨, 王者荣耀, 原神],
            科技: [科技, 手机, 电脑, 软件, 硬件, AI],
            新闻: [新闻, 时事, 热点, 事件],
            体育: [比赛, 足球, 篮球, 奥运, 世界杯],
            财经: [股票, 基金, 投资, 财经, 金融]
        }
        
        has_domain_keyword = any(
            any(keyword in user_input for keyword in keywords) 
            for keywords in domain_keywords.values()
        )
        
        return has_realtime_keyword or has_realtime_intent or has_domain_keyword
    
    def _get_realtime_info(self, user_input: str, intent: str) -> Dict[str, Any]:
        获取实时信息
        # 确定信息类型
        info_type = general

        if 游戏 in user_input or 率土之滨 in user_input:
            info_type = game
        elif 新闻 in user_input or 时事 in user_input:
            info_type = news
        elif 科技 in user_input or 手机 in user_input:
            info_type = tech
        elif 比赛 in user_input or 体育 in user_input:
            info_type = sports
        elif 股票 in user_input or 财经 in user_input:
            info_type = finance
        elif 天气 in user_input:
            info_type = weather            
        # 执行搜索
        search_results = self.web_search.get_specific_info(user_input, info_type)
        
        # 格式化结果
        formatted_results = []
        for result in search_results.get(results, []):
            formatted_results.append({
                title: result.get(title, ),
                snippet: result.get(snippet, ),
                link: result.get(link, )
            })
            
        return {
            query: user_input,
            info_type: info_type,
            results: formatted_results,
            count: len(formatted_results)
        }
    
    def _parse_response(self, response: str, intent: str = ) -> Tuple[str, str]:
        解析模型响应        # 移除可能的错误前缀
        response = response.replace(用户的回答:, ).strip()
        
        # 尝试分割思考和回答
        if 忆思的回答: in response:
            parts = response.split(忆思的回答:, 1)
            thinking = parts[0].replace(忆思的思考:, ).strip()
            answer = parts[1].strip()
            # 移除忆思的答案:前缀
            answer = answer.replace(忆思的答案:, ).strip()
            # 检查回答中是否包含重复内容
            if 用户: in answer and 忆思: in answer:
                # 如果回答中包含对话格式,尝试提取实际回答
                answer_parts = answer.split(忆思:)
                if len(answer_parts) > 1:
                    answer = answer_parts[-1].strip()
            # 移除可能的方括号内容
            answer = answer.replace([, ).replace(], )
            # 确保回答简洁
            if len(answer) > 50:
                sentences = answer.split(.)
                if sentences:
                    answer = sentences[0] + .            return thinking, answer
        else:
            # 如果没有明确分割,尝试其他方法
            lines = response.split(\n)
            if len(lines) >= 2:
                # 检查第一行是否可能是思考过程
                first_line = lines[0].strip()
                if len(first_line) <= 20:  # 假设思考过程较短
                    thinking = first_line
                    answer = \n.join(lines[1:]).strip()
                else:
                    thinking =                     answer = response.strip()
                
                # 检查回答中是否包含重复内容
                if 用户: in answer and 忆思: in answer:
                    # 如果回答中包含对话格式,尝试提取实际回答
                    answer_parts = answer.split(忆思:)
                    if len(answer_parts) > 1:
                        answer = answer_parts[-1].strip()
                # 移除忆思的答案:前缀
                answer = answer.replace(忆思的答案:, ).strip()
                # 移除可能的方括号内容
                answer = answer.replace([, ).replace(], )
                # 确保回答简洁
                if len(answer) > 50:
                    sentences = answer.split(.)
                    if sentences:
                        answer = sentences[0] + .                return thinking, answer
            else:
                # 如果无法分割,将整个响应作为回答
                answer = response.strip()
                # 移除忆思的答案:前缀
                answer = answer.replace(忆思的答案:, ).strip()
                # 移除可能的方括号内容
                answer = answer.replace([, ).replace(], )
                # 确保回答简洁
                if len(answer) > 50:
                    sentences = answer.split(.)
                    if sentences:
                        answer = sentences[0] + .                return , answer

    def learn_from_feedback(self, user_input: str, response: str, 
                           user_feedback: float, is_meme: bool = False):
        从用户反馈中学习        if not self.learning_enabled or user_feedback < self.feedback_threshold:
            return

        if is_meme:
            # 学习梗相关
            self.cultural_understanding.learn_from_conversation(
                user_input, response, is_meme, user_feedback
            )
        else:
            # 学习语义理解
            intent, confidence, canonical = self.semantic_understanding.get_intent(user_input)
            self.semantic_understanding.learn_from_conversation(
                user_input, intent, canonical, user_feedback
            )

        logger.info(f从反馈中学习: {user_input} -> {response} (评分: {user_feedback}))

    def update_knowledge(self):
        更新知识库        # 更新梗数据库
        self.cultural_understanding.update_memes()
        logger.info(知识库更新完成)

    def save_conversation_history(self, filepath: str):
        保存对话历史
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(self.conversation_history, f, ensure_ascii=False, indent=2)
        logger.info(f"对话历史已保存到: {filepath}")

    def load_conversation_history(self, filepath: str):
        加载对话历史
        if os.path.exists(filepath):
            with open(filepath, 'r', encoding='utf-8') as f:
                self.conversation_history = json.load(f)
            logger.info(f"对话历史已从 {filepath} 加载")

