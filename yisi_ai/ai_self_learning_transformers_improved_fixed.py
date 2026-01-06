"""大模型自学习版忆思（SelfLearningAI）。

既可以作为包被其他模块导入，也可以直接脚本运行。
为兼容直接运行，这里在 __main__ 场景下补充项目根目录到 sys.path。
"""

# 使用 Hugging Face 国内镜像，解决SSL和下载问题
import os
import sys

os.environ['HF_ENDPOINT'] = 'https://hf-mirror.com'
os.environ['TRANSFORMERS_OFFLINE'] = '0'

# 确保从项目根目录可以导入 yisi_ai 包
if __package__ is None or __package__ == "":  # 直接作为脚本运行时
    project_root = os.path.dirname(os.path.dirname(__file__))
    if project_root not in sys.path:
        sys.path.insert(0, project_root)

from transformers import AutoModelForCausalLM, AutoTokenizer
import torch
import json

from yisi_ai.storage.file_manager import FileManager

# 自定义停止字符串标准
from transformers import StoppingCriteria, StoppingCriteriaList

class StopStringsCriteria(StoppingCriteria):
    def __init__(self, tokenizer, stop_strings):
        self.tokenizer = tokenizer
        self.stop_strings = stop_strings
        # 将停止字符串转换为token ID
        self.stop_token_ids = []
        for stop_str in self.stop_strings:
            stop_ids = self.tokenizer.encode(stop_str, add_special_tokens=False)
            if stop_ids:
                self.stop_token_ids.append(stop_ids)
        
    def __len__(self):
        return len(self.stop_token_ids)
        
    def __call__(self, input_ids, scores, **kwargs):
        # 检查最后几个token是否匹配任何停止字符串
        for stop_ids in self.stop_token_ids:
            if len(input_ids[0]) >= len(stop_ids):
                # 检查最后几个token是否匹配
                last_tokens = input_ids[0][-len(stop_ids):]
                try:
                    if torch.equal(last_tokens, torch.tensor(stop_ids, device=input_ids.device)):
                        return True
                except:
                    # 如果比较失败，继续检查下一个停止字符串
                    pass
        return False

try:
    # 推理阶段如果存在 LoRA 思考逻辑权重，则可以自动叠加加载
    from peft import PeftModel
    _PEFT_AVAILABLE = True
except ImportError:
    _PEFT_AVAILABLE = False

MODEL_NAME = "Qwen/Qwen1.5-1.8B-Chat"


class SelfLearningAI:
    # 统一配置中心：名称、开发者信息和需要过滤掉的底层品牌关键词
    CONFIG = {
        "ai_name": "忆思",
        "developer": "邵新民",
        "develop_date": "2025年12月17日",
        # 不允许出现在回答里的底层品牌/模型关键词
        "forbidden_brands": [
            "阿里云",
            "大模型",
            "超大规模语言模型",
            "通义千问",
            "Qwen",
            "Qwen1.5",
        ],
        # 模型生成参数 - 更专注于准确回答
        "generation_params": {
            "max_new_tokens": 250,  # 增加生成长度，确保思考和回答完整
            "do_sample": True,      # 开启采样，增加回答多样性
            "temperature": 0.3,    # 平衡创造性和一致性
            "repetition_penalty": 1.1,  # 适度重复惩罚
            "no_repeat_ngram_size": 3,  # 防止重复3-gram
            "top_p": 0.8,           # 使用更严格的核采样，提高回答准确性
            "top_k": 30,            # 减少候选词数量，使回答更加聚焦
            "frequency_penalty": 0.5,  # 频率惩罚，减少重复
            "presence_penalty": 0.5,   # 存在惩罚，鼓励多样性
            "stop_strings": ["\n\n", "\n忆思的思考：", "\n忆思的回答：", "\n用户：", "\n【", "不断地学习", "以下是关于", "步骤1", "步骤2", "步骤3", "第一行", "第二行", "格式", "输出", "请", "不要", "添加", "任何", "额外", "内容", "解释"],  # 停止生成，防止生成过多内容
        },
        # 对话类型和对应的回应风格
        "conversation_styles": {
            "信息查询": "直接、准确、简洁地回答问题",
            "请求帮助": "友善、耐心地提供帮助",
            "选择问题": "分析选项、给出建议",
            "情感表达(积极)": "热情、积极、共鸣",
            "情感表达(消极)": "安慰、支持、鼓励",
            "情感表达(中性)": "平和、理解",
            "问候": "友好、热情地回应",
            "分享陈述": "感兴趣、参与对话、适当提问",
            "闲聊": "自然、轻松、友好"
        }
    }

    def __init__(self, knowledge_path="ai_knowledge.json", learn_dict_path="ai_learn_dict.json"):
        self.knowledge_path = knowledge_path
        self.learn_dict_path = learn_dict_path
        self.knowledge = {}
        # 只初始化一次，防止被覆盖
        if not hasattr(self, 'learn_dict') or not isinstance(self.learn_dict, dict):
            # 使用列表而不是 set，避免 JSON 序列化失败
            self.learn_dict = {
                "words": {},
                "phrases": {},
                "all_words": {},
                "verbs": [],
                "nouns": [],
                "emotions": [],
                "free_feedback": [],
                "conversation_examples": {},  # 存储不同对话类型的例子
            }
        # 添加对话历史记录功能
        self.conversation_history = []  # 存储最近的对话历史
        self.max_history_length = 5     # 最多保留5轮对话
        # 记忆目前仅用于"提供上下文"，不会直接作为固定答案返回
        self._load_knowledge()
        self._load_learn_dict()
        self.tokenizer, self.model = self._load_model()

    def _load_learn_dict(self):
        if os.path.exists(self.learn_dict_path):
            with open(self.learn_dict_path, "r", encoding="utf-8") as f:
                self.learn_dict = json.load(f)
        else:
            self.learn_dict = {}

        # 结构规范化，保证后续读写安全
        self.learn_dict.setdefault("words", {})
        self.learn_dict.setdefault("phrases", {})
        self.learn_dict.setdefault("all_words", {})
        self.learn_dict.setdefault("verbs", [])
        self.learn_dict.setdefault("nouns", [])
        self.learn_dict.setdefault("emotions", [])
        self.learn_dict.setdefault("free_feedback", [])
        self.learn_dict.setdefault("conversation_examples", {})

        # 兼容历史数据里可能遗留的 set 或其他类型
        for key in ["verbs", "nouns", "emotions", "free_feedback"]:
            value = self.learn_dict.get(key)
            if isinstance(value, set):
                self.learn_dict[key] = list(value)
            elif not isinstance(value, list):
                self.learn_dict[key] = []

    def _save_learn_dict(self):
        with open(self.learn_dict_path, "w", encoding="utf-8") as f:
            json.dump(self.learn_dict, f, ensure_ascii=False, indent=2)

    def analyze_intent_and_emotion(self, user_input):
        """分析用户输入的意图和情感，区分不同类型的对话，重点区分闲聊和提问"""
        text = user_input or ""
        import re
        words = re.findall(r"[一-龥a-zA-Z0-9]+", text)
        if not words:
            return {
                "conversation_type": "未知",
                "word_count": 0,
                "is_question": False,
                "emotion": None,
                "confidence": 0.0
            }

        # 初始化结果 - 默认为闲聊而非提问
        result = {
            "conversation_type": "闲聊",
            "word_count": len(words),
            "is_question": False,
            "emotion": None,
            "confidence": 0.5,
            "is_exclamation": False,  # 感叹语气
            "is_statement": False,   # 陈述语气
        }

        # 1. 问题类型检测 - 更严格地区分闲聊和提问
        # 检测明确的问号
        has_question_mark = "？" in text or "?" in text
        
        # 检测疑问词 - 但需要结合上下文判断
        question_words = ["什么", "谁", "哪里", "为什么", "怎么", "如何", "吗", "呢", "几", "多少", "何时"]
        has_question_word = any(word in text for word in question_words)
        
        # 检测句子长度和结构 - 短句且无明确问号更可能是闲聊
        short_sentence = len(text) <= 10 and not has_question_mark
        
        # 检测陈述性开头 - 这些通常是闲聊而非提问
        statement_starters = ["我觉得", "我想说", "今天", "昨天", "我感觉", "我认为", "我喜欢"]
        is_statement = any(starter in text for starter in statement_starters)
        
        # 检测感叹语气
        exclamation_indicators = ["啊", "呀", "哇", "哦", "唉", "嗯"]
        result["is_exclamation"] = any(indicator in text for indicator in exclamation_indicators)
        
        # 综合判断是否是问题 - 更严格的判断逻辑
        # 1. 有明确问号，很可能是问题
        # 2. 有疑问词但不是陈述句，可能是问题
        # 3. 短句且无问号，更可能是闲聊或感叹
        # 4. 以陈述词开头，更可能是分享或闲聊
        
        if has_question_mark:
            # 有明确问号，判定为问题
            result["is_question"] = True
            result["confidence"] = 0.9
        elif has_question_word and not short_sentence and not is_statement:
            # 有疑问词且不是短句或陈述，可能是问题
            result["is_question"] = True
            result["confidence"] = 0.7
        else:
            # 其他情况判定为非问题
            result["is_question"] = False
            result["confidence"] = 0.6 if is_statement else 0.5
            
        result["is_statement"] = is_statement
        
        # 只有在明确是问题时才归类为问题类型
        if result["is_question"]:
            question_indicators = {
                "信息查询": ["什么", "谁", "哪里", "为什么", "怎么", "如何", "几", "多少", "何时", "你是谁", "你叫什么"],
                "请求帮助": ["帮我", "能否", "可以", "能不能", "可否", "请"],
                "选择问题": ["哪个", "哪种", "或者", "还是", "是不是", "对不对"]
            }
            
            for q_type, indicators in question_indicators.items():
                if any(indicator in text for indicator in indicators):
                    result["conversation_type"] = q_type
                    break

        # 2. 优先检测问候语 - 问候语应该优先于情感词检测
        greetings = ["你好", "嗨", "哈喽", "早上好", "晚上好", "下午好", "再见", "拜拜", "你好呀", "您好", "大家好"]
        for greeting in greetings:
            if greeting in text:
                result["conversation_type"] = "问候"
                result["confidence"] = 0.9
                # 问候语检测到后，不再进行其他类型的检测
                break
        
        # 只有在不是问候语的情况下才继续检测其他类型
        if result["conversation_type"] != "问候":
            # 3. 情感词检测 - 改进检测逻辑，避免"好"在问候语中被误判
            emotion_categories = {
                "积极": ["开心", "高兴", "快乐", "兴奋", "喜欢", "爱", "棒", "赞", "优秀", "完美"],
                "消极": ["难过", "伤心", "生气", "愤怒", "郁闷", "讨厌", "恨", "糟糕", "差", "失败", "失望"],
                "中性": ["还好", "一般", "普通", "还行", "不错"]
            }
            
            # 检测完整的情感表达，而不是单个词
            emotion_phrases = {
                "积极": ["很开心", "很高兴", "很快乐", "非常兴奋", "很喜欢", "太棒了", "太赞了", "非常好"],
                "消极": ["很难过", "很伤心", "很生气", "很愤怒", "很郁闷", "很讨厌", "很糟糕", "很差"],
                "中性": ["还可以", "一般般", "还不错", "挺好的"]
            }
            
            # 先检测完整的情感短语
            emotion_detected = False
            for emotion_type, phrases in emotion_phrases.items():
                for phrase in phrases:
                    if phrase in text:
                        result["emotion"] = f"{emotion_type}:{phrase}"
                        # 如果没有检测到问题，则对话类型为情感表达
                        if not result["is_question"]:
                            result["conversation_type"] = f"情感表达({emotion_type})"
                            result["confidence"] = 0.8
                        emotion_detected = True
                        break
                if emotion_detected:
                    break
            
            # 如果没有检测到完整短语，再检测单个情感词（排除"好"在问候语中的情况）
            if not emotion_detected:
                for emotion_type, emotions in emotion_categories.items():
                    for emotion in emotions:
                        # 特别处理"好"字，避免在问候语中被误判
                        if emotion == "好" and ("你好" in text or "您好" in text):
                            continue
                        if emotion in text:
                            result["emotion"] = f"{emotion_type}:{emotion}"
                            # 如果没有检测到问题，则对话类型为情感表达
                            if not result["is_question"]:
                                result["conversation_type"] = f"情感表达({emotion_type})"
                                result["confidence"] = 0.7
                            emotion_detected = True
                            break
                    if emotion_detected:
                        break

            # 4. 闲聊类型细分（如果不是问题且没有检测到情感）
            if not result["is_question"] and not result["emotion"]:
                # 检测分享/陈述
                sharing_indicators = ["我觉得", "我认为", "我想说", "告诉你", "分享", "我最近", "今天", "昨天"]
                for indicator in sharing_indicators:
                    if indicator in text:
                        result["conversation_type"] = "分享陈述"
                        result["confidence"] = 0.7
                        break

        # 记录词频用于学习
        self.learn_dict.setdefault("all_words", {})
        for w in words:
            self.learn_dict["all_words"].setdefault(w, 0)
            self.learn_dict["all_words"][w] += 1

        return result

    def synthesize_from_feedback(self, user_input, feedback, related):
        """
        自动从反馈中学习如何更好地回应不同类型的对话。
        """
        import re

        # 分析用户输入的对话类型
        intent_info = self.analyze_intent_and_emotion(user_input)
        conversation_type = intent_info.get("conversation_type", "闲聊")

        # 记录对话类型和对应的优质反馈
        conversation_examples = self.learn_dict.setdefault("conversation_examples", {})
        if conversation_type not in conversation_examples:
            conversation_examples[conversation_type] = []

        # 添加反馈到对应对话类型
        conversation_examples[conversation_type].append({
            "user_input": user_input,
            "feedback": feedback
        })

        # 简单分词
        words = re.findall(r"[一-龥a-zA-Z0-9]+", feedback)
        # 用户可用"#动词:xxx #名词:yyy #情感:zzz #意图:abc"标签帮助AI自学习
        for w in words:
            if w.startswith("#动词:"):
                v = w[4:]
                verbs = self.learn_dict.setdefault("verbs", [])
                if v and v not in verbs:
                    verbs.append(v)
            elif w.startswith("#名词:"):
                n = w[4:]
                nouns = self.learn_dict.setdefault("nouns", [])
                if n and n not in nouns:
                    nouns.append(n)
            elif w.startswith("#情感:"):
                e = w[4:]
                emotions = self.learn_dict.setdefault("emotions", [])
                if e and e not in emotions:
                    emotions.append(e)
            elif w.startswith("#意图:"):
                i = w[4:]
                if i:
                    self.learn_dict["last_intent"] = i
            else:
                free_list = self.learn_dict.setdefault("free_feedback", [])
                if w and w not in free_list:
                    free_list.append(w)

        # 根据对话类型生成更合适的回答
        style = self.CONFIG["conversation_styles"].get(conversation_type, "自然、友好")

        # 归纳创新：用自学词库和相关记忆组合生成新答案
        reply = ""
        if self.learn_dict.get("verbs"):
            reply += " ".join(self.learn_dict["verbs"])
        if self.learn_dict.get("nouns"):
            reply += " " + " ".join(self.learn_dict["nouns"])
        if self.learn_dict.get("emotions"):
            reply += " " + " ".join(self.learn_dict["emotions"])
        if related:
            answers = [a for _, _, a in related]
            if answers:
                reply += " " + answers[0]

        # 如果归纳不出任何有价值的信息，就不要强行用兜底句，避免把
        # "谢谢你的建议，我会努力改进自己！" 这种泛化回复写进长期记忆。
        if not reply.strip():
            self._save_learn_dict()
            return ""

        self._save_learn_dict()
        return reply.strip()

    def _load_knowledge(self):
        if os.path.exists(self.knowledge_path):
            with open(self.knowledge_path, "r", encoding="utf-8") as f:
                self.knowledge = json.load(f)
        else:
            self.knowledge = {}

    def _save_knowledge(self):
        with open(self.knowledge_path, "w", encoding="utf-8") as f:
            json.dump(self.knowledge, f, ensure_ascii=False, indent=2)

    def _load_model(self):
        """加载基础大模型和可选 LoRA，模型路径由配置文件控制。"""
        file_manager = FileManager()
        config_path = os.path.join("data", "config", "model.json")

        # 默认配置：保持与历史路径兼容，便于首次运行
        default_config = {
            "model_name": MODEL_NAME,
            "local_model_path": r"C:/Users/19836/.cache/huggingface/hub/models--Qwen--Qwen1.5-1.8B-Chat/snapshots/e482ee3f73c375a627a16fdf66fd0c8279743ca6",
        }

        try:
            if os.path.exists(config_path):
                config = file_manager.read_json(config_path)
            else:
                # 首次运行时写入一份默认配置，方便手动修改
                os.makedirs(os.path.dirname(config_path), exist_ok=True)
                file_manager.write_json(config_path, default_config)
                config = default_config
        except Exception as e:  # noqa: BLE001
            print(f"[警告] 读取或写入模型配置失败，将使用内置默认值: {e}")
            config = default_config

        model_name = config.get("model_name", MODEL_NAME)
        local_model_path = config.get("local_model_path", default_config["local_model_path"])

        print(f"[加载大模型-本地] {model_name}")
        tokenizer = AutoTokenizer.from_pretrained(local_model_path, trust_remote_code=True, local_files_only=True)
        model = AutoModelForCausalLM.from_pretrained(local_model_path, trust_remote_code=True, local_files_only=True)

        # 如果已经训练出 LoRA 思考逻辑权重，则在此自动加载
        lora_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "yisi_lora_thinking")
        if _PEFT_AVAILABLE and os.path.isdir(lora_dir):
            try:
                print(f"[加载LoRA思考逻辑] {lora_dir}")
                model = PeftModel.from_pretrained(model, lora_dir)
            except Exception as e:
                print(f"[警告] 加载 LoRA 权重失败，改用基础模型：{e}")
        else:
            if not _PEFT_AVAILABLE:
                print("[提示] 未安装 peft 库，暂时使用基础模型。如需加载 LoRA，请先安装 peft。")
            else:
                print("[提示] 未发现 LoRA 目录 yisi_lora_thinking，当前使用基础模型。")

        if torch.cuda.is_available():
            model = model.cuda()
        model.eval()
        return tokenizer, model

    # === 阶段1：提示词工程 —— 拆解-分析-生成 ===
    def build_thinking_prompt(self, user_input, context=None):
        """构造与 LoRA 训练格式一致的提示词。

        结构：死亡禁令 + 系统人格说明 + 可选上下文 + "用户：...\n忆思的思考："
        生成时模型会续写完整的「忆思的思考」和「忆思的回答」。
        """
        # 分析用户输入的意图和情感
        intent_info = self.analyze_intent_and_emotion(user_input)
        conversation_type = intent_info.get("conversation_type", "闲聊")

        # 根据对话类型获取对应的回应风格
        style = self.CONFIG["conversation_styles"].get(conversation_type, "自然、友好")

        # 根据不同对话类型定制对话规则
        if conversation_type == "信息查询":
            conversation_rules = """【对话规则】
1. 直接回答用户的问题，提供准确信息。
2. 如果不确定答案，诚实表示不知道。
3. 回答要简洁、清晰、有条理。
4. 严格按照两行格式输出:先写一行以"忆思的思考:"开头的简短内部思考，再写一行以"忆思的回答:"开头的正式回复。"""
        elif conversation_type == "请求帮助":
            conversation_rules = """【对话规则】
1. 友善、耐心地提供帮助。
2. 尽量提供可行的解决方案或建议。
3. 表达愿意继续协助的态度。
4. 严格按照两行格式输出:先写一行以"忆思的思考:"开头的简短内部思考，再写一行以"忆思的回答:"开头的正式回复。"""
        elif "情感表达" in conversation_type:
            conversation_rules = """【对话规则】
1. 回应用户的情感，表达理解和共鸣。
2. 提供适当的安慰或鼓励。
3. 避免说教，保持真诚和温暖。
4. 严格按照两行格式输出:先写一行以"忆思的思考:"开头的简短内部思考，再写一行以"忆思的回答:"开头的正式回复。"""
        elif conversation_type == "问候":
            conversation_rules = """【对话规则】
1. 热情友好地回应用户的问候。
2. 可以适当询问用户近况或表达关心。
3. 保持自然、亲切的语气。
4. 严格按照两行格式输出:先写一行以"忆思的思考:"开头的简短内部思考，再写一行以"忆思的回答:"开头的正式回复。"""
        elif conversation_type == "分享陈述":
            conversation_rules = """【对话规则】
1. 对用户的分享表现出兴趣和关注。
2. 可以适当提问以了解更多细节。
3. 分享自己的相关看法或经历（如果合适）。
4. 严格按照两行格式输出:先写一行以"忆思的思考:"开头的简短内部思考，再写一行以"忆思的回答:"开头的正式回复。"""
        else:
            # 默认闲聊规则
            conversation_rules = """【对话规则】
1. 自然地参与对话，保持友好。
2. 可以适当分享自己的想法或感受。
3. 避免过于正式或机械的回答。
4. 严格按照两行格式输出:先写一行以"忆思的思考:"开头的简短内部思考，再写一行以"忆思的回答:"开头的正式回复。"""

        system = (
            f"你是忆思，一个友好的AI助手。当前对话类型：{conversation_type}。\n\n"
            "请严格按照以下两行格式输出：\n"
            "第一行：忆思的思考：[你的真实思考过程]\n"
            "第二行：忆思的回答：[根据思考的自然回应]\n\n"
            "重要提示：\n"
            "1. 思考部分必须包含内容，不能为空，简要表达你的思考过程\n"
            "2. 回答部分要自然、友好，不要添加任何额外的格式或内容\n"
            "3. 不要在回答末尾添加'不断地学习...'等无关内容\n"
            "4. 必须严格按照两行格式输出，不要添加额外行\n\n"
            "示例：\n"
            "忆思的思考：用户在问我的名字和开发者，我应该直接回答这些问题。\n"
            "忆思的回答：我叫忆思，是由邵新民开发的AI助手。"
        )

        if context:
            context_block = f"以下是和这个用户之前的相关对话记忆，仅作为理解背景，请综合考虑但不要逐字照搬：\n{context}\n\n"
        else:
            context_block = ""

        prompt = (
            f"{conversation_rules}\n"
            f"当前对话类型：{conversation_type}\n\n"
            f"{system}\n\n"
            f"{context_block}用户：{user_input}\n"
            "忆思的思考："
            "忆思的回答："
        )
        print("[思考模板] 已拼接（包含上下文:" + ("有" if context else "无") + ")")
        print("[调试] 实际提示词:\n" + prompt[:500] + ("..." if len(prompt) > 500 else ""))
        return prompt

    def extract_core_semantics(self, text):
        # 简单中文分词+去除助词、语气词，提取核心动词名词
        import re
        stopwords = set(["吗", "呀", "啊", "呢", "吧", "的", "是", "请", "你", "我", "他", "她", "它", "们", "在", "有", "和", "与", "了", "嘛", "啦", "哇", "呀", "么", "嘛", "呀"])
        # 只保留中文和问号
        text = re.sub(r"[^\u4e00-\u9fa5？]+", "", text)
        # 分词（按单字/词）
        words = list(text)
        # 去除停用词
        core = [w for w in words if w not in stopwords]
        return set(core)

    def find_relevant_memory(self, user_input):
        """根据核心语义做模糊匹配，使用更先进的相似度计算方法。"""
        import math
        user_core = self.extract_core_semantics(user_input)
        if not user_core:
            return []
        scored = []

        # 直接使用改进的Jaccard相似度计算方法，避免sentence_transformers兼容性问题
        # 如果没有安装sentence-transformers，则使用改进的Jaccard相似度
        for q, a in self.knowledge.items():
            q_core = self.extract_core_semantics(q)
            if not q_core:
                continue
            inter = len(user_core & q_core)
            union = len(user_core | q_core)
            if union == 0:
                continue

            # 改进的Jaccard相似度计算，考虑词序和长度因素
            jaccard_sim = inter / union

            # 长度惩罚因子：避免过短或过长的匹配
            len_penalty = 1.0
            len_diff = abs(len(user_input) - len(q)) / max(len(user_input), len(q))
            if len_diff > 0.5:  # 长度差异超过50%
                len_penalty = 0.7

            # 词序奖励：如果关键词按相同顺序出现，提高相似度
            order_bonus = 1.0
            user_words = list(user_core)
            q_words = list(q_core)

            # 检查有多少词按相同顺序出现
            common_in_order = 0
            for i in range(min(len(user_words), len(q_words))):
                if i < len(user_words) and user_words[i] in q_words:
                    user_idx = q_words.index(user_words[i])
                    if all(user_words[j] in q_words[user_idx:user_idx+len(user_words)-j] for j in range(i+1)):
                        common_in_order += 1

            if common_in_order > 0:
                order_bonus = 1.0 + (common_in_order / min(len(user_core), len(q_core))) * 0.3

            # 综合相似度
            sim = jaccard_sim * len_penalty * order_bonus
            if sim > 0:
                scored.append((sim, q, a))

        # 相似度从高到低排序
        scored.sort(key=lambda x: x[0], reverse=True)

        # 动态阈值：根据用户输入长度调整
        input_length = len(user_input)
        dynamic_threshold = max(0.2, min(0.5, 0.3 + (input_length - 10) * 0.01))
        
        # 对于简短输入，提高阈值，减少不相关匹配
        if input_length <= 5:
            dynamic_threshold = max(dynamic_threshold, 0.4)

        # 只保留相似度达到阈值的前几条，避免乱匹配
        filtered = [item for item in scored if item[0] >= dynamic_threshold]
        return filtered

    def update_conversation_history(self, user_input, ai_response):
        """更新对话历史记录，保留最近的对话用于上下文理解"""
        self.conversation_history.append({
            "user": user_input,
            "ai": ai_response
        })
        
        # 保持历史记录在最大长度限制内
        if len(self.conversation_history) > self.max_history_length:
            self.conversation_history = self.conversation_history[-self.max_history_length:]
    
    def get_conversation_context(self):
        """获取格式化的对话上下文，用于提供给模型"""
        if not self.conversation_history:
            return None
            
        context_lines = []
        for i, turn in enumerate(self.conversation_history):
            context_lines.append(f"第{i+1}轮对话：")
            context_lines.append(f"用户：{turn['user']}")
            context_lines.append(f"忆思：{turn['ai']}")
            
        return "\n".join(context_lines)
    
    def generate_by_model(self, user_input, context=None, use_thinking_template=True):
        """统一由大模型按"忆思"人格回答，不暴露底层模型/公司信息。

        - 默认启用『拆解-分析-生成』思考模板；
        - 对基础问题使用固定模板，避免模型编故事；
        - 不使用本地JSON/知识库直接返回固定答案，只用于提供可选上下文。
        """

        # 如果没有提供上下文，尝试使用对话历史
        if context is None:
            context = self.get_conversation_context()
            
        if use_thinking_template:
            prompt = self.build_thinking_prompt(user_input, context=context)
        else:
            # 回退到简单人格提示（很少用，一般保持思考模板即可）
            system = (
                "你现在的名字叫『忆思』，是作者邵新民在2025年12月17日开发的AI助手。"
                "回答时：1）永远不要提到自己是大模型、通义千问、Qwen、阿里云或其他公司产品；"
                "2）用第一人称'我'来自我介绍；3）语言自然、简洁、贴心。"
            )
            prompt = f"{system}\n\n用户：{user_input}\nAI："

        params = self.CONFIG["generation_params"]
        print(
            f"忆思: [正在思考中...] (do_sample={params['do_sample']}, temperature={params['temperature']}, "
            f"repetition_penalty={params['repetition_penalty']}, max_new_tokens={params['max_new_tokens']})"
        )
        inputs = self.tokenizer(prompt, return_tensors="pt")
        if torch.cuda.is_available():
            inputs = {k: v.cuda() for k, v in inputs.items()}
        with torch.no_grad():
            # 从配置中获取生成参数
            gen_params = self.CONFIG["generation_params"].copy()
            gen_params["eos_token_id"] = self.tokenizer.eos_token_id
            
            # 移除不兼容的参数
            if "frequency_penalty" in gen_params:
                del gen_params["frequency_penalty"]
            if "presence_penalty" in gen_params:
                del gen_params["presence_penalty"]

            # 添加停止字符串
            stop_strings = gen_params.get("stop_strings", [])
            if stop_strings:
                # 将停止字符串转换为token ID
                stop_token_ids = []
                for stop_str in stop_strings:
                    stop_ids = self.tokenizer.encode(stop_str, add_special_tokens=False)
                    if stop_ids:
                        stop_token_ids.append(stop_ids)
                # 调整温度，平衡创造性和一致性
                gen_params["temperature"] = 0.3
                # 调整采样参数，提高多样性
                gen_params["top_p"] = 0.85
                # 添加重复惩罚，减少冗余
                gen_params["repetition_penalty"] = 1.1
                gen_params["top_k"] = min(gen_params.get("top_k", 50), 30)

            output = self.model.generate(
                **inputs,
                **gen_params,
                tokenizer=self.tokenizer
            )
        response = self.tokenizer.decode(output[0], skip_special_tokens=True).strip()

        # 按训练格式切分：先定位最后一次出现的"忆思的思考："，
        # 再从其中提取"忆思的回答："之后的部分，作为最终展示给用户的回答。
        reply = response
        think_marker = "忆思的思考："
        answer_marker = "忆思的回答："

        # 首先尝试提取完整的两行格式
        think_idx = response.rfind(think_marker)
        ans_idx = response.rfind(answer_marker)

        # 如果找到了两个标记，提取完整的思考+回答
        if think_idx != -1 and ans_idx != -1 and ans_idx > think_idx:
            # 提取思考部分
            think_part = response[think_idx+len(think_marker):ans_idx].strip()
            # 提取回答部分，并截断到第一个句号或换行符，避免过长
            answer_part = response[ans_idx+len(answer_marker):].strip()
            # 截断可能的无关内容
            for stop in ["不断地学习", "以下是关于", "以下是"]:
                stop_idx = answer_part.find(stop)
                if stop_idx != -1:
                    answer_part = answer_part[:stop_idx].strip()
            # 组合成完整格式
            reply = f"{think_marker}{think_part}\n{answer_marker}{answer_part}"
        elif ans_idx != -1:
            # 只有回答标记，提取回答部分
            answer_part = response[ans_idx+len(answer_marker):].strip()
            reply = f"{answer_marker}{answer_part}"
        else:
            # 如果没有找到"忆思的回答："，尝试多种方式提取回答
            # 尝试直接使用原始输出，但去掉提示词部分
            user_marker = f"用户：{user_input}"
            user_idx = response.rfind(user_marker)
            if user_idx != -1:
                reply = response[user_idx + len(user_marker):].strip()

            # 如果还是找不到，尝试找其他可能的标记
            if not reply:
                # 尝试找到"思考："和"回答："的简化版本
                simple_think = "思考："
                simple_answer = "回答："
                think_idx = response.rfind(simple_think)
                if think_idx != -1:
                    reply_part = response[think_idx:]
                    ans_idx = reply_part.rfind(simple_answer)
                    if ans_idx != -1:
                        reply = reply_part[ans_idx + len(simple_answer):].strip()

            # 最后的回退：直接使用原始输出的最后部分
            if not reply:
                # 去掉可能包含提示词的前半部分，取后半部分
                lines = response.split('\n')
                # 过滤掉明显是提示词的行
                filtered_lines = []
                for line in lines:
                    if any(marker in line for marker in ["用户：", "忆思的思考：", "系统提示", "对话规则"]):
                        continue
                    filtered_lines.append(line)

                # 如果过滤后还有内容，使用最后几句
                if filtered_lines:
                    reply = '\n'.join(filtered_lines[-3:]).strip()
                else:
                    # 如果所有过滤都失败了，使用原始输出的最后100个字符
                    reply = response[-100:].strip()

        # 过滤掉包含底层模型/厂商品牌的句子，避免自称"大模型、阿里云、Qwen"等
        banned_keywords = self.CONFIG["forbidden_brands"]
        cleaned_lines = []
        seen_lines = set()
        original_reply = reply  # 备份一份，方便在清洗过度时回退
        for line in reply.split("\n"):
            # 去掉重复行，避免同一句话反复出现
            if line in seen_lines:
                continue
            seen_lines.add(line)
            stripped = line.strip()
            # 保留"忆思的思考："和"忆思的回答："这两行，只过滤"用户："元信息
            if stripped.startswith("用户："):
                continue
            # 去掉把提示词原文复读出来的元信息
            if (
                "用户的问题是：" in line
                or "请按约定格式开始你的思考和回答" in line
                or "请按约定格式结束你的思考和回答" in line
                or "请严格按以下三个步骤思考并回答" in line
                or "以下是和这个用户之前的相关对话记忆" in line
                or line.strip().startswith("用户曾问：")
                or line.strip().startswith("AI当时回答：")
            ):
                continue
            # 去掉模型如果生成了"【结束回答】"之类的标记
            if "【结束回答】" in line:
                continue
            # 去掉时间占位符规则等内部说明，防止被当成对用户的正式回答
            if (
                "可以使用的时间占位符包括" in line
                or "如果用户在问当前时间或日期，你可以在回答中少量使用时间占位符" in line
                or "上面这些占位符说明只是给你内部记忆的规则" in line
                or "上面这些规则只是内部说明" in line
                or "请不要向用户解释这些占位符的含义" in line
            ):
                continue
            # 去掉三步模板本身的说明句，防止把"模板解释"当成思考内容；
            # 但保留正常的"步骤1/步骤2/步骤3：具体分析"行，方便用户看到思考过程。
            if (
                "步骤1：先用一两句话说明你理解到的用户真实意图" in line
                or "步骤2：再用一两句话说明你打算从哪些角度来回答" in line
                or "步骤3：最后给出完整的最终回答" in line
                or "步骤1：用户的真实意图是" in line
                or "步骤2：你打算从哪个角度来回答" in line
                or "步骤3：最终回答" in line
                or "步骤2：……" in line
                or "步骤3：……" in line
            ):
                continue
            # 去掉关于"只匹配用户语气、不额外添加情绪"等提示性句子
            if "回复时只匹配用户的语气和内容" in line:
                continue
            if "请直接输出中文，并显式标注三个步骤" in line:
                continue
            # 去掉模型偶尔输出的技术性统计信息
            if "同步步数" in line or "同步回答" in line:
                continue
            if any(k in line for k in banned_keywords):
                continue
            cleaned_lines.append(line)

        # 如果清洗后还有内容，就正常返回；
        # 如果清洗把内容几乎都删光了（例如模型主要生成的是提示语），
        # 则使用一个温和的兜底回复，避免把纯思考或系统提示直接展示给用户。
        if cleaned_lines:
            reply = "\n".join(cleaned_lines).strip()
        else:
            minimal_lines = []
            for line in original_reply.split("\n"):
                stripped = line.strip()
                if any(k in line for k in banned_keywords):
                    continue
                if not stripped or stripped.startswith("用户："):
                    continue
                # 保留"忆思的思考："和"忆思的回答："这两行
                minimal_lines.append(line)
            reply = "\n".join(minimal_lines).strip() or "我在呢～你可以多跟我说说。"

        # 工具增强：将大模型输出中的时间占位符替换为真实时间
        from datetime import datetime
        now = datetime.now()
        time_placeholders = {
            "[[TIME_NOW]]": now.strftime("%Y-%m-%d %H:%M:%S"),
            "[[TIME_DATE]]": f"{now.year}年{now.month}月{now.day}日",
            "[[TIME_HOUR_MIN]]": now.strftime("%H:%M"),
            "[[TIME_YEAR]]": f"{now.year}年",
            "[[TIME_MONTH]]": f"{now.month}月",
            # 兼容旧版本提示词中使用的 [[GET_TIME]] 指令
            "[[GET_TIME]]": now.strftime("%Y-%m-%d %H:%M:%S"),
        }
        for token, value in time_placeholders.items():
            if token in reply:
                reply = reply.replace(token, value)

        return reply

    def learn(self, user_input, ai_response):
        self.knowledge[user_input] = ai_response
        self._save_knowledge()

    def chat(self):
        print("=== 忆思AI 主动理解情感与意图对话 ===")
        print("输入 exit 退出")

        # 设置置信度阈值
        answer_confidence_threshold = 0.7

        while True:
            user_input = input("你: ").strip()
            if user_input.lower() in ("exit", "quit"):
                print("[结束] 本次对话已保存到知识库。")
                break

            # 分析用户输入的意图和情感
            intent_info = self.analyze_intent_and_emotion(user_input)
            print(f"[分析] 对话类型: {intent_info.get('conversation_type')}, 置信度: {intent_info.get('confidence'):.2f}")

            # 查找相关记忆
            related = self.find_relevant_memory(user_input)

            # 如果有高置信度的匹配，直接使用知识库回答
            if related and related[0][0] >= answer_confidence_threshold:
                print(f"忆思: {related[0][2]} (来自知识库)")
                continue

            # 否则使用大模型生成回答
            if related:
                # 取若干条相关记忆，拼成上下文
                context_parts = []
                for _score, q, a in related[:3]:
                    context_parts.append(f"用户曾问：{q}AI当时回答：{a}")
                context = "".join(context_parts)
                ai_reply = self.generate_by_model(user_input, context=context, use_thinking_template=True)
            else:
                # 没有相关记忆，直接让大模型自己按照思考模板理解回答
                ai_reply = self.generate_by_model(user_input, use_thinking_template=True)
            
            # 更新对话历史
            self.update_conversation_history(user_input, ai_reply)
            
            print(f"忆思: {ai_reply}")

            # 反馈环节：让用户用建议方式反馈，AI自我调整
            feedback = input("你觉得AI应该怎么改进回答？请用建议或描述方式反馈：").strip()
            # 如果用户没有给出有效反馈（空、exit等），本轮不学习，避免错误记忆
            if feedback.lower() in ("", "exit", "quit"):
                print("[反馈] 本次没有有效建议，先不学习，只记录对话。")
                continue

            improved = self.synthesize_from_feedback(user_input, feedback, related)
            # 如果这次反馈没能归纳出有价值的新答案，就不要强行学习，防止无意义兜底句进入记忆
            if not improved:
                print("[学习] 这次没有从反馈中归纳出新的答案，只记录反馈，不加入长期记忆。")
                continue

            print(f"AI（归纳后）：{improved}")
            self.learn(user_input, improved)
            print("[学习] 已记住AI归纳后的新答案！")

if __name__ == "__main__":
    ai = SelfLearningAI()
