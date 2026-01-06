import json
import os
import random

class SelfGrowAI:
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
        # 完全匹配
        if user_input in self.knowledge:
            return self.knowledge[user_input]
        # 包含匹配
        for k in self.knowledge:
            if k in user_input or user_input in k:
                return self.knowledge[k]
        return None

    def auto_generate(self, user_input):
        # 简单归纳：随机拼接已知回答或模板
        if not self.knowledge:
            return "我还在学习中，请多和我交流！"
        # 随机选取部分已知回答
        samples = random.sample(list(self.knowledge.values()), min(3, len(self.knowledge)))
        # 拼接生成新回答
        response = " | ".join(samples)
        # 加入简单模板
        return f"你问的是：{user_input}。我的一些想法：{response}"

    def learn(self, user_input, ai_response):
        self.knowledge[user_input] = ai_response
        self._save_knowledge()

    def chat(self):
        print("=== 忆思AI 自主成长对话（自动归纳生成） ===")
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
            # 自动归纳生成回答
            ai_reply = self.auto_generate(user_input)
            print("AI:", ai_reply)
            feedback = input("你满意这个回答吗？(y/n): ").strip().lower()
            if feedback == "y":
                self.learn(user_input, ai_reply)
                print("[学习] 已记住自动生成的回答！")
            else:
                print("你可以输入更好的答案，AI会记住：")
                ai_response = input("你希望AI怎么回答: ").strip()
                self.learn(user_input, ai_response)
                print("[学习] 已记住你的新答案！")

if __name__ == "__main__":
    ai = SelfGrowAI()
    ai.chat()
