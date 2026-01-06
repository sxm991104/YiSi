
import os
import json
import torch
from torch.utils.data import Dataset, DataLoader
from transformers import AutoModelForCausalLM, AutoTokenizer
from peft import LoraConfig, get_peft_model, TaskType
from tqdm import tqdm

# 设置日志
import logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("YiSiTraining")

class SimpleDataset(Dataset):
    def __init__(self, data_file, tokenizer, max_length=256):
        self.tokenizer = tokenizer
        self.max_length = max_length
        self.data = []

        with open(data_file, 'r', encoding='utf-8') as f:
            for line in f:
                try:
                    item = json.loads(line.strip())
                    self.data.append(item)
                except json.JSONDecodeError:
                    continue

        logger.info(f"加载了 {len(self.data)} 条训练数据")

    def __len__(self):
        return len(self.data)

    def __getitem__(self, idx):
        item = self.data[idx]
        prompt = item["prompt"]
        completion = item.get("completion", "")

        # 合并提示词和完成内容
        full_text = f"{prompt}\n{completion}"

        # 分词
        tokenized = self.tokenizer(
            full_text,
            truncation=True,
            padding="max_length",
            max_length=self.max_length,
            return_tensors="pt"
        )

        # 提取并返回数据
        return {
            "input_ids": tokenized["input_ids"].squeeze(),
            "attention_mask": tokenized["attention_mask"].squeeze(),
            "labels": tokenized["input_ids"].squeeze().clone()
        }

def main():
    # 配置参数
    model_name = "C:/Users/19836/.cache/huggingface/hub/models--Qwen--Qwen1.5-1.8B-Chat/snapshots/e482ee3f73c375a627a16fdf66fd0c8279743ca6"
    data_file = "training_data/training_data.jsonl"
    output_dir = "yisi_trained_simple"
    num_epochs = 3
    learning_rate = 5e-5

    # 创建输出目录
    os.makedirs(output_dir, exist_ok=True)

    # 加载分词器
    logger.info(f"加载分词器: {model_name}")
    tokenizer = AutoTokenizer.from_pretrained(
        model_name,
        trust_remote_code=True,
        local_files_only=True
    )

    # 确保分词器有pad_token
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token

    # 加载模型
    logger.info(f"加载模型: {model_name}")
    model = AutoModelForCausalLM.from_pretrained(
        model_name,
        torch_dtype=torch.float16,
        device_map="auto",
        trust_remote_code=True,
        local_files_only=True
    )

    # 配置LoRA
    lora_config = LoraConfig(
        task_type=TaskType.CAUSAL_LM,
        inference_mode=False,
        r=4,
        lora_alpha=16,
        lora_dropout=0.05,
        target_modules=["q_proj", "v_proj"]
    )

    # 应用LoRA
    model = get_peft_model(model, lora_config)
    model.print_trainable_parameters()

    # 创建数据集和数据加载器
    dataset = SimpleDataset(data_file, tokenizer)
    dataloader = DataLoader(dataset, batch_size=1, shuffle=True)

    # 设置优化器
    optimizer = torch.optim.AdamW(model.parameters(), lr=learning_rate)

    # 训练循环
    logger.info("开始训练...")
    model.train()

    # 尝试手动处理一个批次
    logger.info("尝试手动处理一个批次...")
    sample = next(iter(dataloader))
    logger.info(f"样本键: {list(sample.keys())}")
    logger.info(f"样本形状: input_ids={sample['input_ids'].shape}, attention_mask={sample['attention_mask'].shape}, labels={sample['labels'].shape}")

    # 尝试前向传播
    logger.info("尝试前向传播...")
    input_ids = sample["input_ids"].to(model.device)
    attention_mask = sample["attention_mask"].to(model.device)
    labels = sample["labels"].to(model.device)

    logger.info(f"设备: {model.device}")
    logger.info(f"输入ID设备: {input_ids.device}")

    try:
        outputs = model(
            input_ids=input_ids,
            attention_mask=attention_mask,
            labels=labels
        )
        logger.info(f"前向传播成功，损失: {outputs.loss}")
    except Exception as e:
        logger.error(f"前向传播失败: {str(e)}")
        import traceback
        logger.error(traceback.format_exc())
        return

    # 简化训练循环，只训练一个批次
    logger.info("开始简化训练...")

    # 尝试直接使用数据而不是数据加载器
    logger.info("尝试直接使用数据而不是数据加载器...")

    # 获取第一个样本
    sample = dataset[0]
    logger.info(f"获取样本成功，键: {list(sample.keys())}")

    # 转换为批次格式
    batch = {k: torch.tensor(v).unsqueeze(0) for k, v in sample.items()}
    logger.info("转换为批次格式成功")

    # 将数据移动到设备
    for k in batch:
        batch[k] = batch[k].to(model.device)
    logger.info("数据移动到设备成功")

    # 前向传播
    logger.info("执行前向传播...")
    outputs = model(
        input_ids=batch["input_ids"],
        attention_mask=batch["attention_mask"],
        labels=batch["labels"]
    )
    loss = outputs.loss
    logger.info(f"前向传播成功，损失: {loss.item()}")

    # 反向传播
    logger.info("执行反向传播...")
    loss.backward()
    optimizer.step()
    optimizer.zero_grad()
    logger.info("反向传播完成")

    # 保存模型
    logger.info(f"保存模型到: {output_dir}")
    model.save_pretrained(output_dir)
    tokenizer.save_pretrained(output_dir)
    logger.info("模型保存完成")

    # 保存最终模型
    logger.info(f"保存模型到: {output_dir}")
    model.save_pretrained(output_dir)
    tokenizer.save_pretrained(output_dir)

    logger.info("训练完成!")

if __name__ == "__main__":
    main()
