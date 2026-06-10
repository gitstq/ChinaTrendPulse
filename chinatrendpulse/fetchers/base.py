#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ChinaTrendPulse Base Fetcher

数据抓取器基类
"""

import asyncio
import aiohttp
from abc import ABC, abstractmethod
from datetime import datetime
from typing import List, Dict, Any, Optional

from ..core.config import SourceConfig
from ..core.scorer import TrendItem


class BaseFetcher(ABC):
    """数据抓取器基类"""
    
    def __init__(self, config: SourceConfig):
        """
        初始化抓取器
        
        Args:
            config: 数据源配置
        """
        self.config = config
        self.name = self.__class__.__name__.replace("Fetcher", "").lower()
    
    @abstractmethod
    async def fetch(self) -> List[TrendItem]:
        """
        抓取数据
        
        Returns:
            趋势条目列表
        """
        pass
    
    async def _fetch_json(self, url: str, headers: Optional[Dict[str, str]] = None) -> Dict[str, Any]:
        """
        发送HTTP GET请求获取JSON数据
        
        Args:
            url: 请求URL
            headers: 请求头
            
        Returns:
            JSON响应数据
        """
        default_headers = {
            "User-Agent": "ChinaTrendPulse/1.0 (Research Tool)",
            "Accept": "application/json",
        }
        if headers:
            default_headers.update(headers)
        
        async with aiohttp.ClientSession() as session:
            async with session.get(
                url, 
                headers=default_headers, 
                timeout=aiohttp.ClientTimeout(total=self.config.timeout)
            ) as response:
                response.raise_for_status()
                return await response.json()
    
    async def _fetch_html(self, url: str, headers: Optional[Dict[str, str]] = None) -> str:
        """
        发送HTTP GET请求获取HTML数据
        
        Args:
            url: 请求URL
            headers: 请求头
            
        Returns:
            HTML响应文本
        """
        default_headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.0",
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        }
        if headers:
            default_headers.update(headers)
        
        async with aiohttp.ClientSession() as session:
            async with session.get(
                url, 
                headers=default_headers, 
                timeout=aiohttp.ClientTimeout(total=self.config.timeout)
            ) as response:
                response.raise_for_status()
                return await response.text()
    
    def _create_item(
        self,
        title: str,
        url: str,
        engagement: Dict[str, int],
        published_at: Optional[datetime] = None,
        category: str = "general",
        author: str = "",
        summary: str = "",
        tags: Optional[List[str]] = None,
        raw_data: Optional[Dict[str, Any]] = None
    ) -> TrendItem:
        """
        创建趋势条目
        
        Args:
            title: 标题
            url: 链接
            engagement: 互动数据
            published_at: 发布时间
            category: 分类
            author: 作者
            summary: 摘要
            tags: 标签
            raw_data: 原始数据
            
        Returns:
            趋势条目对象
        """
        return TrendItem(
            title=title,
            url=url,
            source=self.name,
            engagement=engagement,
            published_at=published_at or datetime.now(),
            category=category,
            author=author,
            summary=summary,
            tags=tags or [],
            raw_data=raw_data or {}
        )
    
    async def _retry_fetch(self, fetch_func, *args, **kwargs) -> Any:
        """
        带重试机制的抓取
        
        Args:
            fetch_func: 抓取函数
            *args, **kwargs: 函数参数
            
        Returns:
            抓取结果
        """
        last_exception = None
        
        for attempt in range(self.config.retry_count):
            try:
                # 请求间隔控制
                if attempt > 0:
                    await asyncio.sleep(self.config.rate_limit * (attempt + 1))
                
                return await fetch_func(*args, **kwargs)
            except Exception as e:
                last_exception = e
                continue
        
        raise last_exception
