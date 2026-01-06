"""忆思长期学习系统（修复版）

实现全面LoRA微调+知识库构建的长期学习策略，解决依赖和网络问题。
"""

import os
import json
import torch
import numpy as np
from typing import Dict, List, Any, Tuple, Optional, Union
from transformers import AutoTokenizer, AutoModelForCausalLM, TrainingArguments, Trainer, DataCollatorForLanguageModeling
from peft import PeftModel, get_peft_model, LoraConfig, TaskType
from datasets import Dataset
import re
from datetime import datetime
import pickle

# 导入本地模型加载器
from .yisi_local_model_loader import load_local_model, get_model_paths, ensure_model_exists

class YisiLongTermLearningFixed:
    """忆思长期学习系统（修复版）"""

    def __init__(self):
        # 加载本地模型
        if not ensure_model_exists():
            raise Exception("模型不存在，请先下载模型到本地")

        config = get_model_paths()
        self.tokenizer, self.model = load_local_model(
            config["model_dir"], 
            config.get("lora_dir")
        )

        # 知识库
        self.knowledge_base = {}
        self.conversation_examples = {}
        self.conversation_history = []

        # 学习配置
        self.learning_config = {
            "lora": {
                "r": 64,  # LoRA秩
                "lora_alpha": 16,
                "target_modules": ["q_proj", "v_proj", "k_proj", "o_proj", "gate_proj", "up_proj", "down_proj"],
                "lora_dropout": 0.05,
                "bias": "none",
                "task_type": TaskType.CAUSAL_LM
            },
            "training": {
                "batch_size": 4,
                "gradient_accumulation_steps": 4,
                "learning_rate": 2e-5,
                "num_train_epochs": 3,
                "lr_scheduler_type": "cosine",
                "warmup_steps": 100,
                "save_steps": 500,
                "eval_steps": 500,
                "logging_steps": 10
            }
        }

        self.load_knowledge()

    def load_knowledge(self):
        """加载知识库"""
        # 加载知识库
        kb_path = os.path.join(os.path.dirname(__file__), "..", "data", "knowledge_base.json")
        if os.path.exists(kb_path):
            with open(kb_path, 'r', encoding='utf-8') as f:
                self.knowledge_base = json.load(f)
            print(f"[长期学习] 已加载知识库，包含 {len(self.knowledge_base)} 条记录")

        # 加载对话示例
        examples_path = os.path.join(os.path.dirname(__file__), "..", "data", "conversation_examples.json")
        if os.path.exists(examples_path):
            with open(examples_path, 'r', encoding='utf-8') as f:
                self.conversation_examples = json.load(f)
            print(f"[长期学习] 已加载对话示例，包含 {sum(len(v) for v in self.conversation_examples.values())} 个示例")

        # 加载对话历史
        history_path = os.path.join(os.path.dirname(__file__), "..", "data", "conversation_history.json")
        if os.path.exists(history_path):
            with open(history_path, 'r', encoding='utf-8') as f:
                self.conversation_history = json.load(f)
            print(f"[长期学习] 已加载对话历史，包含 {len(self.conversation_history)} 条记录")

    def save_knowledge(self):
        """保存知识库"""
        # 确保目录存在
        data_dir = os.path.join(os.path.dirname(__file__), "..", "data")
        os.makedirs(data_dir, exist_ok=True)

        # 保存知识库
        kb_path = os.path.join(data_dir, "knowledge_base.json")
        with open(kb_path, 'w', encoding='utf-8') as f:
            json.dump(self.knowledge_base, f, ensure_ascii=False, indent=2)
        print(f"[长期学习] 已保存知识库: {kb_path}")

        # 保存对话示例
        examples_path = os.path.join(data_dir, "conversation_examples.json")
        with open(examples_path, 'w', encoding='utf-8') as f:
            json.dump(self.conversation_examples, f, ensure_ascii=False, indent=2)
        print(f"[长期学习] 已保存对话示例: {examples_path}")

        # 保存对话历史
        history_path = os.path.join(data_dir, "conversation_history.json")
        with open(history_path, 'w', encoding='utf-8') as f:
            json.dump(self.conversation_history, f, ensure_ascii=False, indent=2)
        print(f"[长期学习] 已保存对话历史: {history_path}")

    def learn_from_conversation(self, user_input: str, ai_response: str, feedback: str = None):
        """从对话中学习"""
        # 分析对话类型
        conversation_type = self._analyze_conversation_type(user_input)

        # 添加到对话历史
        self.conversation_history.append({
            "timestamp": datetime.now().isoformat(),
            "user_input": user_input,
            "ai_response": ai_response,
            "feedback": feedback,
            "conversation_type": conversation_type
        })

        # 更新知识库
        self._update_knowledge_base(user_input, ai_response, conversation_type)

        # 添加到对话示例
        if conversation_type not in self.conversation_examples:
            self.conversation_examples[conversation_type] = []

        self.conversation_examples[conversation_type].append({
            "user_input": user_input,
            "ai_response": ai_response,
            "feedback": feedback,
            "timestamp": datetime.now().isoformat()
        })

        # 定期保存知识
        if len(self.conversation_history) % 10 == 0:
            self.save_knowledge()

        # 定期微调模型
        if len(self.conversation_history) % 50 == 0:
            self._fine_tune_model()

        print(f"[长期学习] 已从对话学习: {conversation_type}")

    def _analyze_conversation_type(self, user_input: str) -> str:
        """分析对话类型"""
        # 问题检测
        question_indicators = ["什么", "谁", "哪里", "为什么", "怎么", "如何", "吗", "呢", "？", "几", "多少", "何时"]
        if any(indicator in user_input for indicator in question_indicators):
            return "信息查询"

        # 请求帮助检测
        help_indicators = ["帮我", "能否", "可以", "能不能", "可否", "请"]
        if any(indicator in user_input for indicator in help_indicators):
            return "请求帮助"

        # 情感表达检测
        positive_emotions = ["开心", "高兴", "快乐", "兴奋", "喜欢", "爱", "棒", "好", "赞", "优秀", "完美"]
        negative_emotions = ["难过", "伤心", "生气", "愤怒", "郁闷", "讨厌", "恨", "糟糕", "差", "失败", "失望"]

        for emotion in positive_emotions:
            if emotion in user_input:
                return "情感表达(积极)"

        for emotion in negative_emotions:
            if emotion in user_input:
                return "情感表达(消极)"

        # 问候检测
        greetings = ["你好", "嗨", "哈喽", "早上好", "晚上好", "下午好", "再见", "拜拜"]
        if any(greeting in user_input for greeting in greetings):
            return "问候"

        # 分享/陈述检测
        sharing_indicators = ["我觉得", "我认为", "我想说", "告诉你", "分享", "我最近", "今天", "昨天"]
        if any(indicator in user_input for indicator in sharing_indicators):
            return "分享陈述"

        # 默认为闲聊
        return "闲聊"

    def _update_knowledge_base(self, user_input: str, ai_response: str, conversation_type: str):
        """更新知识库"""
        # 提取关键词
        user_keywords = self._extract_keywords(user_input)

        # 为每个关键词添加知识
        for keyword in user_keywords:
            if keyword not in self.knowledge_base:
                self.knowledge_base[keyword] = {
                    "examples": [],
                    "conversation_types": {},
                    "related_responses": []
                }

            # 添加示例
            self.knowledge_base[keyword]["examples"].append({
                "user_input": user_input,
                "ai_response": ai_response,
                "conversation_type": conversation_type,
                "timestamp": datetime.now().isoformat()
            })

            # 更新对话类型计数
            if conversation_type not in self.knowledge_base[keyword]["conversation_types"]:
                self.knowledge_base[keyword]["conversation_types"][conversation_type] = 0
            self.knowledge_base[keyword]["conversation_types"][conversation_type] += 1

            # 添加相关回应
            if ai_response not in self.knowledge_base[keyword]["related_responses"]:
                self.knowledge_base[keyword]["related_responses"].append(ai_response)

    def _extract_keywords(self, text: str) -> List[str]:
        """提取关键词"""
        # 简单的关键词提取
        # 实际应用中可以使用更先进的NLP技术
        keywords = []

        # 提取名词短语
        noun_phrases = re.findall(r'([\u4e00-\u9fa5]+(?:的[\u4e00-\u9fa5]+)*)', text)
        keywords.extend(noun_phrases)

        # 提取关键词
        words = re.findall(r'([\u4e00-\u9fa5]{2,})', text)
        keywords.extend(words)

        # 去重并过滤短词
        keywords = list(set([k for k in keywords if len(k) >= 2]))

        return keywords[:5]  # 限制数量

    def _fine_tune_model(self):
        """微调模型"""
        print("[长期学习] 开始微调模型...")

        # 准备训练数据
        train_data = []
        for conv_type, examples in self.conversation_examples.items():
            for example in examples:
                # 格式化为训练样本
                prompt = f"用户: {example['user_input']}\n忆思: {example['ai_response']}"
                train_data.append({"text": prompt})

        # 创建数据集
        dataset = Dataset.from_list(train_data)

        # 分词
        def tokenize_function(examples):
            return self.tokenizer(
                examples["text"],
                truncation=True,
                padding="max_length",
                max_length=256,
                return_tensors="pt"
            )

        tokenized_dataset = dataset.map(tokenize_function, batched=True)

        # 设置训练参数
        training_args = TrainingArguments(
            output_dir="./yisi_lora_long_term",
            overwrite_output_dir=True,
            num_train_epochs=self.learning_config["training"]["num_train_epochs"],
            per_device_train_batch_size=self.learning_config["training"]["batch_size"],
            gradient_accumulation_steps=self.learning_config["training"]["gradient_accumulation_steps"],
            learning_rate=self.learning_config["training"]["learning_rate"],
            lr_scheduler_type=self.learning_config["training"]["lr_scheduler_type"],
            warmup_steps=self.learning_config["training"]["warmup_steps"],
            logging_steps=self.learning_config["training"]["logging_steps"],
            save_steps=self.learning_config["training"]["save_steps"],
            eval_steps=self.learning_config["training"]["eval_steps"],
            fp16=True,
            evaluation_strategy="steps",
            save_strategy="steps",
            load_best_model_at_end=True,
        )

        # 创建训练器
        trainer = Trainer(
            model=self.model,
            args=training_args,
            train_dataset=tokenized_dataset,
            data_collator=DataCollatorForLanguageModeling(
                tokenizer=self.tokenizer,
                mlm=False
            )
        )

        # 开始训练
        trainer.train()

        # 保存模型
        trainer.save_model("./yisi_lora_long_term")

        print("[长期学习] 模型微调完成")

    def generate_response(self, user_input: str, context: Optional[str] = None) -> str:
        """生成回应"""
        # 分析对话类型
        conversation_type = self._analyze_conversation_type(user_input)

        # 检查知识库
        response = self._search_knowledge_base(user_input, conversation_type)
        if response:
            return response

        # 使用模型生成回应
        return self._generate_with_model(user_input, conversation_type, context)

    def _search_knowledge_base(self, user_input: str, conversation_type: str) -> Optional[str]:
        """搜索知识库"""
        # 提取关键词
        keywords = self._extract_keywords(user_input)

        # 搜索匹配的知识
        matches = []
        for keyword in keywords:
            if keyword in self.knowledge_base:
                for example in self.knowledge_base[keyword]["examples"]:
                    if example["conversation_type"] == conversation_type:
                        matches.append(example["ai_response"])

        if matches:
            # 返回最匹配的回应
            return matches[0]

        return None

    def _generate_with_model(self, user_input: str, conversation_type: str, context: Optional[str]) -> str:
        """使用模型生成回应"""
        # 构建提示词
        prompt = f"""你是一个名为忆思的AI助手。
当前对话类型: {conversation_type}
"""

        if context:
            prompt += f"上下文: {context}\n"

        prompt += f"用户: {user_input}\n忆思的回答:"

        # 生成回应
        inputs = self.tokenizer(prompt, return_tensors="pt")
        with torch.no_grad():
            outputs = self.model.generate(
                inputs.input_ids,
                max_new_tokens=50,
                temperature=0.7,
                do_sample=True,
                pad_token_id=self.tokenizer.eos_token_id
            )

        response = self.tokenizer.decode(
            outputs[0][inputs.input_ids.shape[1]:],
            skip_special_tokens=True
        ).strip()

        # 提取回答部分
        if "忆思的回答:" in response:
            response = response.split("忆思的回答:")[1].strip()

        return response

if __name__ == "__main__":
    # 测试长期学习系统
    try:
        learning_system = YisiLongTermLearningFixed()
        print("[长期学习] 系统初始化成功！")

        # 测试对话
        response = learning_system.generate_response("你好")
        print(f"测试回应: {response}")

    except Exception as e:
        print(f"[错误] 系统初始化失败: {e}")
