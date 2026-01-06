# 忆思AI项目结构说明

## 核心文件

### 主要启动文件
- `main.py` - 忆思AI的主程序入口，启动交互式控制台界面
- `start_api_new.py` - 启动最新版API服务的脚本，用于Web交互

### API文件
- `yisi_api_new.py` - 最新版API实现，提供Web服务接口，包括登录、聊天、反馈等功能

### 核心AI系统
- `yisi_ai/yisi_self_learning_integrated.py` - 忆思自主学习整合系统的核心实现，处理用户输入并生成响应
- `yisi_ai/web_search.py` - 网络搜索工具，用于获取实时信息（如天气、新闻等）
- `yisi_ai/user_auth.py` - 用户认证系统，处理登录和权限管理
- `yisi_ai/yisi_local_model_loader.py` - 本地模型加载器，用于加载AI模型

### AI子系统
- `yisi_ai/ai_self_learning_system.py` - 自学习系统，包含语义理解和文化理解模块
- `yisi_ai/enhanced_knowledge_base.py` - 增强知识库，管理AI的知识和记忆
- `yisi_ai/data_preprocessor.py` - 数据预处理器，处理输入和输出数据
- `yisi_ai/fast_learning_strategies.py` - 快速学习策略，实现AI的快速学习能力

### 交互系统
- `yisi_ai/interaction/interaction_controller.py` - 交互控制器，管理用户与AI的交互流程
- `yisi_ai/interaction/input_processor.py` - 输入处理器，处理用户输入
- `yisi_ai/interaction/output_formatter.py` - 输出格式化器，格式化AI的响应

### 配置和数据
- `yisi_ai/config/keywords.json` - 关键词配置，定义各种类别的关键词
- `yisi_ai/config/basic_data.json` - 基础数据配置
- `conversations.json` - 对话历史记录
- `requirements.txt` - 项目依赖包列表

### 训练相关
- `simple_train.py` - 简单训练脚本，用于基础模型训练
- `train_basic.py` - 基础训练脚本
- `train_yisi_local.py` - 本地训练脚本，使用本地数据训练模型

### 模型存储
- `yisi_lora_thinking/` - LoRA适配器模型存储目录，包含训练好的适配器
- `models/` - 基础模型存储目录

## 可删除的文件

### 重复或过时的API文件
- `start_api.py` - 旧版API启动脚本
- `start_api_debug.py` - 调试版API启动脚本
- `yisi_api.py` - 旧版API实现

### 重复或过时的运行脚本
- `run_yisi.py` - 旧版运行脚本
- `run_yisi_fixed.py` - 修复版运行脚本
- `run_yisi_local.py` - 本地版运行脚本
- `run_yisi_offline.py` - 离线版运行脚本
- `run_yisi_self_learning.py` - 自学习版运行脚本

### 测试文件
- `test_enhanced_knowledge_base.py` - 增强知识库测试
- `test_improvements.py` - 改进测试
- `test_learning_fix.py` - 学习修复测试
- `test_yisi_system.py` - 系统测试

### 过时的训练脚本
- `train_direct.py` - 直接训练脚本
- `train_native.py` - 原生训练脚本
- `train_simple.py` - 简单训练脚本
- `train_yisi.py` - 忆思训练脚本
- `train_yisi_advanced.py` - 高级训练脚本
- `train_yisi_lora.py` - LoRA训练脚本

### 其他过时文件
- `temp_generate_by_model.py` - 临时模型生成脚本
- `download_model.py` - 模型下载脚本
- `ai_knowledge.json` - 空的知识文件
- `ai_learn_dict.json` - 学习字典文件
- `adaptive_conversation_model.json` - 自适应对话模型文件

### 空目录
- `yisi_trained/` - 空的训练模型目录
- `yisi_trained_basic/` - 空的基础训练模型目录
- `yisi_trained_simple/` - 空的简单训练模型目录
- `yisi_ai/cognitive/identity/` - 空的身份认知目录
- `yisi_ai/cognitive/thinking/` - 空的思考认知目录
- `yisi_ai/cognitive/understanding/` - 空的理解认知目录

## 项目架构

忆思AI项目是一个基于大语言模型的智能对话系统，具有以下特点：

1. **自主学习能力** - 通过与用户交互不断学习和改进
2. **实时信息获取** - 能够获取并处理实时信息（如天气、新闻等）
3. **深度思考模式** - 提供更详细、更深入的分析和回答
4. **用户认证系统** - 支持用户登录和权限管理
5. **Web API接口** - 提供RESTful API供前端调用
6. **本地化部署** - 支持本地模型部署和离线运行

核心流程：
1. 用户输入通过API或控制台界面提交
2. 系统分析用户意图和上下文
3. 如需要，获取实时信息
4. 根据深度思考模式参数生成详细程度不同的回答
5. 返回响应并记录对话历史
