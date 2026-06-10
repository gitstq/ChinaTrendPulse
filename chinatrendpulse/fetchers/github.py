#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
GitHub Trending Fetcher

GitHub热门项目抓取器
"""

from datetime import datetime, timedelta
from typing import List, Dict, Any

from .base import BaseFetcher
from ..core.scorer import TrendItem


class GitHubFetcher(BaseFetcher):
    """GitHub热门项目抓取器"""
    
    def __init__(self, config):
        super().__init__(config)
        self.name = "github"
        self.api_base = "https://api.github.com"
    
    async def fetch(self) -> List[TrendItem]:
        """
        抓取GitHub热门项目
        
        Returns:
            趋势条目列表
        """
        items = []
        
        # 抓取不同时间范围的Trending项目
        time_ranges = ["daily", "weekly"]
        
        for time_range in time_ranges:
            try:
                # 使用GitHub Search API获取热门仓库
                # 按星标数排序，最近创建或更新的
                query = self._build_search_query(time_range)
                url = f"{self.api_base}/search/repositories?q={query}&sort=stars&order=desc&per_page=30"
                
                data = await self._retry_fetch(self._fetch_json, url)
                
                for repo in data.get("items", []):
                    item = self._parse_repo(repo, time_range)
                    if item:
                        items.append(item)
                
            except Exception as e:
                # 如果API失败，使用备用方法
                print(f"GitHub API请求失败，使用备用方法: {e}")
                backup_items = await self._fetch_from_html(time_range)
                items.extend(backup_items)
        
        return items
    
    def _build_search_query(self, time_range: str) -> str:
        """构建搜索查询"""
        date = datetime.now()
        
        if time_range == "daily":
            date = date - timedelta(days=1)
        elif time_range == "weekly":
            date = date - timedelta(days=7)
        elif time_range == "monthly":
            date = date - timedelta(days=30)
        
        date_str = date.strftime("%Y-%m-%d")
        return f"created:>{date_str}"
    
    def _parse_repo(self, repo: Dict[str, Any], time_range: str) -> TrendItem:
        """解析仓库数据"""
        title = repo.get("full_name", "")
        url = repo.get("html_url", "")
        description = repo.get("description", "") or ""
        
        # 互动数据
        engagement = {
            "stars": repo.get("stargazers_count", 0),
            "forks": repo.get("forks_count", 0),
            "watchers": repo.get("watchers_count", 0),
            "open_issues": repo.get("open_issues_count", 0),
        }
        
        # 发布时间
        created_at = repo.get("created_at", "")
        try:
            published_at = datetime.fromisoformat(created_at.replace("Z", "+00:00"))
        except:
            published_at = datetime.now()
        
        # 语言作为分类
        language = repo.get("language", "")
        category = language.lower() if language else "general"
        
        # 标签
        topics = repo.get("topics", [])
        tags = topics[:5] if topics else []
        if language and language not in tags:
            tags.append(language)
        
        return self._create_item(
            title=title,
            url=url,
            engagement=engagement,
            published_at=published_at,
            category=category,
            author=repo.get("owner", {}).get("login", ""),
            summary=description[:200],
            tags=tags,
            raw_data={
                "repo": repo,
                "time_range": time_range,
            }
        )
    
    async def _fetch_from_html(self, time_range: str) -> List[TrendItem]:
        """
        从GitHub Trending HTML页面抓取（备用方法）
        
        注意：由于GitHub Trending页面结构可能变化，
        此方法作为API不可用时的降级方案
        """
        items = []
        
        try:
            url = f"https://github.com/trending?since={time_range}"
            html = await self._fetch_html(url)
            
            # 简单的HTML解析（实际实现需要更完善的解析）
            # 这里返回空列表，实际使用时需要完善
            print("HTML解析方法需要完善实现")
            
        except Exception as e:
            print(f"HTML抓取也失败了: {e}")
        
        return items
