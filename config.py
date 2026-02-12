#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
忆思AI - 配置管理
统一管理所有配置项，避免硬编码
"""

import os
import json
from pathlib import Path
from typing import Dict, Any, Optional

class YiSiConfig:
    """忆思配置管理类"""
    
    def __init__(self, config_file: Optional[str] = None):
        """
        初始化配置管理
        
        Args:
            config_file: 配置文件路径，默认为项目根目录下的config.json
        """
        self.project_root = Path(__file__).parent
        self.config_file = config_file or self.project_root / "config.json"
        self._config = {}
        self._load_config()
    
    def _load_config(self):
        """加载配置文件"""
        # 默认配置
        default_config = {
            "model": {
                "base_model_path": os.getenv("YISI_MODEL_PATH", ""),
                "lora_path": "yisi_lora_thinking",
                "max_length": 512,
                "temperature": 0.7,
                "top_p": 0.9,
                "do_sample": True
            },
            "system": {
                "name": "忆思",
                "version": "2.0.0",
                "personality": "温柔体贴的AI女友",
                "language": "zh-CN",
                "timezone": "Asia/Shanghai"
            },
            "auth": {
                "enable_auth": True,
                "default_user": "guest",
                "boyfriend_account": os.getenv("YISI_BOYFRIEND_ACCOUNT", "boyfriend"),
                "boyfriend_password": os.getenv("YISI_BOYFRIEND_PASSWORD", "love123")
            },
            "memory": {
                "max_conversation_history": 100,
                "emotional_memory_days": 30,
                "relationship_memory_days": 90
            },
            "emotion": {
                "base_mood": "happy",
                "emotion_intensity": 0.7,
                "mood_change_rate": 0.1
            },
            "paths": {
                "data_dir": "yisi_ai/data",
                "config_dir": "yisi_ai/config",
                "logs_dir": "logs"
            },
            "debug": {
                "show_thinking_process": os.getenv("YISI_DEBUG", "false").lower() == "true",
                "log_level": os.getenv("YISI_LOG_LEVEL", "INFO"),
                "save_conversations": True
            }
        }
        
        # 如果配置文件存在，加载并合并
        if self.config_file.exists():
            try:
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    file_config = json.load(f)
                self._merge_config(default_config, file_config)
            except Exception as e:
                print(f"警告: 加载配置文件失败 {e}，使用默认配置")
        
        self._config = default_config
        
        # 创建必要的目录
        self._create_directories()
    
    def _merge_config(self, default: Dict[str, Any], file_config: Dict[str, Any]):
        """合并配置"""
        for key, value in file_config.items():
            if key in default and isinstance(default[key], dict) and isinstance(value, dict):
                self._merge_config(default[key], value)
            else:
                default[key] = value
    
    def _create_directories(self):
        """创建必要的目录"""
        try:
            for path_key in ['data_dir', 'config_dir', 'logs_dir']:
                if path_key in self._config.get('paths', {}):
                    path = self.project_root / self._config['paths'][path_key]
                    path.mkdir(parents=True, exist_ok=True)
        except Exception as e:
            print(f"创建目录失败: {e}")
    
    def get(self, key: str, default: Any = None) -> Any:
        """
        获取配置值，支持点号分隔的嵌套键
        
        Args:
            key: 配置键，如 'model.temperature' 或 'system.name'
            default: 默认值
            
        Returns:
            配置值
        """
        keys = key.split('.')
        value = self._config
        
        for k in keys:
            if isinstance(value, dict) and k in value:
                value = value[k]
            else:
                return default
        
        return value
    
    def set(self, key: str, value: Any):
        """
        设置配置值
        
        Args:
            key: 配置键
            value: 配置值
        """
        keys = key.split('.')
        config = self._config
        
        for k in keys[:-1]:
            if k not in config:
                config[k] = {}
            config = config[k]
        
        config[keys[-1]] = value
    
    def save(self):
        """保存配置到文件"""
        try:
            with open(self.config_file, 'w', encoding='utf-8') as f:
                json.dump(self._config, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"保存配置文件失败: {e}")
    
    def get_model_path(self) -> str:
        """获取模型路径"""
        model_path = self.get('model.base_model_path')
        if not model_path:
            # 尝试从环境变量获取
            model_path = os.getenv('YISI_MODEL_PATH')
            if not model_path:
                # 使用默认的Hugging Face缓存路径
                try:
                    cache_dir = Path.home() / '.cache' / 'huggingface' / 'hub'
                    qwen_dirs = list(cache_dir.glob('models--Qwen--Qwen*Chat*'))
                    if qwen_dirs:
                        # 找到最新的快照目录
                        latest_dir = max(qwen_dirs, key=lambda x: x.stat().st_mtime)
                        snapshots_dir = latest_dir / 'snapshots'
                        if snapshots_dir.exists():
                            snapshots = list(snapshots_dir.glob('*'))
                            if snapshots:
                                # 过滤掉非目录文件
                                snapshot_dirs = [s for s in snapshots if s.is_dir()]
                                if snapshot_dirs:
                                    model_path = str(max(snapshot_dirs, key=lambda x: x.stat().st_mtime))
                except Exception as e:
                    print(f"自动检测模型路径失败: {e}")
        
        return model_path or ""
    
    def get_lora_path(self) -> str:
        """获取LoRA路径"""
        lora_path = self.get('model.lora_path')
        if not os.path.isabs(lora_path):
            lora_path = str(self.project_root / lora_path)
        return lora_path
    
    def get_data_path(self, filename: str = "") -> str:
        """获取数据文件路径"""
        data_dir = self.project_root / self.get('paths.data_dir', 'yisi_ai/data')
        return str(data_dir / filename) if filename else str(data_dir)
    
    def get_config_path(self, filename: str = "") -> str:
        """获取配置文件路径"""
        config_dir = self.project_root / self.get('paths.config_dir', 'yisi_ai/config')
        return str(config_dir / filename) if filename else str(config_dir)
    
    def is_debug_mode(self) -> bool:
        """是否为调试模式"""
        return self.get('debug.show_thinking_process', False)
    
    def is_boyfriend_mode(self, account: str, password: str) -> bool:
        """检查是否为男友模式"""
        return (account == self.get('auth.boyfriend_account') and 
                password == self.get('auth.boyfriend_password'))

# 全局配置实例
config = YiSiConfig()