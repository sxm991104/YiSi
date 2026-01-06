
import os
import sys
import argparse
import json
import logging
from datetime import datetime
from typing import Dict, List, Tuple, Any, Optional
import torch
from transformers import (
    AutoModelForCausalLM,
    AutoTokenizer,
    TrainingArguments,
    Trainer,
    DataCollatorForLanguageModeling
)
from datasets import Dataset
from peft import LoraConfig, get_peft_model, TaskType
from yisi_ai.data_preprocessor import DataPreprocessor

# 设置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("YiSiTraining")

class YiSiTrainer:
    """忆思模型训练器"""

    def __init__(self, model_name: str, output_dir: str = "yisi_trained"):
        self.model_name = model_name
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)

        # 加载模型和分词器
        logger.info(f"加载模型: {model_name}")
        self.tokenizer = AutoTokenizer.from_pretrained(
            model_name,
            trust_remote_code=True,
            local_files_only=True
        )

        # 确保分词器有pad_token
        if self.tokenizer.pad_token is None:
            self.tokenizer.pad_token = self.tokenizer.eos_token

        self.model = AutoModelForCausalLM.from_pretrained(
            model_name,
            torch_dtype=torch.float16,
            device_map="auto",
            trust_remote_code=True,
            local_files_only=True
        )

        # 配置LoRA - 使用更简单的配置
        self.lora_config = LoraConfig(
            task_type=TaskType.CAUSAL_LM,
            inference_mode=False,
            r=4,  # 降低rank以减少复杂性
            lora_alpha=16,  # 相应降低alpha
            lora_dropout=0.05,
            target_modules=["q_proj", "v_proj"]  # 只使用最基本的模块
        )

        # 应用LoRA
        self.model = get_peft_model(self.model, self.lora_config)
        self.model.print_trainable_parameters()

    def load_training_data(self, data_file: str) -> Dataset:
        """加载训练数据"""
        if not os.path.exists(data_file):
            logger.error(f"训练数据文件不存在: {data_file}")
            sys.exit(1)

        data = []
        with open(data_file, 'r', encoding='utf-8') as f:
            for line in f:
                try:
                    item = json.loads(line.strip())
                    data.append(item)
                except json.JSONDecodeError as e:
                    logger.warning(f"跳过无效JSON行: {line.strip()}, 错误: {str(e)}")

        # 转换为Dataset对象
        dataset = Dataset.from_list(data)

        # 数据预处理
        def tokenize_function(examples):
            # 合并提示词和完成内容
            full_text = examples["prompt"] + examples["completion"]

            # 分词
            tokenized = self.tokenizer(
                full_text,
                truncation=True,
                padding="max_length",  # 添加padding到最大长度
                max_length=256,  # 减少序列长度
                return_tensors=None  # 返回列表
            )

            # 设置标签
            tokenized["labels"] = tokenized["input_ids"].copy()

            return tokenized

        tokenized_dataset = dataset.map(tokenize_function, batched=False)
        
        # 移除不需要的列
        tokenized_dataset = tokenized_dataset.remove_columns(["prompt", "completion"])

        return tokenized_dataset

    def train(self, data_file: str, num_epochs: int = 3, batch_size: int = 4):
        """训练模型"""
        # 加载数据
        train_dataset = self.load_training_data(data_file)
        logger.info(f"训练数据集大小: {len(train_dataset)}")

        # 创建数据加载器
        from torch.utils.data import DataLoader

        # 自定义数据整理函数
        def collate_fn(batch):
            # 将批次中的样本转换为张量
            input_ids = torch.stack([torch.tensor(item["input_ids"]) for item in batch])
            attention_mask = torch.stack([torch.tensor(item["attention_mask"]) for item in batch])
            labels = torch.stack([torch.tensor(item["labels"]) for item in batch])

            # 移动到设备
            input_ids = input_ids.to(self.model.device)
            attention_mask = attention_mask.to(self.model.device)
            labels = labels.to(self.model.device)

            return {
                "input_ids": input_ids,
                "attention_mask": attention_mask,
                "labels": labels
            }

        # 创建数据加载器
        train_loader = DataLoader(
            train_dataset,
            batch_size=1,  # 使用小批次
            shuffle=True,
            collate_fn=collate_fn
        )

        # 设置优化器
        optimizer = torch.optim.AdamW(self.model.parameters(), lr=5e-5)

        # 训练循环
        logger.info("开始训练...")
        self.model.train()

        for epoch in range(num_epochs):
            total_loss = 0
            progress_bar = tqdm(train_loader, desc=f"Epoch {epoch+1}/{num_epochs}")

            for batch in progress_bar:
                # 前向传播
                outputs = self.model(
                    input_ids=batch["input_ids"],
                    attention_mask=batch["attention_mask"],
                    labels=batch["labels"]
                )

                loss = outputs.loss
                total_loss += loss.item()

                # 反向传播
                loss.backward()
                optimizer.step()
                optimizer.zero_grad()

                # 更新进度条
                progress_bar.set_postfix({"loss": loss.item()})

            avg_loss = total_loss / len(train_loader)
            logger.info(f"Epoch {epoch+1}/{num_epochs}, 平均损失: {avg_loss:.4f}")

            # 保存检查点
            checkpoint_dir = os.path.join(self.output_dir, f"epoch-{epoch+1}")
            os.makedirs(checkpoint_dir, exist_ok=True)
            self.model.save_pretrained(checkpoint_dir)
            self.tokenizer.save_pretrained(checkpoint_dir)
            logger.info(f"已保存检查点到 {checkpoint_dir}")

        # 保存最终模型
        logger.info(f"保存模型到: {self.output_dir}")
        self.model.save_pretrained(self.output_dir)
        self.tokenizer.save_pretrained(self.output_dir)

        logger.info("训练完成!")
        return self.output_dir

def main():
    parser = argparse.ArgumentParser(description="忆思AI模型训练 (本地模型)")
    parser.add_argument("--model", type=str, default="C:/Users/19836/.cache/huggingface/hub/models--Qwen--Qwen1.5-1.8B-Chat/snapshots/e482ee3f73c375a627a16fdf66fd0c8279743ca6",
                       help="基础模型路径或名称")
    parser.add_argument("--data", type=str, default="training_data/training_data.jsonl",
                       help="训练数据文件路径")
    parser.add_argument("--output", type=str, default="yisi_trained",
                       help="输出目录")
    parser.add_argument("--epochs", type=int, default=3,
                       help="训练轮数")
    parser.add_argument("--batch_size", type=int, default=4,
                       help="批次大小")
    parser.add_argument("--prepare_data", action="store_true",
                       help="是否先准备训练数据")

    args = parser.parse_args()

    # 准备训练数据
    if args.prepare_data:
        logger.info("准备训练数据...")
        preprocessor = DataPreprocessor()
        preprocessor.create_initial_dataset()
        data_file = preprocessor.generate_training_data()
        logger.info(f"训练数据已准备: {data_file}")
    else:
        data_file = args.data

    # 训练模型
    trainer = YiSiTrainer(args.model, args.output)
    output_dir = trainer.train(data_file, args.epochs, args.batch_size)

    print(f"训练完成! 模型已保存到: {output_dir}")

if __name__ == "__main__":
    main()
