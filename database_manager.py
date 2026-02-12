#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
忆思AI - 数据库管理器
统一管理SQLite和JSON数据库
"""

import sqlite3
import json
import os
from pathlib import Path
from typing import Dict, Any, List, Optional, Union
from datetime import datetime
import threading

class DatabaseManager:
    """数据库管理器"""
    
    def __init__(self, data_dir: str):
        """
        初始化数据库管理器
        
        Args:
            data_dir: 数据目录路径
        """
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(parents=True, exist_ok=True)
        
        # SQLite连接池
        self._sqlite_connections = {}
        self._connection_lock = threading.Lock()
        
        # JSON数据缓存
        self._json_cache = {}
        self._cache_lock = threading.Lock()
        
        # 初始化数据库
        self._init_databases()
    
    def _init_databases(self):
        """初始化数据库结构"""
        # 初始化SQLite数据库
        self._init_sqlite_databases()
        
        # 初始化JSON数据库
        self._init_json_databases()
    
    def _init_sqlite_databases(self):
        """初始化SQLite数据库"""
        # 记忆数据库
        meme_db_path = self.data_dir / "meme_db.sqlite"
        try:
            conn = sqlite3.connect(str(meme_db_path))
            conn.execute("""
                CREATE TABLE IF NOT EXISTS memories (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    content TEXT NOT NULL,
                    emotion_tag TEXT,
                    importance_score REAL DEFAULT 0.5,
                    timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                    user_id TEXT,
                    memory_type TEXT DEFAULT 'conversation'
                )
            """)
            conn.commit()
            conn.close()
        except Exception as e:
            print(f"初始化记忆数据库失败: {e}")
        
        # 语义数据库
        semantic_db_path = self.data_dir / "semantic_db.sqlite"
        try:
            conn = sqlite3.connect(str(semantic_db_path))
            conn.execute("""
                CREATE TABLE IF NOT EXISTS semantic_memories (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    concept TEXT NOT NULL,
                    description TEXT,
                    related_concepts TEXT,
                    usage_count INTEGER DEFAULT 1,
                    last_accessed DATETIME DEFAULT CURRENT_TIMESTAMP
                )
            """)
            conn.commit()
            conn.close()
        except Exception as e:
            print(f"初始化语义数据库失败: {e}")
    
    def _init_json_databases(self):
        """初始化JSON数据库"""
        json_files = {
            "emotion_db.json": {
                "current_emotions": {"dominant_mood": "curious"},
                "emotion_history": [],
                "emotional_patterns": {},
                "mood_baseline": "curious"
            },
            "identity_db.json": {
                "core_traits": ["curious", "empathetic", "authentic"],
                "self_perception": {},
                "identity_evolution": [],
                "personal_values": []
            }
        }
        
        for filename, default_data in json_files.items():
            file_path = self.data_dir / filename
            if not file_path.exists():
                try:
                    with open(file_path, 'w', encoding='utf-8') as f:
                        json.dump(default_data, f, ensure_ascii=False, indent=2)
                except Exception as e:
                    print(f"创建JSON文件失败 {filename}: {e}")
    
    def _load_json_data(self, filename: str) -> Dict[str, Any]:
        """加载JSON数据"""
        file_path = self.data_dir / filename
        try:
            if file_path.exists():
                with open(file_path, 'r', encoding='utf-8') as f:
                    return json.load(f)
            else:
                return {}
        except Exception as e:
            print(f"加载JSON文件失败 {filename}: {e}")
            return {}
    
    def _save_json_data(self, filename: str, data: Dict[str, Any]):
        """保存JSON数据"""
        file_path = self.data_dir / filename
        try:
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2, default=str)
        except Exception as e:
            print(f"保存JSON文件失败 {filename}: {e}")
    
    # === 记忆相关操作 ===
    
    def store_memory(self, content: str, emotion_tag: str = None, 
                    importance_score: float = 0.5, user_id: str = None,
                    memory_type: str = "conversation") -> int:
        """存储记忆"""
        meme_db_path = self.data_dir / "meme_db.sqlite"
        try:
            conn = sqlite3.connect(str(meme_db_path))
            cursor = conn.execute("""
                INSERT INTO memories (content, emotion_tag, importance_score, user_id, memory_type)
                VALUES (?, ?, ?, ?, ?)
            """, (content, emotion_tag, importance_score, user_id, memory_type))
            
            memory_id = cursor.lastrowid
            conn.commit()
            conn.close()
            return memory_id
        except Exception as e:
            print(f"存储记忆失败: {e}")
            return 0
    
    def get_memories(self, user_id: str = None, limit: int = 50, 
                    memory_type: str = None) -> List[Dict[str, Any]]:
        """获取记忆"""
        meme_db_path = self.data_dir / "meme_db.sqlite"
        try:
            conn = sqlite3.connect(str(meme_db_path))
            conn.row_factory = sqlite3.Row
            
            query = "SELECT * FROM memories WHERE 1=1"
            params = []
            
            if user_id:
                query += " AND user_id = ?"
                params.append(user_id)
            
            if memory_type:
                query += " AND memory_type = ?"
                params.append(memory_type)
            
            query += " ORDER BY timestamp DESC LIMIT ?"
            params.append(limit)
            
            cursor = conn.execute(query, params)
            result = [dict(row) for row in cursor.fetchall()]
            conn.close()
            return result
        except Exception as e:
            print(f"获取记忆失败: {e}")
            return []
    
    # === 情感相关操作 ===
    
    def update_emotion_state(self, emotions: Dict[str, Any]):
        """更新情感状态"""
        try:
            emotion_data = self._load_json_data("emotion_db.json")
            emotion_data["current_emotions"] = emotions
            emotion_data["last_updated"] = datetime.now().isoformat()
            
            # 添加到历史记录
            if "emotion_history" not in emotion_data:
                emotion_data["emotion_history"] = []
            
            emotion_data["emotion_history"].append({
                "timestamp": datetime.now().isoformat(),
                "emotions": emotions
            })
            
            # 保持历史记录在合理长度
            if len(emotion_data["emotion_history"]) > 100:
                emotion_data["emotion_history"] = emotion_data["emotion_history"][-100:]
            
            self._save_json_data("emotion_db.json", emotion_data)
        except Exception as e:
            print(f"更新情感状态失败: {e}")
    
    def get_emotion_state(self) -> Dict[str, Any]:
        """获取当前情感状态"""
        return self._load_json_data("emotion_db.json")
    
    # === 身份相关操作 ===
    
    def get_identity(self) -> Dict[str, Any]:
        """获取身份信息"""
        return self._load_json_data("identity_db.json")
    
    def close_connections(self):
        """关闭所有数据库连接"""
        pass  # 简化版本，每次操作都直接打开关闭连接