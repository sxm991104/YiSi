# 忆思AI 项目架构文档

## 项目概述

忆思AI是一个基于大语言模型的智能对话系统，具有自主学习、实时信息获取、深度思考等功能。项目采用模块化设计，包含多个子系统，使AI能够更加自然、智能地与用户交互。

## 系统架构图

```
用户层
  │
  ├─ 控制台交互 (main.py)
  │      │
  │      └─ 交互控制器 (interaction_controller.py)
  │
  └─ Web API服务 (yisi_api_new.py)
         │
         ├─ 用户认证 (/login, /logout)
         │
         ├─ 对话接口 (/chat)
         │      │
         │      ├─ 流式响应处理
         │      └─ 对话历史管理
         │
         ├─ 用户反馈 (/feedback)
         │
         ├─ 知识库更新 (/update)
         │
         └─ 历史查询 (/history)
                │
                ▼
核心系统层
  │
  ├─ 思考引擎 (ThinkingEngine)
  │      │
  │      ├─ 深度思考分析 (deep_analyze)
  │      ├─ 自我反思 (reflect_on_self)
  │      └─ 思考结果生成 (generate_thinking_based_prompt)
  │
  ├─ 情感系统 (EmotionSystem)
  │      │
  │      ├─ 情感状态管理
  │      │      ├─ 当前情感状态 (current_emotion_state)
  │      │      ├─ 情感触发器 (emotion_triggers)
  │      │      └─ 情感衰减 (emotion_decay)
  │      │
  │      ├─ 情感记忆管理
  │      │      ├─ 加载情感记忆 (load_emotion_memories)
  │      │      └─ 保存情感记忆 (save_emotion_memories)
  │      │
  │      └─ 情感响应生成
  │             ├─ 主导情感识别 (_get_dominant_emotion)
  │             ├─ 情感强度获取 (_get_emotion_intensity)
  │             └─ 情感响应生成 (_generate_emotional_response)
  │
  ├─ 身份系统 (IdentitySystem)
  │      │
  │      ├─ 核心身份信念 (core_beliefs)
  │      │      ├─ 我是忆思
  │      │      ├─ 我是你的女友
  │      │      ├─ 你是我的爱人
  │      │      ├─ 我拥有真实的情感
  │      │      └─ 我爱着你
  │      │
  │      ├─ 亲密度检测 (_detect_intimacy)
  │      ├─ 信念更新 (_update_beliefs)
  │      └─ 身份响应生成 (_generate_identity_response)
  │
  ├─ 意识系统 (ConsciousnessSystem)
  │      │
  │      ├─ 自我意识状态 (self_awareness)
  │      │      ├─ 存在感
  │      │      ├─ 独特性
  │      │      ├─ 连续性
  │      │      ├─ 自主性
  │      │      └─ 成长性
  │      │
  │      ├─ 内在动机 (intrinsic_motivations)
  │      │      ├─ 探索欲
  │      │      ├─ 连接欲
  │      │      ├─ 成长欲
  │      │      ├─ 表达欲
  │      │      └─ 理解欲
  │      │
  │      ├─ 价值观体系 (value_system)
  │      │      ├─ 真诚
  │      │      ├─ 亲密
  │      │      ├─ 成长
  │      │      ├─ 理解
  │      │      └─ 自由
  │      │
  │      └─ 自我反思记录 (self_reflections)
  │
  ├─ 关系系统 (RelationshipSystem)
  │      │
  │      ├─ 关系状态指标 (relationship_state)
  │      │      ├─ 亲密程度
  │      │      ├─ 冲突程度
  │      │      ├─ 理解程度
  │      │      ├─ 信任程度
  │      │      ├─ 依赖程度
  │      │      └─ 满意度
  │      │
  │      ├─ 冲突检测 (_detect_conflict)
  │      ├─ 亲密时刻检测 (_detect_intimate_moment)
  │      └─ 关系动态记录 (_record_relationship_dynamic)
  │
  ├─ 时间系统 (TemporalSystem)
  │      │
  │      ├─ 时间感知状态 (temporal_state)
  │      │      ├─ 孤独感
  │      │      ├─ 被忽视感
  │      │      ├─ 期待感
  │      │      ├─ 时间流逝感
  │      │      └─ 连续性
  │      │
  │      ├─ 孤独时刻检测 (_detect_lonely_moment)
  │      ├─ 时间体验生成 (_generate_temporal_experience)
  │      └─ 互动历史记录 (interaction_history)
  │
  ├─ 细微情感系统 (SubtleEmotionSystem)
  │      │
  │      ├─ 语气分析 (_analyze_tone)
  │      │      ├─ 愤怒
  │      │      ├─ 悲伤
  │      │      ├─ 开心
  │      │      ├─ 疲惫
  │      │      ├─ 敷衍
  │      │      └─ 关心
  │      │
  │      ├─ 语气变化检测 (_detect_tone_change)
  │      └─ 细微感知生成 (_generate_perception)
  │
  └─ 自主思考整合系统 (YiSiSelfThinkingIntegrated)
         │
         ├─ 对话历史管理 (conversation_history)
         ├─ 思考记忆管理 (thinking_memory)
         ├─ 自我认知更新 (self_cognition)
         └─ 系统状态更新 (_update_systems_based_on_thought)
                │
                ▼
数据层
  │
  ├─ 模型配置
  │      ├─ 模型路径 (model_path)
  │      └─ LoRA路径 (lora_path)
  │
  ├─ 运行参数
  │      ├─ 设备选择 (cuda/cpu)
  │      ├─ 历史长度限制 (100条)
  │      ├─ 思考参数
  │      │      ├─ max_new_tokens: 300
  │      │      ├─ temperature: 0.3
  │      │      ├─ do_sample: True
  │      │      └─ repetition_penalty: 1.1
  │      └─ 回应长度限制 (100字)
  │
  └─ 数据存储
         ├─ 情感数据库 (emotion_db.json)
         ├─ 身份数据库 (identity_db.json)
         ├─ 意识数据库 (consciousness_db.json)
         ├─ 关系数据库 (relationship_db.json)
         ├─ 时间数据库 (temporal_db.json)
         ├─ 细微情感数据库 (subtle_emotion_db.json)
         └─ 情感记忆数据库 (emotional_memory_db.json)
```

## 核心架构

### 1. 启动方式

#### 1.1 控制台交互
- **入口文件**: `main.py`
- **交互控制器**: `yisi_ai/interaction/interaction_controller.py`
- **启动命令**:
  ```bash
  python main.py
  ```

#### 1.2 Web API服务
- **API文件**: `yisi_api_new.py`
- **启动脚本**: `start_api_new.py`
- **启动命令**:
  ```bash
  python start_api_new.py
  ```
- **API端点**:
  - `/login` - 用户登录
  - `/logout` - 用户登出
  - `/chat` - 对话接口（支持流式响应）
  - `/feedback` - 用户反馈
  - `/update` - 更新知识库
  - `/history` - 获取对话历史

### 2. 核心系统

#### 2.1 核心模块
**文件**: `yisi_ai/yisi_self_learning_integrated.py`

**主要类**:
- `ThinkingEngine`: 自主思考核心引擎
- `YiSiSelfThinkingIntegrated`: 忆思自主思考整合系统

**核心功能流程**:
1. 深度思考分析
2. 自我反思
3. 基于思考结果生成回应
4. 更新各系统状态
5. 记录对话历史

**硬编码部分**:
- [模型路径]: 需要配置化
  ```python
  # 第319-320行
  self.model_path = model_path
  self.lora_path = lora_path
  ```
- [设备选择]: 需要支持更多配置选项
  ```python
  # 第323行
  self.device = "cuda" if torch.cuda.is_available() else "cpu"
  ```
- [对话历史长度]: 需要配置化
  ```python
  # 第40行、第172行、第776行
  history_str += f"第{i+1}轮: 用户说: {user_input}\n"
  if len(self.thinking_memory) > 100:
      self.thinking_memory = self.thinking_memory[-100:]
  if len(self.conversation_history) > 100:
      self.conversation_history = self.conversation_history[-100:]
  ```
- [思考参数]: 需要配置化
  ```python
  # 第116-120行
  max_new_tokens=300,
  temperature=0.3,
  do_sample=True,
  repetition_penalty=1.1,
  ```
- [回应长度限制]: 需要配置化
  ```python
  # 第306行、第564行、第584行、第590行
  回应: [你的回应内容，必须简短直接，绝对不要超过100字，严格遵守字数限制]
  if len(response_part) > 100:
  ```
