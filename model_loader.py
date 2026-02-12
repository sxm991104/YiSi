#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
忆思AI - 模型加载器
加载本地大模型和LoRA适配器
"""

import os
import sys
import torch
from pathlib import Path
from typing import Optional, Tuple, Any

# 添加当前目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from config import config

class ModelLoader:
    """模型加载器"""
    
    def __init__(self):
        self.model = None
        self.tokenizer = None
        
        # 检查CUDA可用性
        self.cuda_available = torch.cuda.is_available()
        self.device = "cuda" if self.cuda_available else "cpu"
        
        if self.cuda_available:
            print(f"检测到GPU: {torch.cuda.get_device_name(0)}")
            print(f"GPU内存: {torch.cuda.get_device_properties(0).total_memory / 1024**3:.1f} GB")
        else:
            print("未检测到CUDA，将使用CPU")
            
        self.model_loaded = False
        
    def load_model(self) -> Tuple[Any, Any]:
        """
        加载模型和分词器
        
        Returns:
            Tuple[model, tokenizer]: 加载的模型和分词器
        """
        if self.model_loaded:
            return self.model, self.tokenizer
            
        try:
            # 尝试导入必要的库
            from transformers import AutoTokenizer, AutoModelForCausalLM
            
            # 获取模型路径
            model_path = config.get_model_path()
            lora_path = config.get_lora_path()
            
            print(f"正在加载模型...")
            print(f"基础模型路径: {model_path}")
            print(f"LoRA路径: {lora_path}")
            print(f"使用设备: {self.device}")
            
            if not model_path or not os.path.exists(model_path):
                print("警告: 未找到本地模型，将使用简化模式")
                return self._create_mock_model()
            
            # 加载分词器
            print("加载分词器...")
            self.tokenizer = AutoTokenizer.from_pretrained(
                model_path,
                trust_remote_code=True,
                padding_side="left"
            )
            
            # 设置pad_token
            if self.tokenizer.pad_token is None:
                self.tokenizer.pad_token = self.tokenizer.eos_token
            
            # 加载基础模型
            print("加载基础模型...")
            
            # GPU优化的加载参数 - 更保守的策略
            if self.device == "cuda":
                try:
                    # 先尝试标准加载
                    self.model = AutoModelForCausalLM.from_pretrained(
                        model_path,
                        dtype=torch.float16,  # 使用半精度节省显存
                        device_map="auto",  # 自动分配到GPU
                        trust_remote_code=True,
                        low_cpu_mem_usage=True
                    )
                    print(f"✅ 模型已加载到GPU: {torch.cuda.get_device_name(0)}")
                except Exception as e:
                    print(f"⚠️ GPU加载失败，尝试CPU模式: {e}")
                    # 回退到CPU
                    self.device = "cpu"
                    self.model = AutoModelForCausalLM.from_pretrained(
                        model_path,
                        dtype=torch.float32,
                        trust_remote_code=True,
                        low_cpu_mem_usage=True
                    )
                    print("✅ 模型已加载到CPU")
            else:
                self.model = AutoModelForCausalLM.from_pretrained(
                    model_path,
                    dtype=torch.float32,
                    trust_remote_code=True,
                    low_cpu_mem_usage=True
                )
                print("✅ 模型已加载到CPU")
            
            # 尝试加载LoRA适配器
            if os.path.exists(lora_path):
                try:
                    from peft import PeftModel
                    print("🔄 加载LoRA适配器...")
                    self.model = PeftModel.from_pretrained(
                        self.model,
                        lora_path,
                        dtype=torch.float16 if self.device == "cuda" else torch.float32
                    )
                    print("✅ LoRA适配器加载成功！忆思的个性化训练已激活")
                except ImportError:
                    print("⚠️ 未安装PEFT库，跳过LoRA加载")
                    print("建议安装: pip install peft")
                except Exception as e:
                    print(f"⚠️ LoRA加载失败，继续使用基础模型: {e}")
            else:
                print("⚠️ 未找到LoRA适配器，使用基础模型")
            
            # 设置为评估模式
            self.model.eval()
            
            # 显示GPU内存使用情况
            if self.device == "cuda":
                try:
                    torch.cuda.empty_cache()  # 清理GPU缓存
                    memory_allocated = torch.cuda.memory_allocated(0) / 1024**3
                    memory_reserved = torch.cuda.memory_reserved(0) / 1024**3
                    print(f"📊 GPU内存使用: {memory_allocated:.1f}GB / {memory_reserved:.1f}GB")
                except Exception as e:
                    print(f"⚠️ 无法获取GPU内存信息: {e}")
            
            self.model_loaded = True
            print("🎉 忆思的大脑加载完成！")
            
            return self.model, self.tokenizer
            
        except ImportError as e:
            print(f"缺少必要的库: {e}")
            print("请安装: pip install transformers torch peft")
            return self._create_mock_model()
            
        except Exception as e:
            print(f"模型加载失败: {e}")
            print(f"错误类型: {type(e).__name__}")
            import traceback
            traceback.print_exc()
            return self._create_mock_model()
    
    def _create_mock_model(self) -> Tuple[Any, Any]:
        """创建模拟模型（当真实模型无法加载时）"""
        print("使用模拟模型模式...")
        
        class MockTokenizer:
            def __init__(self):
                self.eos_token = "</s>"
                self.pad_token = "</s>"
                self.eos_token_id = 2
                self.pad_token_id = 2
            
            def __call__(self, text, return_tensors=None, **kwargs):
                # 简单的模拟编码
                if return_tensors == "pt":
                    import torch
                    return {
                        "input_ids": torch.tensor([[1, 2, 3, 4, 5]]),
                        "attention_mask": torch.tensor([[1, 1, 1, 1, 1]])
                    }
                return {"input_ids": [1, 2, 3, 4, 5]}
            
            def decode(self, token_ids, skip_special_tokens=True):
                # 模拟解码
                return "这是一个模拟回应，因为真实模型未加载。"
        
        class MockModel:
            def __init__(self):
                self.device = "cpu"
            
            def generate(self, **kwargs):
                # 模拟生成
                import torch
                input_ids = kwargs.get("input_ids", torch.tensor([[1, 2, 3]]))
                # 返回稍长一点的序列
                new_tokens = torch.tensor([[6, 7, 8, 9, 10]])
                return torch.cat([input_ids, new_tokens], dim=1)
            
            def eval(self):
                return self
            
            def to(self, device):
                return self
        
        self.model = MockModel()
        self.tokenizer = MockTokenizer()
        self.model_loaded = True
        
        return self.model, self.tokenizer
    
    def generate_response(self, prompt: str, **generation_kwargs) -> str:
        """
        生成回应
        
        Args:
            prompt: 输入提示
            **generation_kwargs: 生成参数
            
        Returns:
            str: 生成的回应
        """
        if not self.model_loaded:
            self.load_model()
        
        try:
            # 默认生成参数 - GPU优化
            default_params = {
                "max_new_tokens": config.get("model.max_length", 256),
                "temperature": config.get("model.temperature", 0.7),
                "top_p": config.get("model.top_p", 0.9),
                "do_sample": config.get("model.do_sample", True),
                "repetition_penalty": 1.1,
                "pad_token_id": self.tokenizer.eos_token_id,
                "use_cache": True,  # GPU加速
                "num_beams": 1  # 单束搜索，更快
            }
            
            # 合并用户参数
            gen_params = {**default_params, **generation_kwargs}
            
            # 编码输入
            inputs = self.tokenizer(prompt, return_tensors="pt", padding=True, truncation=True)
            
            # 移动到GPU
            if self.device == "cuda":
                inputs = {k: v.to(self.device) for k, v in inputs.items()}
            
            # GPU推理优化
            with torch.no_grad():
                if self.device == "cuda":
                    with torch.cuda.amp.autocast():  # 自动混合精度
                        outputs = self.model.generate(**inputs, **gen_params)
                else:
                    outputs = self.model.generate(**inputs, **gen_params)
            
            # 解码输出
            response = self.tokenizer.decode(
                outputs[0][inputs["input_ids"].shape[1]:],
                skip_special_tokens=True
            )
            
            return response.strip()
            
        except Exception as e:
            print(f"生成回应时出错: {e}")
            return "抱歉，我现在有点困惑..."
    
    def is_model_available(self) -> bool:
        """检查模型是否可用"""
        return self.model_loaded and self.model is not None
    
    def get_model_info(self) -> dict:
        """获取模型信息"""
        info = {
            "model_loaded": self.model_loaded,
            "device": self.device,
            "model_path": config.get_model_path(),
            "lora_path": config.get_lora_path(),
            "cuda_available": self.cuda_available
        }
        
        if self.cuda_available:
            info.update({
                "gpu_name": torch.cuda.get_device_name(0),
                "gpu_memory_total": f"{torch.cuda.get_device_properties(0).total_memory / 1024**3:.1f} GB",
                "gpu_memory_allocated": f"{torch.cuda.memory_allocated(0) / 1024**3:.1f} GB" if self.model_loaded else "0 GB",
                "gpu_memory_reserved": f"{torch.cuda.memory_reserved(0) / 1024**3:.1f} GB" if self.model_loaded else "0 GB"
            })
        
        return info

# 全局模型加载器实例
model_loader = ModelLoader()