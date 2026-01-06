import json
import os
import re
import time
import urllib.parse
import requests

class BaiduLearningAI:
    def __init__(self, knowledge_path="ai_knowledge.json"):
        self.knowledge_path = knowledge_path
        self.knowledge = {}
        self._load_knowledge()

    def _load_knowledge(self):
        if os.path.exists(self.knowledge_path):
            with open(self.knowledge_path, "r", encoding="utf-8") as f:
                self.knowledge = json.load(f)
        else:
            self.knowledge = {}

    def _save_knowledge(self):
        with open(self.knowledge_path, "w", encoding="utf-8") as f:
            json.dump(self.knowledge, f, ensure_ascii=False, indent=2)

    def find_best_match(self, user_input):
        if user_input in self.knowledge:
            return self.knowledge[user_input]
        for k in self.knowledge:
            if k in user_input or user_input in k:
                return self.knowledge[k]
        return None

    def baidu_search(self, query):
        url = f"https://www.baidu.com/s?wd={urllib.parse.quote(query)}"
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        }
        try:
            resp = requests.get(url, headers=headers, timeout=8)
            if resp.status_code == 200:
                html = resp.text
                # 简单提取百度摘要
                m = re.search(r'<div class="c-abstract">(.*?)</div>', html, re.S)
                if m:
                    summary = re.sub(r'<.*?>', '', m.group(1)).strip()
                    return summary
                # 若无摘要，取前100字纯文本
                text = re.sub(r'<.*?>', '', html)
                return text[:100]
            else:
                return "[百度搜索失败]"
        except Exception as e:
            return f"[百度异常]{e}"

    def learn(self, user_input, ai_response):
        self.knowledge[user_input] = ai_response
        self._save_knowledge()

    def chat(self):
        print("=== 忆思AI 百度自学对话 ===")
        print("输入 exit 退出\n")
        while True:
            user_input = input("你: ").strip()
            if user_input.lower() in ("exit", "quit"):
                print("[结束] 本次对话已保存到知识库。")
                break
            best = self.find_best_match(user_input)
            if best:
                print("AI:", best)
                continue
            print("[AI] 正在百度学习...")
            ai_reply = self.baidu_search(user_input)
            print("AI:", ai_reply)
            feedback = input("你满意这个回答吗？(y/n): ").strip().lower()
            if feedback == "y":
                self.learn(user_input, ai_reply)
                print("[学习] 已记住百度学习的回答！")
            else:
                print("你可以输入更好的答案，AI会记住：")
                ai_response = input("你希望AI怎么回答: ").strip()
                self.learn(user_input, ai_response)
                print("[学习] 已记住你的新答案！")
            time.sleep(1)

if __name__ == "__main__":
    ai = BaiduLearningAI()
    ai.chat()
