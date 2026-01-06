"""增强知识库系统

改进对话类型识别、知识检索和关键词提取。
"""

import os
import json
import re
from datetime import datetime
from typing import Dict, List, Any, Tuple, Optional, Set
import jieba
import jieba.posseg as pseg
from collections import defaultdict, Counter

class EnhancedKnowledgeBase:
    """增强知识库系统"""

    def __init__(self):
        # 初始化jieba分词
        jieba.initialize()

        # 知识库
        self.knowledge_base = {}
        self.conversation_examples = {}
        self.conversation_history = []

        # 同义词词典
        self.synonym_dict = self._init_synonym_dict()

        # 对话类型关键词优先级
        self.conversation_type_keywords = self._init_conversation_type_keywords()

        # 停用词列表
        self.stopwords = self._init_stopwords()

        # 加载已有知识
        self.load_knowledge()

    def _init_synonym_dict(self) -> Dict[str, List[str]]:
        """初始化同义词词典"""
        return {
            "问候": ["你好", "嗨", "哈喽", "早上好", "晚上好", "下午好", "再见", "拜拜"],
            "开心": ["开心", "高兴", "快乐", "兴奋", "愉快", "喜悦"],
            "难过": ["难过", "伤心", "难过", "沮丧", "失落", "忧伤", "痛苦"],
            "生气": ["生气", "愤怒", "恼火", "气愤", "恼怒", "火大"],
            "帮助": ["帮助", "协助", "支援", "援助", "帮忙", "解决"],
            "问题": ["问题", "难题", "困扰", "麻烦", "困难"],
            "天气": ["天气", "气候", "气温", "晴天", "雨天", "阴天"],
            "想法": ["想法", "主意", "观点", "看法", "意见", "思路"],
            "夸奖": ["夸奖", "赞美", "表扬", "称赞", "肯定", "赞"]
        }

    def _init_conversation_type_keywords(self) -> List[Tuple[str, List[str], int]]:
        """初始化对话类型关键词，按优先级排序"""
        return [
            # (类型, 关键词列表, 优先级)
            ("问候", ["你好", "嗨", "哈喽", "早上好", "晚上好", "下午好", "再见", "拜拜"], 1),
            ("信息查询", ["什么", "谁", "哪里", "为什么", "怎么", "如何", "吗", "呢", "？", "几", "多少", "何时"], 2),
            ("请求帮助", ["帮我", "能否", "可以", "能不能", "可否", "请"], 3),
            ("情感表达(消极)", ["难过", "伤心", "生气", "愤怒", "郁闷", "讨厌", "恨", "糟糕", "差", "失败", "失望"], 4),
            ("情感表达(积极)", ["开心", "高兴", "快乐", "兴奋", "喜欢", "爱", "棒", "好", "赞", "优秀", "完美"], 5),
            ("分享陈述", ["我觉得", "我认为", "我想说", "告诉你", "分享", "我最近", "今天", "昨天"], 6),
            ("闲聊", [], 7)  # 默认类型
        ]

    def _init_stopwords(self) -> Set[str]:
        """初始化停用词列表"""
        return {
            "的", "了", "在", "是", "我", "有", "和", "就", "不", "人", "都", "一", "一个", "上", "也", "很", "到", "说", "要", "去", "你", "会", "着", "没有", "看", "好", "自己", "这", "那", "里", "就是", "还", "把", "比", "或者", "什么", "可以", "怎么", "这样", "那样", "如果", "因为", "所以", "但是", "然后", "而且", "不过", "虽然", "尽管", "无论", "不管", "只要", "只有", "除了", "除非", "即使", "哪怕", "无论", "不管", "虽然", "尽管", "即使", "哪怕", "无论", "不管", "虽然", "尽管", "即使", "哪怕"
        }

    def load_knowledge(self):
        """加载知识库"""
        # 加载知识库
        kb_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "knowledge_base.json")
        if os.path.exists(kb_path):
            with open(kb_path, 'r', encoding='utf-8') as f:
                self.knowledge_base = json.load(f)
            print(f"[知识库] 已加载知识库，包含 {len(self.knowledge_base)} 条记录")

        # 加载对话示例
        examples_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "conversation_examples.json")
        if os.path.exists(examples_path):
            with open(examples_path, 'r', encoding='utf-8') as f:
                self.conversation_examples = json.load(f)
            print(f"[知识库] 已加载对话示例，包含 {sum(len(v) for v in self.conversation_examples.values())} 个示例")

        # 加载对话历史
        history_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "conversation_history.json")
        if os.path.exists(history_path):
            with open(history_path, 'r', encoding='utf-8') as f:
                self.conversation_history = json.load(f)
            print(f"[知识库] 已加载对话历史，包含 {len(self.conversation_history)} 条记录")

    def save_knowledge(self):
        """保存知识库"""
        # 确保目录存在
        data_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")
        os.makedirs(data_dir, exist_ok=True)

        # 保存知识库
        kb_path = os.path.join(data_dir, "knowledge_base.json")
        with open(kb_path, 'w', encoding='utf-8') as f:
            json.dump(self.knowledge_base, f, ensure_ascii=False, indent=2)
        print(f"[知识库] 已保存知识库: {kb_path}")

        # 保存对话示例
        examples_path = os.path.join(data_dir, "conversation_examples.json")
        with open(examples_path, 'w', encoding='utf-8') as f:
            json.dump(self.conversation_examples, f, ensure_ascii=False, indent=2)
        print(f"[知识库] 已保存对话示例: {examples_path}")

        # 保存对话历史
        history_path = os.path.join(data_dir, "conversation_history.json")
        with open(history_path, 'w', encoding='utf-8') as f:
            json.dump(self.conversation_history, f, ensure_ascii=False, indent=2)
        print(f"[知识库] 已保存对话历史: {history_path}")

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
        if len(self.conversation_history) % 5 == 0:
            self.save_knowledge()

        print(f"[知识库] 已从对话学习: {conversation_type}")

    def _analyze_conversation_type(self, user_input: str) -> str:
        """分析对话类型，按优先级匹配"""
        # 按优先级检查各种对话类型
        for conv_type, keywords, priority in self.conversation_type_keywords:
            # 检查是否匹配该类型的关键词
            if keywords and any(keyword in user_input for keyword in keywords):
                return conv_type

        # 如果没有匹配任何类型，返回默认类型"闲聊"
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
        """提取关键词，使用jieba分词和词性标注"""
        # 使用jieba分词和词性标注
        words = pseg.cut(text)

        # 提取名词、动词和形容词作为关键词
        keywords = []
        for word, flag in words:
            # 过滤停用词和短词
            if len(word) >= 2 and word not in self.stopwords:
                # 优先选择名词、动词和形容词
                if flag.startswith('n') or flag.startswith('v') or flag.startswith('a'):
                    keywords.append(word)

        # 如果没有提取到关键词，使用简单方法
        if not keywords:
            # 提取名词短语
            noun_phrases = re.findall(r'([\u4e00-\u9fa5]+(?:的[\u4e00-\u9fa5]+)*)', text)
            keywords.extend(noun_phrases)

            # 提取关键词
            words = re.findall(r'([\u4e00-\u9fa5]{2,})', text)
            keywords.extend(words)

            # 去重并过滤短词
            keywords = list(set([k for k in keywords if len(k) >= 2]))

        # 限制关键词数量
        return keywords[:5]

    def search_knowledge(self, query: str) -> Optional[str]:
        """搜索知识库，支持同义词扩展和部分匹配"""
        # 提取查询关键词
        query_keywords = self._extract_keywords(query)
        print(f"[搜索] 查询关键词: {query_keywords}")

        # 扩展同义词
        expanded_keywords = set(query_keywords)
        for keyword in query_keywords:
            for category, synonyms in self.synonym_dict.items():
                if keyword in synonyms:
                    expanded_keywords.update(synonyms)
        print(f"[搜索] 扩展关键词: {expanded_keywords}")

        # 搜索匹配的知识
        matches = []
        for keyword in expanded_keywords:
            # 精确匹配
            if keyword in self.knowledge_base:
                examples = self.knowledge_base[keyword]["examples"]
                if examples:
                    # 选择最新示例
                    latest_example = max(examples, key=lambda x: x["timestamp"])
                    matches.append((latest_example["ai_response"], 1.0))
                    print(f"[搜索] 精确匹配: {keyword} -> {latest_example['ai_response']}")
                    continue

            # 部分匹配
            for kb_keyword in self.knowledge_base:
                if keyword in kb_keyword or kb_keyword in keyword:
                    examples = self.knowledge_base[kb_keyword]["examples"]
                    if examples:
                        # 选择最新示例
                        latest_example = max(examples, key=lambda x: x["timestamp"])
                        # 计算匹配度
                        match_score = min(len(keyword), len(kb_keyword)) / max(len(keyword), len(kb_keyword))
                        matches.append((latest_example["ai_response"], match_score))
                        print(f"[搜索] 部分匹配: {keyword} -> {kb_keyword} (得分: {match_score:.2f})")

        if matches:
            # 按匹配度排序，返回最佳匹配
            matches.sort(key=lambda x: x[1], reverse=True)
            best_match = matches[0][0]
            print(f"[搜索] 最佳匹配: {best_match}")
            return best_match

        print("[搜索] 没有找到匹配项")
        return None  # 没有找到匹配项

    def get_knowledge_stats(self) -> Dict[str, Any]:
        """获取知识库统计信息"""
        stats = {
            "total_keywords": len(self.knowledge_base),
            "total_conversations": len(self.conversation_history),
            "conversation_types": {}
        }

        # 统计各对话类型的数量
        for conv_type, examples in self.conversation_examples.items():
            stats["conversation_types"][conv_type] = len(examples)

        # 统计关键词的对话类型分布
        type_distribution = defaultdict(int)
        for keyword, data in self.knowledge_base.items():
            for conv_type, count in data["conversation_types"].items():
                type_distribution[conv_type] += count

        stats["keyword_type_distribution"] = dict(type_distribution)

        return stats
