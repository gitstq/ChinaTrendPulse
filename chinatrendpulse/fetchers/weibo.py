#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Weibo Hot Fetcher

微博热搜抓取器
"""

import json
import re
from datetime import datetime
from typing import List, Dict, Any

from .base import BaseFetcher
from ..core.scorer import TrendItem


class WeiboFetcher(BaseFetcher):
    """微博热搜抓取器"""
    
    def __init__(self, config):
        super().__init__(config)
        self.name = "weibo"
        self.api_base = "https://weibo.com/ajax"
    
    async def fetch(self) -> List[TrendItem]:
        """
        抓取微博热搜
        
        Returns:
            趋势条目列表
        """
        items = []
        
        try:
            # 微博热搜API
            url = "https://weibo.com/ajax/side/hotSearch"
            
            headers = {
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
                "Accept": "application/json, text/plain, */*",
                "Referer": "https://weibo.com/hot/search",
            }
            
            data = await self._retry_fetch(self._fetch_json, url, headers)
            
            # 解析热搜数据
            realtime_list = data.get("data", {}).get("realtime", [])
            
            for item_data in realtime_list:
                item = self._parse_item(item_data)
                if item:
                    items.append(item)
            
        except Exception as e:
            print(f"微博API请求失败: {e}")
            # 备用方法
            items = await self._fetch_from_html()
        
        return items
    
    def _parse_item(self, data: Dict[str, Any]) -> TrendItem:
        """解析微博热搜条目"""
        title = data.get("word", "")
        if not title:
            return None
        
        # 构建URL
        url = f"https://s.weibo.com/weibo?q={title}"
        
        # 互动数据
        engagement = {
            "hot_rank": data.get("rank", 0),
            "hot_score": data.get("raw_hot", 0),
            "category": data.get("category", ""),
        }
        
        # 如果有具体数字，提取
        if "num" in data:
            try:
                num = int(data["num"])
                engagement["mention_count"] = num
            except:
                pass
        
        # 判断分类
        category = "热搜"
        flag = data.get("flag", "")
        if flag == "电影":
            category = "娱乐"
        elif flag == "剧集":
            category = "娱乐"
        elif flag == "综艺":
            category = "娱乐"
        elif "社会" in str(data.get("category", "")):
            category = "社会"
        elif "科技" in str(data.get("category", "")):
            category = "科技"
        
        # 标签
        tags = ["微博", "热搜"]
        if flag:
            tags.append(flag)
        
        return self._create_item(
            title=title,
            url=url,
            engagement=engagement,
            published_at=datetime.now(),
            category=category,
            summary=data.get("note", "")[:200],
            tags=tags,
            raw_data={"weibo_data": data}
        )
    
    async def _fetch_from_html(self) -> List[TrendItem]:
        """备用HTML抓取方法"""
        items = []
        
        try:
            url = "https://s.weibo.com/top/summary"
            html = await self._fetch_html(url)
            
            # 从HTML中提取热搜数据
            # 微博热搜页面结构较复杂，这里简化处理
            pattern = r'<td class="td-01 ranktop">(\d+)</td>.*?<a href="([^"]+)"[^>]*>(.*?)</a>'
            matches = re.findall(pattern, html, re.DOTALL)
            
            for rank, href, title in matches[:50]:
                title = title.strip()
                if title:
                    url = href if href.startswith("http") else f"https://s.weibo.com{href}"
                    items.append(self._create_item(
                        title=title,
                        url=url,
                        engagement={"hot_rank": int(rank)},
                        published_at=datetime.now(),
                        category="热搜",
                        tags=["微博", "热搜"],
                    ))
        
        except Exception as e:
            print(f"微博HTML抓取也失败了: {e}")
        
        return items
