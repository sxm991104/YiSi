
import os
import json
import time
import torch
import numpy as np
from datetime import datetime
from transformers import AutoModelForCausalLM, AutoTokenizer
from typing import Dict, List, Tuple, Any, Optional
import re
import requests
from collections import defaultdict, deque
import sqlite3
import threading
import logging

# 设置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("YiSiSelfLearning")

class SemanticUnderstanding:
    """语义理解模块 - 处理同义表达和意图识别"""

    def __init__(self, model_path: str):
        self.model_path = model_path
        # 确保数据库目录存在
        db_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
        os.makedirs(db_dir, exist_ok=True)
        self.semantic_db_path = os.path.join(db_dir, "semantic_db.sqlite")
        self._init_semantic_db()
        self.similarity_threshold = 0.75

    def _init_semantic_db(self):
        """初始化语义数据库"""
        conn = sqlite3.connect(self.semantic_db_path)
        cursor = conn.cursor()

        # 创建语义映射表
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS semantic_mappings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            phrase TEXT NOT NULL,
            intent TEXT NOT NULL,
            canonical_form TEXT NOT NULL,
            confidence REAL DEFAULT 0.0,
            usage_count INTEGER DEFAULT 1,
            last_used TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            source TEXT DEFAULT 'manual'
        )
        """)

        # 创建同义词表
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS synonyms (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            canonical_form TEXT NOT NULL,
            synonym TEXT NOT NULL,
            context_type TEXT,
            confidence REAL DEFAULT 0.0,
            UNIQUE(canonical_form, synonym)
        )
        """)

        # 创建上下文理解表
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS context_understanding (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            pattern TEXT NOT NULL,
            intent TEXT NOT NULL,
            response_template TEXT,
            confidence REAL DEFAULT 0.0,
            examples TEXT
        )
        """)

        # 添加身份相关的语义映射
        identity_phrases = [
            ("你叫什么", "identity_question", "询问名字", 0.9),
            ("你是谁", "identity_question", "询问身份", 0.9),
            ("你的名字", "identity_question", "询问名字", 0.9),
            ("谁开发", "identity_question", "询问开发者", 0.9),
            ("你叫什么呀", "identity_question", "询问名字", 0.9),
            ("你叫什么名字", "identity_question", "询问名字", 0.9)
        ]

        for phrase, intent, canonical, confidence in identity_phrases:
            cursor.execute("""
                INSERT OR REPLACE INTO semantic_mappings 
                (phrase, intent, canonical_form, confidence) 
                VALUES (?, ?, ?, ?)
            """, (phrase, intent, canonical, confidence))

        conn.commit()
        conn.close()

    def add_semantic_mapping(self, phrase: str, intent: str, canonical_form: str, 
                            confidence: float = 0.8, source: str = "user"):
        """添加语义映射"""
        conn = sqlite3.connect(self.semantic_db_path)
        cursor = conn.cursor()

        # 检查是否已存在
        cursor.execute("""
        SELECT id FROM semantic_mappings 
        WHERE phrase=? AND intent=?
        """, (phrase, intent))

        if cursor.fetchone():
            # 更新使用次数
            cursor.execute("""
            UPDATE semantic_mappings 
            SET usage_count = usage_count + 1,
                last_used = CURRENT_TIMESTAMP,
                confidence = MAX(confidence, ?)
            WHERE phrase=? AND intent=?
            """, (confidence, phrase, intent))
        else:
            # 插入新记录
            cursor.execute("""
            INSERT INTO semantic_mappings 
            (phrase, intent, canonical_form, confidence, source)
            VALUES (?, ?, ?, ?, ?)
            """, (phrase, intent, canonical_form, confidence, source))

        conn.commit()
        conn.close()

    def get_intent(self, phrase: str) -> Tuple[str, float, str]:
        """获取短语意图"""
        conn = sqlite3.connect(self.semantic_db_path)
        cursor = conn.cursor()

        # 精确匹配
        cursor.execute("""
        SELECT intent, confidence, canonical_form 
        FROM semantic_mappings 
        WHERE phrase=?
        ORDER BY confidence DESC, usage_count DESC
        LIMIT 1
        """, (phrase,))

        result = cursor.fetchone()

        if result:
            intent, confidence, canonical_form = result
            conn.close()
            return intent, confidence, canonical_form

        # 模糊匹配
        cursor.execute("""
        SELECT phrase, intent, confidence, canonical_form 
        FROM semantic_mappings
        """)

        best_match = None
        best_score = 0

        for db_phrase, intent, conf, canonical in cursor.fetchall():
            # 简单的相似度计算 (实际应用中可以用更复杂的算法)
            similarity = self._calculate_similarity(phrase, db_phrase)
            if similarity > best_score and similarity >= self.similarity_threshold:
                best_score = similarity
                best_match = (intent, conf * similarity, canonical)

        conn.close()

        if best_match:
            return best_match

        # 如果没有匹配，返回未知意图
        return "unknown", 0.0, phrase

    def _calculate_similarity(self, text1: str, text2: str) -> float:
        """计算文本相似度"""
        # 更复杂的实现，考虑语义相似性
        # 1. 基础词汇相似度
        words1 = set(text1.lower().split())
        words2 = set(text2.lower().split())

        if not words1 or not words2:
            return 0.0

        intersection = len(words1.intersection(words2))
        union = len(words1.union(words2))
        basic_similarity = intersection / union if union > 0 else 0.0

        # 2. 语义相似度 - 检查是否包含关系相关的关键词
        relationship_keywords = ["关系", "啥关系", "什么关系", "我俩", "咱俩", "我们", "之间", "你和我的"]
        text1_has_rel = any(kw in text1 for kw in relationship_keywords)
        text2_has_rel = any(kw in text2 for kw in relationship_keywords)
        
        # 如果两个文本都包含关系关键词，提高相似度
        semantic_boost = 0.3 if (text1_has_rel and text2_has_rel) else 0
        
        # 3. 长度惩罚 - 如果长度差异太大，降低相似度
        len_diff_penalty = max(0, 0.2 - 0.1 * abs(len(text1) - len(text2)) / max(len(text1), len(text2)))
        
        # 综合相似度
        final_similarity = min(1.0, basic_similarity + semantic_boost + len_diff_penalty)
        
        return final_similarity

    def learn_from_conversation(self, original_phrase: str, interpreted_intent: str, 
                              canonical_form: str, user_feedback: Optional[float] = None):
        """从对话中学习"""
        confidence = 0.5  # 初始置信度

        if user_feedback is not None:
            confidence = user_feedback

        self.add_semantic_mapping(original_phrase, interpreted_intent, 
                                canonical_form, confidence, source="conversation")

class CulturalUnderstanding:
    """文化梗理解模块"""

    def __init__(self, model_path: str):
        self.model_path = model_path
        # 确保数据库目录存在
        db_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
        os.makedirs(db_dir, exist_ok=True)
        self.meme_db_path = os.path.join(db_dir, "meme_db.sqlite")
        self._init_meme_db()
        self.meme_sources = [
            "https://www.zhihu.com/api/v4/search_v3?keyword=网络热词",
            # 可以添加更多数据源
        ]
        self.last_update = None
        self.update_interval = 7 * 24 * 60 * 60  # 7天更新一次

    def _init_meme_db(self):
        """初始化梗数据库"""
        conn = sqlite3.connect(self.meme_db_path)
        cursor = conn.cursor()

        # 创建梗表
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS memes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            description TEXT,
            origin TEXT,
            examples TEXT,
            context_type TEXT,
            popularity REAL DEFAULT 0.0,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            last_seen TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            UNIQUE(name)
        )
        """)

        # 创建梗回应表
        cursor.execute("""
        CREATE TABLE IF NOT EXISTS meme_responses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            meme_id INTEGER NOT NULL,
            response_template TEXT NOT NULL,
            appropriateness_score REAL DEFAULT 0.5,
            usage_count INTEGER DEFAULT 0,
            FOREIGN KEY (meme_id) REFERENCES memes (id)
        )
        """)

        conn.commit()
        conn.close()

    def detect_meme(self, text: str) -> Tuple[bool, Optional[Dict]]:
        """检测文本中的梗"""
        conn = sqlite3.connect(self.meme_db_path)
        cursor = conn.cursor()

        # 获取所有梗
        cursor.execute("SELECT id, name, description, examples FROM memes")
        memes = cursor.fetchall()

        for meme_id, name, description, examples in memes:
            # 简单的匹配逻辑
            if name.lower() in text.lower():
                # 获取回应模板
                cursor.execute("""
                SELECT response_template, appropriateness_score 
                FROM meme_responses 
                WHERE meme_id=?
                ORDER BY appropriateness_score DESC, usage_count DESC
                LIMIT 1
                """, (meme_id,))

                response = cursor.fetchone()

                # 更新使用次数
                cursor.execute("""
                UPDATE memes 
                SET last_seen = CURRENT_TIMESTAMP,
                    popularity = popularity + 0.1
                WHERE id=?
                """, (meme_id,))

                if response:
                    cursor.execute("""
                    UPDATE meme_responses 
                    SET usage_count = usage_count + 1
                    WHERE meme_id=? AND response_template=?
                    """, (meme_id, response[0]))

                conn.commit()
                conn.close()

                return True, {
                    "id": meme_id,
                    "name": name,
                    "description": description,
                    "response_template": response[0] if response else None,
                    "appropriateness": response[1] if response else 0.5
                }

        conn.close()
        return False, None

    def add_meme(self, name: str, description: str, examples: str, 
                response_template: str, context_type: str = "general"):
        """添加新梗"""
        conn = sqlite3.connect(self.meme_db_path)
        cursor = conn.cursor()

        try:
            # 添加梗
            cursor.execute("""
            INSERT INTO memes (name, description, examples, context_type)
            VALUES (?, ?, ?, ?)
            """, (name, description, examples, context_type))

            meme_id = cursor.lastrowid

            # 添加回应模板
            cursor.execute("""
            INSERT INTO meme_responses (meme_id, response_template)
            VALUES (?, ?)
            """, (meme_id, response_template))

            conn.commit()
            return meme_id
        except sqlite3.IntegrityError:
            # 梗已存在，只添加新的回应模板
            cursor.execute("""
            SELECT id FROM memes WHERE name=?
            """, (name,))

            result = cursor.fetchone()
            if result:
                meme_id = result[0]
                cursor.execute("""
                INSERT INTO meme_responses (meme_id, response_template)
                VALUES (?, ?)
                """, (meme_id, response_template))

                conn.commit()
                return meme_id
            return None
        finally:
            conn.close()

    def update_memes(self):
        """更新梗数据库"""
        current_time = time.time()

        if self.last_update and (current_time - self.last_update) < self.update_interval:
            return

        logger.info("更新梗数据库...")

        try:
            # 如果有网络源，尝试从网络获取新梗
            if hasattr(self, 'meme_sources') and self.meme_sources:
                # 只尝试第一个源，避免过多网络请求
                source = self.meme_sources[0]
                try:
                    # 添加超时设置
                    response = requests.get(source, timeout=3.0)
                    if response.status_code == 200:
                        # 这里应该解析响应并更新数据库
                        # 为简化，只记录日志
                        logger.info(f"从 {source} 获取到数据")
                    else:
                        logger.warning(f"从 {source} 获取数据失败，状态码: {response.status_code}")
                except requests.RequestException as e:
                    logger.warning(f"网络请求失败: {e}")
            else:
                logger.info("没有配置网络源，跳过网络更新")

            self.last_update = current_time
            logger.info("梗数据库更新完成")
        except Exception as e:
            logger.error(f"更新梗数据库时出错: {e}")
            # 即使出错也更新时间，避免频繁重试
            self.last_update = current_time

    def _safe_update_memes(self):
        """安全地更新梗数据库，在线程中运行"""
        try:
            self.update_memes()
        except Exception as e:
            logger.error(f"安全更新梗数据库失败: {e}")

    def learn_from_conversation(self, text: str, user_response: str, 
                              was_meme: bool, user_feedback: Optional[float] = None):
        """从对话中学习梗"""
        if not was_meme:
            # 如果不是梗，但用户认为是，可能是新梗
            if user_feedback and user_feedback > 0.7:
                # 添加为新梗，但需要更多信息
                logger.info(f"可能发现新梗: {text}")
                # 实际应用中可以请求用户提供更多信息
        else:
            # 如果是梗，根据用户反馈调整回应
            is_meme, meme_info = self.detect_meme(text)
            if is_meme and meme_info:
                meme_id = meme_info["id"]

                # 根据反馈调整适当性分数
                if user_feedback is not None:
                    conn = sqlite3.connect(self.meme_db_path)
                    cursor = conn.cursor()

                    # 更新回应模板的适当性分数
                    cursor.execute("""
                    UPDATE meme_responses 
                    SET appropriateness_score = ?
                    WHERE meme_id=? AND response_template=?
                    """, (user_feedback, meme_id, meme_info["response_template"]))

                    conn.commit()
                    conn.close()

class ContinuousLearning:
    """持续学习模块"""

    def __init__(self, model_path: str, semantic_understanding: SemanticUnderstanding, 
                cultural_understanding: CulturalUnderstanding):
        self.model_path = model_path
        self.semantic = semantic_understanding
        self.cultural = cultural_understanding
        # 确保数据目录存在
        data_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
        os.makedirs(data_dir, exist_ok=True)
        self.conversation_history_path = os.path.join(data_dir, "conversation_history.json")
        self.learning_queue = deque(maxlen=1000)  # 限制队列大小
        self.learning_thread = None
        self.stop_learning = False
        self.min_examples_for_retraining = 50

    def start_learning_thread(self):
        """启动学习线程"""
        if self.learning_thread and self.learning_thread.is_alive():
            return

        self.stop_learning = False
        self.learning_thread = threading.Thread(target=self._learning_loop)
        self.learning_thread.daemon = True
        self.learning_thread.start()
        logger.info("持续学习线程已启动")

    def stop_learning_thread(self):
        """停止学习线程"""
        self.stop_learning = True
        if self.learning_thread:
            self.learning_thread.join(timeout=5)
        logger.info("持续学习线程已停止")

    def _learning_loop(self):
        """学习循环"""
        while not self.stop_learning:
            try:
                if self.learning_queue:
                    # 处理学习队列中的项目
                    item = self.learning_queue.popleft()
                    self._process_learning_item(item)
                else:
                    # 没有学习项目时，定期检查是否需要更新
                    # 使用线程和超时机制防止卡死
                    update_thread = threading.Thread(target=self._safe_update_memes)
                    update_thread.daemon = True
                    update_thread.start()
                    update_thread.join(timeout=5)  # 5秒超时
                    if update_thread.is_alive():
                        logger.warning("梗数据库更新超时，跳过本次更新")

                time.sleep(1)  # 避免占用过多CPU
            except Exception as e:
                logger.error(f"学习循环出错: {e}")

    def _process_learning_item(self, item: Dict[str, Any]):
        """处理学习项目"""
        item_type = item.get("type")

        if item_type == "semantic":
            # 处理语义学习
            self.semantic.learn_from_conversation(
                item["original_phrase"],
                item["interpreted_intent"],
                item["canonical_form"],
                item.get("user_feedback")
            )
        elif item_type == "cultural":
            # 处理文化学习
            self.cultural.learn_from_conversation(
                item["text"],
                item["user_response"],
                item["was_meme"],
                item.get("user_feedback")
            )
        elif item_type == "retrain":
            # 处理模型重训练
            if item.get("force", False) or self._should_retrain():
                self._retrain_model(item.get("examples", []))

    def _safe_update_memes(self):
        """安全地更新梗数据库，在线程中运行"""
        try:
            self.cultural.update_memes()
        except Exception as e:
            logger.error(f"安全更新梗数据库失败: {e}")

    def add_learning_item(self, item: Dict[str, Any]):
        """添加学习项目到队列"""
        self.learning_queue.append(item)

    def record_conversation(self, user_input: str, ai_response: str, 
                          user_feedback: Optional[float] = None):
        """记录对话用于学习"""
        conversation = {
            "timestamp": datetime.now().isoformat(),
            "user_input": user_input,
            "ai_response": ai_response,
            "user_feedback": user_feedback
        }

        # 保存到历史记录
        try:
            with open(self.conversation_history_path, "a", encoding="utf-8") as f:
                f.write(json.dumps(conversation, ensure_ascii=False) + "\n")
        except Exception as e:
            logger.error(f"保存对话历史失败: {e}")

        # 分析对话并添加到学习队列
        self._analyze_and_learn(conversation)

    def _analyze_and_learn(self, conversation: Dict[str, Any]):
        """分析对话并提取学习内容"""
        user_input = conversation["user_input"]
        ai_response = conversation["ai_response"]
        user_feedback = conversation.get("user_feedback")

        # 检测是否是梗
        is_meme, meme_info = self.cultural.detect_meme(user_input)

        if is_meme:
            # 添加到文化学习队列
            self.add_learning_item({
                "type": "cultural",
                "text": user_input,
                "user_response": ai_response,
                "was_meme": True,
                "user_feedback": user_feedback
            })
        else:
            # 尝试理解语义
            intent, confidence, canonical = self.semantic.get_intent(user_input)

            # 如果是未知意图或低置信度，可能需要学习
            if intent == "unknown" or confidence < 0.5:
                # 这里可以添加更复杂的逻辑来提取意图
                # 简化示例，假设我们能够从AI响应中提取意图
                if "忆思的思考：" in ai_response:
                    thought = ai_response.split("忆思的思考：")[1].split("\n")[0].strip()

                    # 添加到语义学习队列
                    self.add_learning_item({
                        "type": "semantic",
                        "original_phrase": user_input,
                        "interpreted_intent": thought,
                        "canonical_form": user_input,  # 简化处理
                        "user_feedback": user_feedback
                    })

    def _should_retrain(self) -> bool:
        """判断是否应该重新训练模型"""
        # 简化实现，实际应用中可以使用更复杂的条件
        try:
            with open(self.conversation_history_path, "r", encoding="utf-8") as f:
                lines = f.readlines()
                return len(lines) >= self.min_examples_for_retraining
        except FileNotFoundError:
            return False

    def _retrain_model(self, examples: List[Dict]):
        """重新训练模型"""
        logger.info("开始重新训练模型...")

        # 这里应该实现实际的重训练逻辑
        # 简化示例，只是记录日志
        logger.info(f"使用 {len(examples)} 个示例重新训练模型")

        # 实际应用中，这里应该:
        # 1. 准备训练数据
        # 2. 设置训练参数
        # 3. 执行训练
        # 4. 评估模型
        # 5. 保存新模型

        logger.info("模型重新训练完成")

class YiSiSelfLearning:
    """忆思自主学习系统主类"""

    def __init__(self, model_path: str):
        self.model_path = model_path
        self.model = None
        self.tokenizer = None
        self.device = "cuda" if torch.cuda.is_available() else "cpu"

        # 初始化组件
        self.semantic = SemanticUnderstanding(model_path)
        self.cultural = CulturalUnderstanding(model_path)
        self.continuous_learning = ContinuousLearning(model_path, self.semantic, self.cultural)
        
        # 添加对话历史记录功能
        self.conversation_history = []  # 存储最近的对话历史
        self.max_history_length = 5     # 最多保留5轮对话

        # 加载模型
        self._load_model()

        # 启动持续学习
        self.continuous_learning.start_learning_thread()

        logger.info("忆思自主学习系统初始化完成")

    def _load_model(self):
        """加载模型和分词器"""
        logger.info(f"加载模型: {self.model_path}")
        self.model = AutoModelForCausalLM.from_pretrained(
            self.model_path,
            torch_dtype=torch.float16 if self.device == "cuda" else torch.float32,
            device_map="auto" if self.device == "cuda" else None,
            trust_remote_code=True
        )

        self.tokenizer = AutoTokenizer.from_pretrained(
            self.model_path,
            trust_remote_code=True
        )

        if self.device == "cpu":
            self.model = self.model.to(self.device)

        logger.info("模型加载完成")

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
    
    def generate_response(self, user_input: str, context: Optional[str] = None) -> str:
        """生成响应"""
        # 检测是否是梗
        is_meme, meme_info = self.cultural.detect_meme(user_input)

        if is_meme and meme_info and meme_info["response_template"]:
            # 如果是梗且有合适的回应模板，使用模板
            response_template = meme_info["response_template"]
            return f"忆思的思考：用户使用了梗'{meme_info['name']}'，我应该用自然的方式回应。\n忆思的回答：{response_template}"

        # 获取意图
        intent, confidence, canonical = self.semantic.get_intent(user_input)

        # 构建提示
        if intent != "unknown" and confidence > 0.5:
            # 如果识别出意图，使用特定提示
            prompt = f"用户意图: {intent}\n用户输入: {user_input}\n\n请按照以下两行格式输出：\n第一行：忆思的思考：[你的真实思考过程]\n第二行：忆思的回答：[根据思考的自然回应]\n\n忆思的思考："
        else:
            # 通用提示
            prompt = f"用户输入: {user_input}\n\n请按照以下两行格式输出：\n第一行：忆思的思考：[你的真实思考过程]\n第二行：忆思的回答：[根据思考的自然回应]\n\n忆思的思考："

        # 如果没有提供上下文，尝试使用对话历史
        if not context:
            context = self.get_conversation_context()
            
        # 添加上下文
        if context:
            prompt = f"上下文: {context}\n\n" + prompt

        # 生成响应
        inputs = self.tokenizer(prompt, return_tensors="pt").to(self.device)

        with torch.no_grad():
            outputs = self.model.generate(
                inputs.input_ids,
                max_new_tokens=250,
                do_sample=True,
                temperature=0.7,
                top_p=0.9,
                repetition_penalty=1.1,
                pad_token_id=self.tokenizer.eos_token_id
            )

        response_text = self.tokenizer.decode(outputs[0], skip_special_tokens=True)

        # 提取生成的部分
        if "忆思的思考：" in response_text:
            response = response_text.split("忆思的思考：")[1]
        else:
            response = response_text[len(prompt):]

        # 确保格式正确
        if not response.startswith("忆思的回答：") and "\n" in response:
            parts = response.split("\n", 1)
            if len(parts) == 2:
                response = f"忆思的思考：{parts[0]}\n忆思的回答：{parts[1]}"
            else:
                response = f"忆思的思考：{parts[0]}\n忆思的回答："
        else:
            response = f"忆思的思考：\n忆思的回答：{response}"

        # 记录对话用于学习
        self.continuous_learning.record_conversation(user_input, response)
        
        # 更新对话历史
        self.update_conversation_history(user_input, response)

        return response

    def provide_feedback(self, user_input: str, ai_response: str, feedback_score: float):
        """提供反馈"""
        # 记录反馈
        self.continuous_learning.record_conversation(user_input, ai_response, feedback_score)

        # 分析反馈并添加到学习队列
        is_meme, meme_info = self.cultural.detect_meme(user_input)

        if is_meme:
            # 文化学习反馈
            self.continuous_learning.add_learning_item({
                "type": "cultural",
                "text": user_input,
                "user_response": ai_response,
                "was_meme": True,
                "user_feedback": feedback_score
            })
        else:
            # 语义学习反馈
            intent, confidence, canonical = self.semantic.get_intent(user_input)

            if "忆思的思考：" in ai_response:
                thought = ai_response.split("忆思的思考：")[1].split("\n")[0].strip()

                self.continuous_learning.add_learning_item({
                    "type": "semantic",
                    "original_phrase": user_input,
                    "interpreted_intent": thought,
                    "canonical_form": canonical,
                    "user_feedback": feedback_score
                })

    def shutdown(self):
        """关闭系统"""
        logger.info("正在关闭忆思自主学习系统...")
        self.continuous_learning.stop_learning_thread()
        logger.info("忆思自主学习系统已关闭")

# 初始化一些基本数据
def initialize_basic_data(model_path: str):
    """初始化基本数据"""
    logger.info("初始化基本语义和文化数据...")

    # 初始化语义理解
    semantic = SemanticUnderstanding(model_path)

    # 添加基本问候语
    greetings = [
        ("你好", "greeting", "你好"),
        ("你好呀", "greeting", "你好"),
        ("哈喽", "greeting", "你好"),
        ("Hi", "greeting", "你好"),
        ("Hello", "greeting", "你好"),
        ("早上好", "greeting", "你好"),
        ("下午好", "greeting", "你好"),
        ("晚上好", "greeting", "你好"),
    ]

    for phrase, intent, canonical in greetings:
        semantic.add_semantic_mapping(phrase, intent, canonical, 0.9)

    # 添加基本问题
    questions = [
        ("你叫什么名字", "identity_question", "你叫什么名字"),
        ("你是谁", "identity_question", "你是谁"),
        ("谁开发的你", "creator_question", "谁开发的你"),
        ("你叫什么，谁开发的呀", "identity_creator_question", "你叫什么，谁开发的呀"),
        ("今天几号", "date_question", "今天几号"),
        ("现在几点", "time_question", "现在几点"),
    ]

    for phrase, intent, canonical in questions:
        semantic.add_semantic_mapping(phrase, intent, canonical, 0.9)

    # 初始化文化理解
    cultural = CulturalUnderstanding(model_path)

    # 添加一些基本梗
    memes = [
        ("yyds", "永远的神", "网络流行语，表示'永远的神'的缩写", "确实很厉害，可以说是yyds", "internet_slang"),
        ("绝绝子", "太棒了", "网络流行语，表示'太棒了'的意思", "这确实很绝绝子", "internet_slang"),
        ("栓Q", "谢谢你", "网络流行语，'谢谢你'的趣味表达", "不客气，栓Q", "internet_slang"),
    ]

    for name, description, examples, response, context_type in memes:
        cultural.add_meme(name, description, examples, response, context_type)

    logger.info("基本数据初始化完成")

if __name__ == "__main__":
    # 示例用法
    model_path = "Qwen/Qwen1.5-1.8B-Chat"  # 替换为实际模型路径

    # 初始化基本数据
    initialize_basic_data(model_path)

    # 创建系统实例
    yisi = YiSiSelfLearning(model_path)

    try:
        # 测试对话
        test_inputs = [
            "你好呀",
            "你叫什么名字",
            "这个真的yyds",
            "今天天气怎么样",
            "栓Q，你帮大忙了"
        ]

        for user_input in test_inputs:
            print(f"用户: {user_input}")
            response = yisi.generate_response(user_input)
            print(f"忆思: {response}")

            # 模拟用户反馈
            feedback = 0.8  # 假设用户给出正面反馈
            yisi.provide_feedback(user_input, response, feedback)
            print(f"(用户反馈: {feedback})")

    finally:
        # 关闭系统
        yisi.shutdown()
