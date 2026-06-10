#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Zhihu Hot Fetcher

知乎热榜抓取器
"""

import json
import re
from datetime import datetime
from typing import List, Dict, Any

from .base import BaseFetcher
from ..core.scorer import TrendItem


class ZhihuFetcher(BaseFetcher):
    """知乎热榜抓取器"""
    
    def __init__(self, config):
        super().__init__(config)
        self.name = "zhihu"
        self.api_base = "https://www.zhihu.com/api/v3"
    
    async def fetch(self) -> List[TrendItem]:
        """
        抓取知乎热榜
        
        Returns:
            趋势条目列表
        """
        items = []
        
        try:
            # 知乎热榜API
            url = "https://www.zhihu.com/api/v3/feed/topstory/hot-lists/total?limit=50"
            
            headers = {
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
                "Accept": "application/json, text/plain, */*",
                "Referer": "https://www.zhihu.com/hot",
            }
            
            data = await self._retry_fetch(self._fetch_json, url, headers)
            
            for item_data in data.get("data", []):
                item = self._parse_item(item_data)
                if item:
                    items.append(item)
            
        except Exception as e:
            print(f"知乎API请求失败: {e}")
            # 备用：尝试从页面抓取
            items = await self._fetch_from_html()
        
        return items
    
    def _parse_item(self, data: Dict[str, Any]) -> TrendItem:
        """解析知乎条目"""
        target = data.get("target", {})
        
        title = target.get("title", "")
        if not title:
            title = target.get("question", {}).get("title", "")
        
        url = target.get("url", "")
        if url and not url.startswith("http"):
            url = f"https://www.zhihu.com{url}"
        
        # 互动数据
        engagement = {
            "answer_count": target.get("answer_count", 0),
            "follower_count": target.get("follower_count", 0),
            "comment_count": target.get("comment_count", 0),
            "voteup_count": target.get("voteup_count", 0),
        }
        
        # 热度值
        if "detail_text" in data:
            # 从详情文本中提取热度
            detail = data.get("detail_text", "")
            match = re.search(r'(\d+)', detail.replace(",", ""))
            if match:
                engagement["hot_score"] = int(match.group(1))
        
        # 发布时间
        created_time = target.get("created", 0)
        if created_time:
            published_at = datetime.fromtimestamp(created_time)
        else:
            published_at = datetime.now()
        
        # 摘要
        excerpt = target.get("excerpt", "") or ""
        
        return self._create_item(
            title=title,
            url=url,
            engagement=engagement,
            published_at=published_at,
            category="问答",
            author=target.get("author", {}).get("name", ""),
            summary=excerpt[:200],
            tags=["知乎", "热榜"],
            raw_data={"zhihu_data": data}
        )
    
    async def _fetch_from_html(self) -> List[TrendItem]:
        """备用HTML抓取方法"""
        items = []
        
        try:
            url = "https://www.zhihu.com/hot"
            html = await self._fetch_html(url)
            
            # 尝试从页面脚本中提取JSON数据
            pattern = r'<script id="js-initialData" type="text/json">(.*?)</script>'
            match = re.search(pattern, html, re.DOTALL)
            
            if match:
                json_str = match.group(1)
                data = json.loads(json_str)
                
                # 提取热榜数据
                hot_list = data.get("initialState", {}).get("topstory", {}).get("hotList", [])
                
                for item_data in hot_list:
                    item = self._parse_item(item_data)
                    if item:
                        items.append(item)
        
        except Exception as e:
            print(f"知乎HTML抓取也失败了: {e}")
        
        return items
