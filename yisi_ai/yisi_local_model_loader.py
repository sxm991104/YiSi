"""本地模型加载器

解决HuggingFace连接问题，从本地加载模型。
"""

import os
import json
import torch
from transformers import AutoTokenizer, AutoModelForCausalLM
from peft import PeftModel

def load_local_model(model_dir, lora_dir=None):
    """从本地目录加载模型

    Args:
        model_dir: 本地模型目录路径
        lora_dir: 本地LoRA权重目录路径（可选）

    Returns:
        tokenizer, model: 加载的tokenizer和model
    """
    print(f"[本地加载] 从 {model_dir} 加载模型")

    # 检查本地模型目录是否存在
    if not os.path.exists(model_dir):
        print(f"[错误] 本地模型目录不存在: {model_dir}")
        raise FileNotFoundError(f"本地模型目录不存在: {model_dir}")

    # 加载tokenizer
    print("[本地加载] 正在加载tokenizer...")
    tokenizer = AutoTokenizer.from_pretrained(
        model_dir,
        trust_remote_code=True,
        local_files_only=True
    )
    print("[本地加载] tokenizer加载完成")

    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token

    # 加载基础模型
    try:
        print("[本地加载] 正在加载模型，这可能需要几分钟...")
        # 检查是否有可用的GPU
        device = "cuda" if torch.cuda.is_available() else "cpu"
        print(f"[本地加载] 检测到设备: {device}")
        
        # 设置模型数据类型
        torch_dtype = torch.float16 if device == "cuda" else torch.float32
        
        # 加载模型
        model = AutoModelForCausalLM.from_pretrained(
            model_dir,
            trust_remote_code=True,
            torch_dtype=torch_dtype,
            device_map="auto" if device == "cuda" else None,
            local_files_only=True
        )
        
        # 如果使用CPU，确保模型在CPU上
        if device == "cpu":
            model = model.to(device)
            print("[本地加载] 模型已加载到CPU")
        else:
            print(f"[本地加载] 模型已加载到GPU")
        print("[本地加载] 模型加载完成")
    except Exception as e:
        print(f"[错误] 加载本地模型失败: {e}")
        raise RuntimeError(f"加载本地模型失败: {e}")

    # 如果有LoRA权重，加载它们
    if lora_dir and os.path.exists(lora_dir):
        print(f"[本地加载] 从 {lora_dir} 加载LoRA权重")
        model = PeftModel.from_pretrained(model, lora_dir)

    return tokenizer, model

def get_model_paths():
    """获取本地模型路径配置"""
    # 默认路径，可以根据实际情况修改
    config = {
        "model_dir": r"C:/Users/19836/.cache/huggingface/hub/models--Qwen--Qwen1.5-1.8B-Chat/snapshots/e482ee3f73c375a627a16fdf66fd0c8279743ca6",
        "lora_dir": os.path.join(os.path.dirname(os.path.dirname(__file__)), "yisi_lora_long_term")
    }

    # 尝试从配置文件加载
    config_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "config", "model.json")
    if os.path.exists(config_path):
        try:
            with open(config_path, "r", encoding="utf-8") as f:
                file_config = json.load(f)
                config.update(file_config)
        except Exception as e:
            print(f"[警告] 读取模型配置失败: {e}")

    return config

def ensure_model_exists():
    """检查模型是否存在，如果不存在则提示用户"""
    config = get_model_paths()

    if not os.path.exists(config["model_dir"]):
        print(f"[错误] 模型目录不存在: {config['model_dir']}")
        print("请确保已下载Qwen1.5-1.8B-Chat模型到本地")
        print("可以通过以下方式之一获取模型:")
        print("1. 使用huggingface-cli下载: huggingface-cli download Qwen/Qwen1.5-1.8B-Chat")
        print("2. 从浏览器下载: https://huggingface.co/Qwen/Qwen1.5-1.8B-Chat")
        print("3. 使用镜像站下载: https://hf-mirror.com/")
        return False

    return True

if __name__ == "__main__":
    # 测试模型加载
    if ensure_model_exists():
        config = get_model_paths()
        tokenizer, model = load_local_model(config["model_dir"], config.get("lora_dir"))
        print("[本地加载] 模型加载成功！")
    else:
        print("[本地加载] 模型加载失败！")
