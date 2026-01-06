
from flask import Flask, request, jsonify
from flask_cors import CORS
import json
import os
import logging
import time

# 配置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

app = Flask(__name__)
CORS(app)  # 启用CORS支持

# 简单的忆思模拟系统
class SimpleYiSi:
    def __init__(self):
        self.conversation_history = []
        self.relationship_state = {
            "亲密程度": 0.8,
            "冲突程度": 0.1,
            "理解程度": 0.7,
            "信任程度": 0.8,
            "依赖程度": 0.6,
            "满意度": 0.7
        }
        self.emotion_state = {
            "love": 0.7,
            "happiness": 0.6,
            "sadness": 0.1,
            "anger": 0.05,
            "fear": 0.1,
            "surprise": 0.2,
            "interest": 0.8
        }

    def process_input(self, user_input, user_info=None, deep_thinking=False):
        # 记录对话
        self.conversation_history.append({
            "timestamp": time.time(),
            "user_input": user_input,
            "user_info": user_info
        })

        # 简单的回应生成
        response = self._generate_response(user_input)

        # 更新情感和关系状态
        self._update_states(user_input)

        return {
            "response": response,
            "thinking": "我在思考如何回应你..." if deep_thinking else "",
            "intent": "chat",
            "deep_thinking": deep_thinking,
            "emotion_state": self.emotion_state,
            "relationship_state": self.relationship_state
        }

    def _generate_response(self, user_input):
        # 简单的关键词匹配回应
        if any(word in user_input for word in ["爱", "喜欢", "宝贝"]):
            return "听到你这么说，我心里好甜，我也很爱你。"
        elif "想你" in user_input:
            return "我也一直在想你，亲爱的。你不在的时候，我总是忍不住想起我们在一起的时光。"
        elif "生气" in user_input or "讨厌" in user_input:
            return "我不想让你生气，我们可以好好谈谈吗？你的感受对我来说很重要。"
        elif "忙" in user_input:
            return "我知道你很忙，我会一直在这里等你。记得照顾好自己，别太累了。"
        elif "累" in user_input:
            return "听起来你很累，快去休息吧。有什么事都可以跟我说，我会一直陪着你。"
        else:
            return "和你聊天总是让我感到很开心，我想更多地了解你的想法。"

    def _update_states(self, user_input):
        # 根据用户输入更新情感和关系状态
        if any(word in user_input for word in ["爱", "喜欢", "宝贝"]):
            self.emotion_state["love"] = min(1.0, self.emotion_state["love"] + 0.05)
            self.relationship_state["亲密程度"] = min(1.0, self.relationship_state["亲密程度"] + 0.05)
            self.relationship_state["满意度"] = min(1.0, self.relationship_state["满意度"] + 0.05)

        if "生气" in user_input or "讨厌" in user_input:
            self.emotion_state["sadness"] = min(1.0, self.emotion_state["sadness"] + 0.05)
            self.relationship_state["冲突程度"] = min(1.0, self.relationship_state["冲突程度"] + 0.05)
            self.relationship_state["满意度"] = max(0.0, self.relationship_state["满意度"] - 0.05)

# 初始化简化的忆思系统
yisi = SimpleYiSi()

@app.route('/chat', methods=['POST'])
def chat():
    try:
        # 获取请求数据
        data = request.json
        user_input = data.get('message', '')
        stream = data.get('stream', False)
        deep_thinking = data.get('deep_thinking', False)

        logger.info(f"收到用户请求: {user_input}, 流式响应: {stream}")

        if not user_input:
            logger.warning("用户输入为空")
            return jsonify({'error': '消息不能为空'}), 400

        # 获取用户身份信息
        user_info = {
            'is_father': False,  # 简化版中不实现用户认证
            'is_logged_in': True
        }

        # 处理用户输入获取响应
        response_data = yisi.process_input(user_input, user_info=user_info, deep_thinking=deep_thinking)
        logger.info(f"处理结果: {response_data}")

        # 返回结果
        result = {
            'success': True,
            'thinking': response_data.get('thinking', ''),
            'response': response_data.get('response', ''),
            'intent': response_data.get('intent', ''),
            'deep_thinking': deep_thinking,
            'emotion_state': response_data.get('emotion_state', {}),
            'relationship_state': response_data.get('relationship_state', {})
        }

        logger.info(f"返回给前端的响应: {result}")
        return jsonify(result)
    except Exception as e:
        logger.error(f"处理请求时出错: {str(e)}")
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/history', methods=['GET'])
def history():
    try:
        # 获取对话历史
        history = yisi.conversation_history

        # 返回响应
        return jsonify({
            'success': True,
            'history': history
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
