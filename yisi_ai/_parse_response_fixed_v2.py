    def _parse_response(self, response: str, intent: str = "") -> Tuple[str, str]:
        """
        修复后的解析逻辑：
        1. 清理响应文本
        2. 正确处理各种可能的响应格式
        3. 移除对话模拟格式
        4. 确保返回干净的回答文本
        """
        # 移除可能的错误前缀
        response = response.replace("用户的回答:", "").strip()

        # 初始化默认值
        thinking = ""
        answer = ""

        # 尝试分割思考和回答
        if "忆思的回答:" in response:
            parts = response.split("忆思的回答:", 1)
            thinking = parts[0].replace("忆思的思考:", "").strip()
            answer = parts[1].strip()
        elif "忆思的思考:" in response:
            # 只有思考没有回答的情况
            thinking = response.split("忆思的思考:", 1)[1].strip()
            answer = ""
        else:
            # 没有明确分割的情况
            lines = response.split("\n")
            if len(lines) >= 2:
                thinking = lines[0].strip()
                answer = "\n".join(lines[1:]).strip()
            else:
                thinking = ""
                answer = response.strip()

        # 清理回答中的对话模拟格式
        # 1. 处理"用户:"和"忆思:"格式
        if "用户:" in answer and "忆思:" in answer:
            # 找到第一个"忆思:"的位置
            first_yisi_index = answer.find("忆思:")
            if first_yisi_index != -1:
                # 提取"忆思:"之后的内容作为真实回答
                after_yisi = answer[first_yisi_index + len("忆思:"):].strip()
                if after_yisi:
                    # 检查是否还有"用户:"
                    next_user_index = after_yisi.find("用户:")
                    if next_user_index != -1:
                        answer = after_yisi[:next_user_index].strip()
                    else:
                        answer = after_yisi
                else:
                    # 如果"忆思:"后没有内容，尝试取"忆思:"之前的内容
                    answer = answer[:first_yisi_index].strip()

                    # 如果仍然为空，尝试取第一个"用户:"之前的内容
                    if not answer:
                        user_index = answer.find("用户:")
                        if user_index != -1:
                            answer = answer[:user_index].strip()

        # 2. 如果回答中只有"用户:"没有"忆思:"，只保留"用户:"之前的内容
        elif "用户:" in answer:
            user_index = answer.find("用户:")
            if user_index != -1:
                answer = answer[:user_index].strip()

        # 3. 移除其他可能的格式标记
        answer = answer.replace("忆思的答案:", "").strip()
        answer = answer.replace("忆思的回答:", "").strip()

        # 4. 移除方括号内容
        answer = answer.replace("[", "").replace("]", "")

        # 5. 如果回答为空，返回默认回答
        if not answer:
            answer = "我当然想你啦！"

        # 6. 确保回答简洁
        lines = answer.split("\n")
        if len(lines) > 1:
            answer = lines[0].strip()

        if len(answer) > 50:
            sentences = answer.split(".")
            if sentences:
                answer = sentences[0] + "."

        return thinking, answer
