
from flask import Flask, request, jsonify, Response
from flask_cors import CORS
import json
import os
import logging
import time
from yisi_ai.yisi_self_learning_integrated import YiSiSelfThinkingIntegrated
from yisi_ai.user_auth import UserAuth

# 配置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

app = Flask(__name__)
CORS(app)  # 启用CORS支持

# 初始化用户认证系统
auth = UserAuth()

# 初始化忆思系统
yisi = YiSiSelfThinkingIntegrated(
    model_path="C:/Users/19836/.cache/huggingface/hub/models--Qwen--Qwen1.5-1.8B-Chat/snapshots/e482ee3f73c375a627a16fdf66fd0c8279743ca6",
    lora_path="yisi_lora_long_term"
)

@app.route('/login', methods=['POST'])
def login():
    """用户登录接口"""
    data = request.json
    account = data.get('account', '')
    password = data.get('password', '')

    if auth.login(account, password):
        return jsonify({
            'status': 'success',
            'message': '登录成功',
            'is_father': auth.is_father_logged_in()
        })
    else:
        return jsonify({
            'status': 'error',
            'message': '登录失败'
        }), 401

@app.route('/logout', methods=['POST'])
def logout():
    """用户登出接口"""
    auth.logout()
    return jsonify({
        'status': 'success',
        'message': '已登出'
    })

@app.route('/chat', methods=['POST'])
def chat():
    try:
        # 获取请求数据
        data = request.json
        user_input = data.get('message', '')
        stream = data.get('stream', False)  # 新增参数，控制是否使用流式响应
        deep_thinking = data.get('deep_thinking', False)  # 新增参数，控制是否进行深度思考和网络搜索

        logger.info(f"收到用户请求: {user_input}, 流式响应: {stream}")

        if not user_input:
            logger.warning("用户输入为空")
            return jsonify({'error': '消息不能为空'}), 400

        # 获取用户身份信息
        user_info = {
            'is_father': auth.is_father_logged_in(),
            'is_logged_in': auth.is_logged_in()
        }

        # 如果是流式响应，立即返回一个生成器
        if stream:
            # 立即返回"思考中..."状态
            def generate():
                # 首先发送"思考中..."状态
                yield f"data: {json.dumps({'type': 'thinking_start', 'content': '思考中...'}, ensure_ascii=False)}\n\n"

                # 处理用户输入
                logger.info(f"开始处理用户输入...")

                # 处理用户输入获取完整响应
                try:
                    response_data = yisi.process_input(user_input, user_info=user_info)
                    logger.info(f"处理结果: {response_data}")
                except Exception as e:
                    logger.error(f"处理用户输入时出错: {e}")
                    # 返回错误响应
                    response_data = {
                        "response": "抱歉，我现在有些困惑，能再说一遍吗？",
                        "response_thought": "遇到了处理错误，需要恢复",
                        "thinking_process": {"user_intent": "error", "error": str(e)},
                        "self_reflection": {},
                        "emotional_state": {"dominant": "confused"},
                        "relationship_state": {"state": "stable"},
                        "self_cognition_update": {},
                        "is_complete_thought": False
                    }

                # 获取回答内容
                response = response_data.get('response', '')

                # 发送思考过程
                thinking = response_data.get('response_thought', '')
                if thinking:
                    # 清空"思考中..."状态
                    yield f"data: {json.dumps({'type': 'thinking_clear'}, ensure_ascii=False)}\n\n"
                    # 逐字符发送思考过程
                    for char in thinking:
                        yield f"data: {json.dumps({'type': 'thinking_char', 'content': char}, ensure_ascii=False)}\n\n"
                        time.sleep(0.03)  # 思考过程稍快一些
                else:
                    # 如果没有思考过程，清空"思考中..."状态
                    yield f"data: {json.dumps({'type': 'thinking_clear'}, ensure_ascii=False)}\n\n"

                # 发送回答
                yield f"data: {json.dumps({'type': 'response_start'}, ensure_ascii=False)}\n\n"
                for char in response:
                    yield f"data: {json.dumps({'type': 'response_char', 'content': char}, ensure_ascii=False)}\n\n"
                    time.sleep(0.05)  # 回答稍慢一些，模拟思考
                yield f"data: {json.dumps({'type': 'response_end'}, ensure_ascii=False)}\n\n"

                # 发送意图信息
                intent = response_data.get('thinking_process', {}).get('user_intent', '')
                yield f"data: {json.dumps({'type': 'intent', 'content': intent}, ensure_ascii=False)}\n\n"

                # 发送深度思考模式信息
                yield f"data: {json.dumps({'type': 'deep_thinking', 'content': deep_thinking}, ensure_ascii=False)}\n\n"

                # 如果有实时信息，发送实时信息
                realtime_info = response_data.get('realtime_info')
                if realtime_info:
                    yield f"data: {json.dumps({'type': 'realtime_info', 'content': realtime_info}, ensure_ascii=False)}\n\n"

                yield f"data: {json.dumps({'type': 'done'}, ensure_ascii=False)}\n\n"

            return Response(generate(), mimetype='text/event-stream')

        # 非流式响应，处理用户输入
        logger.info(f"开始处理用户输入...")
        try:
            response_data = yisi.process_input(user_input, user_info=user_info)
            logger.info(f"处理结果: {response_data}")
        except Exception as e:
            logger.error(f"处理用户输入时出错: {e}")
            # 返回错误响应
            response_data = {
                "response": "抱歉，我现在有些困惑，能再说一遍吗？",
                "response_thought": "遇到了处理错误，需要恢复",
                "thinking_process": {"user_intent": "error", "error": str(e)},
                "self_reflection": {},
                "emotional_state": {"dominant": "confused"},
                "relationship_state": {"state": "stable"},
                "self_cognition_update": {},
                "is_complete_thought": False
            }

        # 非流式响应，返回完整结果
        result = {
            'success': True,
            'thinking': response_data.get('response_thought', ''),
            'response': response_data.get('response', ''),
            'intent': response_data.get('thinking_process', {}).get('user_intent', ''),
            'deep_thinking': deep_thinking,
            'realtime_info': response_data.get('realtime_info', None)
        }
        logger.info(f"返回给前端的响应: {result}")
        return jsonify(result)
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/feedback', methods=['POST'])
def feedback():
    try:
        # 获取请求数据
        data = request.json
        score = data.get('score', 0)
        conversation_id = data.get('conversation_id', 0)

        # 处理反馈
        # 获取最近的对话记录
        recent_history = yisi.conversation_history[-1] if yisi.conversation_history else None
        if recent_history:
            user_input = recent_history.get("user_input", "")
            response = recent_history.get("response", "")
            yisi.learn_from_feedback(user_input, response, score)

        # 返回响应
        return jsonify({
            'success': True,
            'message': '反馈已收到'
        })
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500

@app.route('/update', methods=['POST'])
def update():
    try:
        # 更新知识库
        yisi.update_knowledge()

        # 返回响应
        return jsonify({
            'success': True,
            'message': '知识库已更新'
        })
    except Exception as e:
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
