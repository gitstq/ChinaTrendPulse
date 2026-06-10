#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Bilibili Hot Fetcher

B站热门抓取器
"""

import json
import re
from datetime import datetime
from typing import List, Dict, Any

from .base import BaseFetcher
from ..core.scorer import TrendItem


class BilibiliFetcher(BaseFetcher):
    """B站热门抓取器"""
    
    def __init__(self, config):
        super().__init__(config)
        self.name = "bilibili"
        self.api_base = "https://api.bilibili.com"
    
    async def fetch(self) -> List[TrendItem]:
        """
        抓取B站热门视频
        
        Returns:
            趋势条目列表
        """
        items = []
        
        try:
            # B站热门视频API
            url = "https://api.bilibili.com/x/web-interface/popular?ps=50"
            
            headers = {
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
                "Accept": "application/json, text/plain, */*",
                "Referer": "https://www.bilibili.com",
            }
            
            data = await self._retry_fetch(self._fetch_json, url, headers)
            
            # 解析热门视频
            video_list = data.get("data", {}).get("list", [])
            
            for video_data in video_list:
                item = self._parse_video(video_data)
                if item:
                    items.append(item)
            
            # 同时抓取热搜
            hot_items = await self._fetch_hot_search()
            items.extend(hot_items)
            
        except Exception as e:
            print(f"B站API请求失败: {e}")
            items = await self._fetch_from_html()
        
        return items
    
    def _parse_video(self, data: Dict[str, Any]) -> TrendItem:
        """解析视频数据"""
        title = data.get("title", "")
        if not title:
            return None
        
        bvid = data.get("bvid", "")
        url = f"https://www.bilibili.com/video/{bvid}" if bvid else ""
        
        # 互动数据
        stat = data.get("stat", {})
        engagement = {
            "view": stat.get("view", 0),
            "like": stat.get("like", 0),
            "coin": stat.get("coin", 0),
            "favorite": stat.get("favorite", 0),
            "share": stat.get("share", 0),
            "reply": stat.get("reply", 0),
            "danmaku": stat.get("danmaku", 0),
        }
        
        # 发布时间
        pubdate = data.get("pubdate", 0)
        if pubdate:
            published_at = datetime.fromtimestamp(pubdate)
        else:
            published_at = datetime.now()
        
        # 分类
        category = data.get("tname", "")
        
        # UP主信息
        owner = data.get("owner", {})
        author = owner.get("name", "")
        
        # 描述
        desc = data.get("desc", "") or ""
        
        # 标签
        tags = ["B站", "视频"]
        if category:
            tags.append(category)
        
        return self._create_item(
            title=title,
            url=url,
            engagement=engagement,
            published_at=published_at,
            category=category or "视频",
            author=author,
            summary=desc[:200],
            tags=tags,
            raw_data={"bilibili_data": data}
        )
    
    async def _fetch_hot_search(self) -> List[TrendItem]:
        """抓取B站热搜"""
        items = []
        
        try:
            url = "https://api.bilibili.com/x/web-interface/search/square?limit=20"
            
            headers = {
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
                "Accept": "application/json, text/plain, */*",
                "Referer": "https://search.bilibili.com",
            }
            
            data = await self._fetch_json(url, headers)
            
            hot_list = data.get("data", {}).get("trending", {}).get("list", [])
            
            for hot_data in hot_list:
                title = hot_data.get("keyword", "")
                if title:
                    url = f"https://search.bilibili.com/all?keyword={title}"
                    items.append(self._create_item(
                        title=title,
                        url=url,
                        engagement={"hot_rank": hot_data.get("rank", 0)},
                        published_at=datetime.now(),
                        category="热搜",
                        tags=["B站", "热搜"],
                        raw_data={"bilibili_hot": hot_data}
                    ))
        
        except Exception as e:
            print(f"B站热搜抓取失败: {e}")
        
        return items
    
    async def _fetch_from_html(self) -> List[TrendItem]:
        """备用HTML抓取方法"""
        items = []
        
        try:
            url = "https://www.bilibili.com"
            html = await self._fetch_html(url)
            
            # 尝试从页面提取推荐视频
            # B站页面结构复杂，这里简化处理
            print("B站HTML解析需要完善实现")
            
        except Exception as e:
            print(f"B站HTML抓取也失败了: {e}")
        
        return items
