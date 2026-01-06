#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
忆思AI - 交互控制模块
控制用户交互流程
"""

from __future__ import annotations

import os
from typing import Optional

from yisi_ai.ai_self_learning_transformers_improved_fixed import SelfLearningAI
from yisi_ai.cognitive.thinking.decision import DecisionMaker
from yisi_ai.cognitive.understanding.emotion import EmotionAnalyzer
from yisi_ai.cognitive.understanding.intent import IntentAnalyzer
from yisi_ai.interaction.input_processor import InputProcessor, ProcessedInput
from yisi_ai.interaction.output_formatter import OutputFormatter
from yisi_ai.memory.conversation_history import ConversationHistory
from yisi_ai.memory.memory_manager import MemoryManager
from yisi_ai.storage.file_manager import FileManager


class InteractionController:
    """命令行交互控制器。"""

    def __init__(self) -> None:
        self.input_processor = InputProcessor()
        self.output_formatter = OutputFormatter()
        self.intent_analyzer = IntentAnalyzer()
        self.emotion_analyzer = EmotionAnalyzer()
        self.decision_maker = DecisionMaker()
        self.conversation_history = ConversationHistory()
        self.memory_manager = MemoryManager()
        self.file_manager = FileManager()
        self.config: dict = {}

        # 统一接入大模型版忆思（Qwen + LoRA）
        self.ai = SelfLearningAI()

        self._load_config()
        self._initialize_session()

    def _load_config(self) -> None:
        config_path = os.path.join("data", "config", "interaction.json")

        try:
            if os.path.exists(config_path):
                self.config = self.file_manager.read_json(config_path)
                return

            self.config = {
                "max_conversation_length": 50,
                "greeting_messages": [
                    "你好！我是忆思AI，很高兴认识你。",
                    "嗨！我是忆思AI，有什么我可以帮助你的吗？",
                    "你好呀！我是忆思AI，今天过得怎么样？",
                ],
                "farewell_messages": [
                    "再见！期待下次聊天。",
                    "拜拜！祝你有美好的一天。",
                    "再见！如果需要帮助，随时找我。",
                ],
            }

            os.makedirs(os.path.dirname(config_path), exist_ok=True)
            self.file_manager.write_json(config_path, self.config)
        except Exception as exc:  # noqa: BLE001
            print(f"加载交互配置失败: {exc}")
            self.config = {}

    def _initialize_session(self) -> None:
        self.memory_manager.update_context(
            user_input="",
            ai_response="",
            intent="greeting",
            emotion="neutral",
        )

        greeting = self.config.get("greeting_messages", ["你好！"])[0]
        self.output_formatter.display(greeting)
        self.conversation_history.add_exchange(
            user_input="",
            ai_response=greeting,
            intent="greeting",
            emotion="neutral",
            context=self.memory_manager.get_context(),
        )

    def process_input(self, user_input: str) -> Optional[bool]:
        if not user_input:
            return None

        processed_input: ProcessedInput = self.input_processor.process(user_input)
        intent_result = self.intent_analyzer.analyze(processed_input.normalized)
        emotion_result = self.emotion_analyzer.analyze(processed_input.normalized)
        context = self.memory_manager.get_context()

        # 让 SelfLearningAI 统一负责生成回答：
        # 1）先做基础词频/统计学习；
        # 2）利用已有 JSON 记忆构造上下文；
        # 3）把情感分析结果作为补充背景传给大模型。

        # 基础统计学习（不做规则判断）
        self.ai.analyze_intent_and_emotion(processed_input.normalized)

        # 记忆上下文：沿用 SelfLearningAI 中的相关记忆查找逻辑
        related = self.ai.find_relevant_memory(processed_input.normalized)
        context_parts: list[str] = []
        for _score, q, a in (related or [])[:3]:
            context_parts.append(f"用户曾问：{q}\nAI当时回答：{a}")

        # 情感信息仅作为内部参考，不直接控制规则
        detected_emotion = emotion_result.get("emotion")
        if detected_emotion and detected_emotion != "neutral":
            context_parts.append(
                f"系统感知到你当前可能带有『{detected_emotion}』情绪，这只是为了更好地理解语气，不会对你做评价。"
            )

        rich_context = "\n\n".join(context_parts) if context_parts else None

        response = self.ai.generate_by_model(
            user_input=processed_input.normalized,
            context=rich_context,
            use_thinking_template=True,
        )

        formatted_response = self.output_formatter.format_response(
            response,
            emotion=emotion_result["emotion"],
        )
        self.output_formatter.display(formatted_response)

        self.memory_manager.update_context(
            user_input=user_input,
            ai_response=response,
            intent=intent_result["intent"],
            emotion=emotion_result["emotion"],
            entities=processed_input.entities,
        )

        updated_context = self.memory_manager.get_context()
        self.conversation_history.add_exchange(
            user_input=user_input,
            ai_response=response,
            intent=intent_result["intent"],
            emotion=emotion_result["emotion"],
            context=updated_context,
        )

        if not self.decision_maker.should_continue_conversation(updated_context):
            farewell = self.config.get("farewell_messages", ["再见！"])[0]
            self.output_formatter.display(farewell)
            return False

        return True

    def run(self) -> None:
        print("忆思AI已启动，输入'退出'结束对话。")

        while True:
            try:
                user_input = input("你: ")

                if user_input.lower() in {"退出", "exit", "quit", "bye"}:
                    farewell = self.config.get("farewell_messages", ["再见！"])[0]
                    self.output_formatter.display(farewell)
                    break

                continue_conversation = self.process_input(user_input)
                if continue_conversation is False:
                    break

            except KeyboardInterrupt:
                farewell = self.config.get("farewell_messages", ["再见！"])[0]
                self.output_formatter.display(farewell)
                break
            except Exception as exc:  # noqa: BLE001
                print(f"处理输入时出错: {exc}")
                continue
