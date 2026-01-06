# YiSi

忆思AI 是一个实验性的对话式 AI 框架，包含交互层、认知层和记忆层等组件，用于探索意图识别、情感分析与自定义回答生成。

## 环境准备

```bash
pip install -r requirements.txt
```

## 运行方式

- 控制台交互体验：
	```bash
	python main.py
	```
- 仅运行包内入口（例如用于集成测试）：
	```bash
	python -m yisi_ai.main
	```

## 模块概览

- `yisi_ai/interaction`：封装输入预处理、输出格式化和控制台界面。
- `yisi_ai/cognitive`：包含意图、情感、回答生成、决策等认知组件。
- `yisi_ai/memory`：提供最小化的上下文与对话历史管理。
- `yisi_ai/storage`：负责配置与知识库文件的读写。

项目仍在快速演进中，当前实现侧重于搭建可运行骨架，后续可逐步替换为更复杂的模型与数据源。