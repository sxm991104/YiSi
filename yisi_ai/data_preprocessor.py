
import os
import json
import re
import sqlite3
from typing import Dict, List, Tuple, Any, Optional
import logging
from datetime import datetime

logger = logging.getLogger("DataPreprocessor")

class DataPreprocessor:
    """数据预处理器 - 准备训练数据"""

    def __init__(self, output_dir: str = "training_data"):
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)

        # 创建训练数据库
        self.db_path = os.path.join(output_dir, "training_data.sqlite")
        self._init_db()

    def _init_db(self):
        """初始化训练数据库"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        # 创建对话样本表
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS conversation_samples (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_input TEXT NOT NULL,
            intent TEXT NOT NULL,
            thinking TEXT NOT NULL,
            response TEXT NOT NULL,
            is_meme BOOLEAN DEFAULT FALSE,
            meme_name TEXT,
            quality_score REAL DEFAULT 0.0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """)

        # 创建语义对等样本表
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS semantic_samples (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            canonical_form TEXT NOT NULL,
            variant TEXT NOT NULL,
            context_type TEXT,
            confidence REAL DEFAULT 0.0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """)

        # 创建梗样本表
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS meme_samples (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            description TEXT,
            examples TEXT,
            response_template TEXT,
            context_type TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """)

        conn.commit()
        conn.close()

    def add_conversation_sample(self, user_input: str, intent: str, 
                               thinking: str, response: str, 
                               is_meme: bool = False, meme_name: str = None,
                               quality_score: float = 0.5):
        """添加对话样本"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute("""
        INSERT INTO conversation_samples 
        (user_input, intent, thinking, response, is_meme, meme_name, quality_score)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (user_input, intent, thinking, response, is_meme, meme_name, quality_score))

        conn.commit()
        conn.close()

    def add_semantic_sample(self, canonical_form: str, variant: str, 
                           context_type: str = None, confidence: float = 0.5):
        """添加语义对等样本"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute("""
        INSERT OR REPLACE INTO semantic_samples 
        (canonical_form, variant, context_type, confidence)
        VALUES (?, ?, ?, ?)
        """, (canonical_form, variant, context_type, confidence))

        conn.commit()
        conn.close()

    def add_meme_sample(self, name: str, description: str, examples: str, 
                       response_template: str, context_type: str = "general"):
        """添加梗样本"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute("""
        INSERT OR REPLACE INTO meme_samples 
        (name, description, examples, response_template, context_type)
        VALUES (?, ?, ?, ?, ?)
        """, (name, description, examples, response_template, context_type))

        conn.commit()
        conn.close()

    def load_conversation_data(self, file_path: str):
        """从文件加载对话数据"""
        if not os.path.exists(file_path):
            logger.error(f"文件不存在: {file_path}")
            return

        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)

            # 假设数据是对话列表
            for item in data:
                if "user_input" in item and "response" in item:
                    user_input = item["user_input"]
                    intent = item.get("intent", "unknown")
                    thinking = item.get("thinking", "")
                    response = item["response"]
                    is_meme = item.get("is_meme", False)
                    meme_name = item.get("meme_name")
                    quality_score = item.get("quality_score", 0.5)

                    self.add_conversation_sample(
                        user_input, intent, thinking, response,
                        is_meme, meme_name, quality_score
                    )

            logger.info(f"已从 {file_path} 加载对话数据")
        except Exception as e:
            logger.error(f"加载对话数据失败: {str(e)}")

    def generate_training_data(self, output_format: str = "jsonl") -> str:
        """生成训练数据"""
        output_file = os.path.join(self.output_dir, f"training_data.{output_format}")

        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        # 获取所有对话样本
        cursor.execute("""
        SELECT user_input, intent, thinking, response, is_meme, meme_name
        FROM conversation_samples
        WHERE quality_score >= 0.6
        ORDER BY quality_score DESC
        """)

        samples = cursor.fetchall()
        conn.close()

        # 生成训练数据
        if output_format == "jsonl":
            with open(output_file, 'w', encoding='utf-8') as f:
                for user_input, intent, thinking, response, is_meme, meme_name in samples:
                    # 构建提示词
                    if is_meme:
                        prompt = f"""你是忆思，一个友好的AI助手。用户提到了一个网络流行梗。

梗名称: {meme_name}

请按照以下两行格式输出：
第一行：忆思的思考：[你对这个梗的理解和如何回应的思考]
第二行：忆思的回答：[自然、友好的回应，可以适当使用梗或解释梗]

用户：{user_input}
忆思的思考：{thinking}
忆思的回答：{response}"""
                    else:
                        prompt = f"""你是忆思，一个友好的AI助手。用户的意图是: {intent}

请按照以下两行格式输出：
第一行：忆思的思考：[你的真实思考过程]
第二行：忆思的回答：[根据思考的自然回应]

用户：{user_input}
忆思的思考：{thinking}
忆思的回答：{response}"""

                    # 写入JSONL格式
                    json_obj = {
                        "prompt": prompt,
                        "completion": ""
                    }
                    f.write(json.dumps(json_obj, ensure_ascii=False) + "\n")

        logger.info(f"训练数据已生成: {output_file}")
        return output_file

    def create_initial_dataset(self):
        """创建初始数据集"""
        # 添加基本问候数据
        greetings = [
            ("你好", "greeting", "用户在打招呼，我应该友好回应", "你好！很高兴见到你。"),
            ("你好呀", "greeting", "用户在友好地打招呼，我应该热情回应", "你好呀！今天过得怎么样？"),
            ("哈喽", "greeting", "用户用非正式方式打招呼，我应该轻松回应", "哈喽！有什么我可以帮助你的吗？"),
            ("Hi", "greeting", "用户用英文打招呼，我应该用英文或中文回应", "Hi! How can I help you today?"),
            ("Hello", "greeting", "用户用英文打招呼，我应该友好回应", "Hello! Nice to meet you."),
            ("早上好", "greeting", "用户在早上打招呼，我应该回应早上好", "早上好！新的一天开始了！"),
            ("晚上好", "greeting", "用户在晚上打招呼，我应该回应晚上好", "晚上好！今天过得怎么样？"),
            ("在吗", "greeting", "用户在确认我是否在线，我应该确认并询问需要什么帮助", "在的！有什么我可以帮助你的吗？"),
        ]

        for user_input, intent, thinking, response in greetings:
            self.add_conversation_sample(user_input, intent, thinking, response, quality_score=0.9)

        # 添加基本问题数据
        questions = [
            ("你叫什么", "question", "用户在问我的名字，我应该直接回答", "我叫忆思，是一个AI助手。"),
            ("你是谁", "question", "用户在问我的身份，我应该介绍自己", "我是忆思，一个友好的AI助手，可以回答问题和进行对话。"),
            ("谁开发的你", "question", "用户在问我的开发者，我应该回答", "我是由邵新民开发的AI助手。"),
            ("你会做什么", "question", "用户在问我的能力，我应该介绍我的功能", "我可以回答问题、进行对话、提供信息和帮助解决问题。"),
            ("今天天气怎么样", "question", "用户在问天气，但我没有实时天气信息", "抱歉，我无法获取实时天气信息。建议您查看天气应用或网站。"),
            ("现在几点了", "question", "用户在问时间，但我没有实时时钟", "抱歉，我无法获取当前时间。请查看您的设备时钟。"),
        ]

        for user_input, intent, thinking, response in questions:
            self.add_conversation_sample(user_input, intent, thinking, response, quality_score=0.9)

        # 添加基本梗数据
        memes = [
            ("YYDS", "永远的神", "网络流行语，表示'永远的神'，用来赞美某人或某物", 
             "这确实很厉害，可以说是YYDS了"),
            ("绝绝子", "太棒了", "网络流行语，表示'太棒了'或'太差了'，通常根据上下文判断", 
             "这确实很绝绝子"),
            ("破防了", "情感被触动", "网络流行语，指心理防线被突破，情感受到触动", 
             "我理解，这种事确实容易让人破防"),
            ("栓Q", "谢谢你", "网络流行语，是'thank you'的谐音，表达感谢", 
             "不客气，很高兴能帮到你"),
            ("emo了", "情绪低落", "网络流行语，指情绪低落、伤感", 
             "听起来你现在情绪不太好，需要聊聊吗？"),
        ]

        for name, desc, examples, response in memes:
            self.add_meme_sample(name, desc, examples, response)

        # 添加语义对等数据
        semantic_pairs = [
            ("你好", "你好呀"),
            ("你好", "哈喽"),
            ("你好", "Hi"),
            ("你好", "Hello"),
            ("你好", "早上好"),
            ("你好", "晚上好"),
            ("再见", "拜拜"),
            ("再见", "回头见"),
            ("再见", "下次聊"),
            ("谢谢", "感谢"),
            ("谢谢", "多谢"),
            ("谢谢", "栓Q"),
        ]

        for canonical, variant in semantic_pairs:
            self.add_semantic_sample(canonical, variant, confidence=0.9)

        logger.info("初始数据集创建完成")

# 示例用法
if __name__ == "__main__":
    preprocessor = DataPreprocessor()
    preprocessor.create_initial_dataset()
    output_file = preprocessor.generate_training_data()
    print(f"训练数据已生成: {output_file}")
