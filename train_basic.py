
import os
import json
import logging
from transformers import AutoModelForCausalLM, AutoTokenizer, TrainingArguments, Trainer
from datasets import Dataset
from peft import LoraConfig, get_peft_model, TaskType

# 设置日志
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("YiSiTraining")

def main():
    # 配置参数
    model_name = "C:/Users/19836/.cache/huggingface/hub/models--Qwen--Qwen1.5-1.8B-Chat/snapshots/e482ee3f73c375a627a16fdf66fd0c8279743ca6"
    data_file = "training_data/training_data.jsonl"
    output_dir = "yisi_trained_basic"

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
        torch_dtype="auto",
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

    # 加载数据
    data = []
    with open(data_file, 'r', encoding='utf-8') as f:
        for line in f:
            try:
                item = json.loads(line.strip())
                data.append(item)
            except json.JSONDecodeError:
                continue

    logger.info(f"加载了 {len(data)} 条训练数据")

    # 转换为Dataset对象
    dataset = Dataset.from_list(data)

    # 数据预处理
    def tokenize_function(examples):
        # 合并提示词和完成内容
        full_text = examples["prompt"] + examples.get("completion", "")

        # 分词
        tokenized = tokenizer(
            full_text,
            truncation=True,
            padding="max_length",
            max_length=256,
            return_tensors=None
        )

        # 设置标签
        tokenized["labels"] = tokenized["input_ids"].copy()

        return tokenized

    # 应用预处理
    logger.info("预处理数据...")
    tokenized_dataset = dataset.map(tokenize_function)

    # 移除不需要的列
    tokenized_dataset = tokenized_dataset.remove_columns(["prompt", "completion"])

    # 配置训练参数
    training_args = TrainingArguments(
        output_dir=output_dir,
        overwrite_output_dir=True,
        num_train_epochs=1,
        per_device_train_batch_size=1,
        gradient_accumulation_steps=1,
        save_steps=5,
        save_total_limit=1,
        logging_steps=1,
        learning_rate=5e-5,
        weight_decay=0.01,
        fp16=False,
        dataloader_pin_memory=False,
        report_to="none",
        dataloader_num_workers=0,
        remove_unused_columns=False,
        load_best_model_at_end=False,
    )

    # 创建训练器
    trainer = Trainer(
        model=model,
        args=training_args,
        train_dataset=tokenized_dataset,
    )

    # 开始训练
    logger.info("开始训练...")
    trainer.train()

    # 保存模型
    logger.info(f"保存模型到: {output_dir}")
    trainer.save_model()
    tokenizer.save_pretrained(output_dir)

    logger.info("训练完成!")

if __name__ == "__main__":
    main()
