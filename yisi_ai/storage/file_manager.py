#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
忆思AI - 文件管理工具
提供 JSON 与文本读写能力
"""

from __future__ import annotations

import json
import os
from typing import Any


class FileManager:
    """封装常用文件操作，便于在各模块复用。"""

    def read_json(self, path: str) -> Any:
        """读取 JSON 文件，若不存在则抛出 FileNotFoundError。"""
        with open(path, "r", encoding="utf-8") as fp:
            return json.load(fp)

    def write_json(self, path: str, data: Any) -> None:
        """写入 JSON 文件，写入前会确保目录存在。"""
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as fp:
            json.dump(data, fp, ensure_ascii=False, indent=2)

    def read_text(self, path: str) -> str:
        """读取文本文件。"""
        with open(path, "r", encoding="utf-8") as fp:
            return fp.read()

    def write_text(self, path: str, content: str) -> None:
        """写入文本文件，写入前自动创建目录。"""
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as fp:
            fp.write(content)
