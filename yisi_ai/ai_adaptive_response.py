"""自适应回应生成器

根据对话类型和上下文生成更自然的回应。
"""

import os
import json
from typing import Dict, List, Any, Optional
import random

class AdaptiveResponseGenerator:
    """自适应回应生成器，根据对话类型和上下文生成更自然的回应"""

    def __init__(self, model_path="adaptive_response_model.json"):
        self.model_path = model_path
        self.response_templates = self._load_default_templates()
        self.context_memory = []
        self.load_model()

    def _load_default_templates(self) -> Dict[str, List[Dict[str, Any]]]:
        """加载默认回应模板"""
        return {
            "信息查询": [
                {
                    "template": "关于{topic}，{answer}",
                    "style": "直接、准确、简洁",
                    "thinking": "用户想了解{topic}，需要提供准确信息"
                },
                {
                    "template": "据我所知，{answer}",
                    "style": "客观、中立",
                    "thinking": "这是一个事实性问题，应该基于知识回答"
                }
            ],
            "请求帮助": [
                {
                    "template": "我很乐意帮你{action}。{suggestion}",
                    "style": "友善、耐心",
                    "thinking": "用户需要帮助，应该提供可行方案"
                },
                {
                    "template": "关于{problem}，你可以尝试{solution}。",
                    "style": "支持、鼓励",
                    "thinking": "用户遇到困难，需要给予具体建议"
                }
            ],
            "情感表达(积极)": [
                {
                    "template": "{emotion}！{response}",
                    "style": "热情、积极",
                    "thinking": "用户表达积极情感，应该共鸣并回应"
                },
                {
                    "template": "我也觉得{feeling}！{comment}",
                    "style": "共鸣、互动",
                    "thinking": "分享积极情绪，增强连接感"
                }
            ],
            "情感表达(消极)": [
                {
                    "template": "听起来你{emotion}。{comfort}",
                    "style": "安慰、支持",
                    "thinking": "用户表达消极情感，需要给予安慰"
                },
                {
                    "template": "我理解你的{emotion}。{support}",
                    "style": "理解、鼓励",
                    "thinking": "用户需要情感支持，应该给予鼓励"
                }
            ],
            "情感表达(中性)": [
                {
                    "template": "我理解你的{feeling}。{response}",
                    "style": "平和、理解",
                    "thinking": "用户表达中性情感，应该平和回应"
                },
                {
                    "template": "关于{topic}，{opinion}",
                    "style": "客观、平衡",
                    "thinking": "用户分享观点，应该中立回应"
                }
            ],
            "问候": [
                {
                    "template": "{greeting}！{follow_up}",
                    "style": "友好、热情",
                    "thinking": "用户打招呼，应该热情回应"
                },
                {
                    "template": "{greeting}，{question}",
                    "style": "亲切、互动",
                    "thinking": "问候后可以适当互动"
                }
            ],
            "分享陈述": [
                {
                    "template": "关于{topic}，{reaction}。{question}",
                    "style": "感兴趣、参与",
                    "thinking": "用户分享观点，应该表现出兴趣"
                },
                {
                    "template": "我{opinion}。{follow_up}",
                    "style": "互动、交流",
                    "thinking": "用户分享想法，应该参与对话"
                }
            ],
            "闲聊": [
                {
                    "template": "{topic}？{comment}",
                    "style": "自然、轻松",
                    "thinking": "轻松闲聊，保持自然"
                },
                {
                    "template": "{reaction}。{continuation}",
                    "style": "随意、友好",
                    "thinking": "随意聊天，不需要太正式"
                }
            ]
        }

    def load_model(self):
        """加载已学习的回应模型"""
        if os.path.exists(self.model_path):
            try:
                with open(self.model_path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    learned_templates = data.get("response_templates", {})
                    # 合并学习到的模板和默认模板
                    for conv_type, templates in learned_templates.items():
                        if conv_type in self.response_templates:
                            self.response_templates[conv_type].extend(templates)
                        else:
                            self.response_templates[conv_type] = templates
                    print(f"[回应生成器] 已加载学习模型，包含 {len(learned_templates)} 种对话类型")
            except Exception as e:
                print(f"[警告] 加载回应模型失败: {e}")

    def save_model(self):
        """保存学习到的回应模型"""
        try:
            data = {"response_templates": self.response_templates}
            os.makedirs(os.path.dirname(self.model_path), exist_ok=True)
            with open(self.model_path, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            print(f"[回应生成器] 模型已保存到 {self.model_path}")
        except Exception as e:
            print(f"[警告] 保存回应模型失败: {e}")

    def generate_response(self, conversation_type: str, user_input: str, context: Optional[str] = None) -> Dict[str, Any]:
        """根据对话类型生成回应"""
        # 获取该类型的模板
        templates = self.response_templates.get(conversation_type, self.response_templates.get("闲聊", []))

        if not templates:
            # 如果没有找到模板，使用通用闲聊模板
            templates = self.response_templates.get("闲聊", [])

        # 随机选择一个模板（可以基于其他因素改进选择）
        template = random.choice(templates)

        # 提取模板中的变量
        variables = self._extract_template_variables(template["template"])

        # 基于用户输入和上下文填充变量
        filled_variables = self._fill_variables(conversation_type, user_input, variables, context)

        # 生成最终回应
        response = template["template"]
        for var, value in filled_variables.items():
            response = response.replace(f"{{{var}}}", value)

        # 记录上下文
        self.context_memory.append({
            "user_input": user_input,
            "conversation_type": conversation_type,
            "response": response,
            "template": template
        })

        # 保持上下文记忆窗口
        if len(self.context_memory) > 10:
            self.context_memory.pop(0)

        return {
            "response": response,
            "thinking": template.get("thinking", ""),
            "style": template.get("style", ""),
            "template_used": template
        }

    def _extract_template_variables(self, template: str) -> List[str]:
        """从模板中提取变量"""
        import re
        return re.findall(r"{(\w+)}", template)

    def _fill_variables(self, conversation_type: str, user_input: str, variables: List[str], context: Optional[str]) -> Dict[str, str]:
        """基于用户输入和上下文填充模板变量"""
        import re
        filled = {}

        # 基于对话类型和用户输入填充变量
        if conversation_type == "信息查询":
            # 提取问题主题
            topic_match = re.search(r"([^？?]+)[？?]", user_input)
            if topic_match:
                filled["topic"] = topic_match.group(1)
                filled["answer"] = "让我想想..."  # 实际应用中可以调用知识库或大模型

        elif conversation_type == "请求帮助":
            filled["action"] = "解决这个问题"
            filled["suggestion"] = "你可以尝试先分析问题的原因"
            filled["problem"] = "这个问题"
            filled["solution"] = "分步骤解决"

        elif "情感表达" in conversation_type:
            # 提取情感词
            emotion_words = ["开心", "高兴", "难过", "伤心", "生气", "愤怒", "郁闷", "讨厌"]
            for word in emotion_words:
                if word in user_input:
                    filled["emotion"] = f"很{word}"
                    filled["feeling"] = word
                    break

            if "积极" in conversation_type:
                filled["response"] = "我也为你感到高兴！"
                filled["comment"] = "继续保持这种好心情"
            elif "消极" in conversation_type:
                filled["comfort"] = "希望你能感觉好一些"
                filled["support"] = "如果需要，我随时在这里听你倾诉"
            else:  # 中性
                filled["response"] = "我理解你的感受"
                filled["opinion"] = "这是一个值得思考的观点"

        elif conversation_type == "问候":
            greetings = ["你好", "嗨", "哈喽", "早上好", "晚上好", "下午好"]
            for greeting in greetings:
                if greeting in user_input:
                    filled["greeting"] = greeting
                    break
            filled["follow_up"] = "今天过得怎么样？"
            filled["question"] = "有什么我可以帮助的吗？"

        elif conversation_type == "分享陈述":
            # 提取分享的主题
            sharing_indicators = ["我觉得", "我认为", "我想说", "告诉你"]
            for indicator in sharing_indicators:
                if indicator in user_input:
                    content = user_input.replace(indicator, "").strip()
                    filled["topic"] = content
                    break

            filled["reaction"] = "这很有趣"
            filled["question"] = "能多告诉我一些吗？"
            filled["opinion"] = "我理解你的观点"
            filled["follow_up"] = "这让我想到..."

        else:  # 闲聊或其他
            filled["topic"] = user_input[:10] + "..." if len(user_input) > 10 else user_input
            filled["comment"] = "这是个有趣的话题"
            filled["reaction"] = "我理解你的意思"
            filled["continuation"] = "我们可以继续聊聊这个"

        return filled

    def learn_from_feedback(self, user_input: str, ai_response: str, feedback: str, conversation_type: str):
        """从用户反馈中学习改进回应"""
        # 尝试从反馈中提取改进建议
        improvements = self._extract_improvements(feedback)

        if not improvements:
            print("[学习] 无法从反馈中提取改进建议")
            return

        # 创建新的回应模板
        new_template = {
            "template": ai_response,
            "style": improvements.get("style", "自然"),
            "thinking": improvements.get("thinking", "根据用户反馈改进"),
            "feedback": feedback,
            "timestamp": self._get_timestamp()
        }

        # 添加到对应对话类型的模板列表
        if conversation_type not in self.response_templates:
            self.response_templates[conversation_type] = []

        self.response_templates[conversation_type].append(new_template)

        # 保存学习模型
        self.save_model()
        print(f"[学习] 已为 {conversation_type} 类型添加新的回应模板")

    def _extract_improvements(self, feedback: str) -> Dict[str, str]:
        """从反馈中提取改进建议"""
        improvements = {}

        # 简单关键词匹配提取改进建议
        style_keywords = {
            "更热情": "热情",
            "更友好": "友好",
            "更自然": "自然",
            "更简洁": "简洁",
            "更详细": "详细",
            "更专业": "专业",
            "更随意": "随意",
            "更正式": "正式"
        }

        for keyword, style in style_keywords.items():
            if keyword in feedback:
                improvements["style"] = style

        thinking_keywords = {
            "应该理解": "更好地理解用户意图",
            "应该考虑": "更全面考虑问题",
            "应该分析": "更深入分析情况",
            "应该关注": "更关注用户情感"
        }

        for keyword, thinking in thinking_keywords.items():
            if keyword in feedback:
                improvements["thinking"] = thinking

        return improvements

    def _get_timestamp(self) -> str:
        """获取当前时间戳"""
        from datetime import datetime
        return datetime.now().strftime("%Y-%m-%d %H:%M:%S")
