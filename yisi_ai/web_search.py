
import requests
import json
import logging
from typing import Dict, List, Optional, Any

logger = logging.getLogger(__name__)

class WebSearch:
    """网络搜索工具，用于获取实时信息"""

    def __init__(self):
        self.search_api_url = "https://duckduckgo.com/html/?q="  # 使用DuckDuckGo作为搜索引擎
        self.headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/96.0.4664.110 Safari/537.36"
        }

    def search(self, query: str, max_results: int = 5) -> List[Dict[str, str]]:
        """
        搜索网络内容

        Args:
            query: 搜索查询
            max_results: 最大返回结果数

        Returns:
            搜索结果列表，每个结果包含标题、摘要和链接
        """
        try:
            # 构建搜索URL
            url = f"{self.search_api_url}{query}"

            # 发送请求
            response = requests.get(url, headers=self.headers)
            response.raise_for_status()

            # 解析HTML
            from bs4 import BeautifulSoup
            soup = BeautifulSoup(response.text, 'html.parser')

            # 提取搜索结果
            results = []
            search_results = soup.find_all('div', class_='result')

            for i, result in enumerate(search_results[:max_results]):
                try:
                    # 提取标题和链接
                    title_tag = result.find('a', class_='result__a')
                    title = title_tag.get_text() if title_tag else "无标题"
                    link = title_tag.get('href') if title_tag else ""

                    # 提取摘要
                    snippet_tag = result.find('a', class_='result__snippet')
                    snippet = snippet_tag.get_text() if snippet_tag else "无摘要"

                    results.append({
                        "title": title,
                        "snippet": snippet,
                        "link": link
                    })
                except Exception as e:
                    logger.warning(f"解析搜索结果出错: {str(e)}")
                    continue

            return results

        except Exception as e:
            logger.error(f"搜索出错: {str(e)}")
            return []

    def get_specific_info(self, query: str, info_type: str = "general") -> Dict[str, Any]:
        """
        获取特定类型的信息

        Args:
            query: 搜索查询
            info_type: 信息类型，如 "game", "news", "tech" 等

        Returns:
            包含搜索结果和元数据的字典
        """
        # 根据信息类型调整搜索查询
        if info_type == "game":
            enhanced_query = f"{query} 游戏 最新 攻略 阵容"
        elif info_type == "news":
            enhanced_query = f"{query} 最新 新闻"
        elif info_type == "tech":
            enhanced_query = f"{query} 科技 最新"
        else:
            enhanced_query = query

        # 执行搜索
        results = self.search(enhanced_query)

        return {
            "query": query,
            "info_type": info_type,
            "results": results,
            "count": len(results)
        }
