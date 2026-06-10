#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ChinaTrendPulse Scoring Module

趋势评分算法，基于多维度权重计算热点排名
"""

import math
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any
from dataclasses import dataclass


@dataclass
class TrendItem:
    """趋势条目数据类"""
    title: str
    url: str
    source: str
    engagement: Dict[str, int]  # 互动数据（点赞、评论、转发等）
    published_at: datetime
    category: str = "general"
    author: str = ""
    summary: str = ""
    tags: List[str] = None
    raw_data: Dict[str, Any] = None
    
    def __post_init__(self):
        if self.tags is None:
            self.tags = []
        if self.raw_data is None:
            self.raw_data = {}
    
    @property
    def total_engagement(self) -> int:
        """计算总互动量"""
        return sum(self.engagement.values())
    
    @property
    def age_hours(self) -> float:
        """计算内容年龄（小时）"""
        delta = datetime.now() - self.published_at
        return delta.total_seconds() / 3600


class TrendScorer:
    """趋势评分器"""
    
    # 来源可靠性评分（0-1）
    SOURCE_RELIABILITY = {
        "github": 0.95,
        "zhihu": 0.90,
        "weibo": 0.75,
        "bilibili": 0.80,
        "hackernews": 0.92,
        "reddit": 0.70,
    }
    
    # 时效性衰减参数
    HALF_LIFE_HOURS = 24  # 半衰期（小时）
    
    def __init__(self, weights: Optional[Dict[str, float]] = None):
        """
        初始化评分器
        
        Args:
            weights: 评分权重配置
        """
        self.weights = weights or {
            "engagement": 0.35,
            "recency": 0.25,
            "source_reliability": 0.20,
            "content_quality": 0.20,
        }
    
    def calculate_engagement_score(self, item: TrendItem) -> float:
        """
        计算互动量评分
        
        使用对数缩放处理不同量级的互动数据，
        避免单一高互动条目垄断排名
        """
        total = item.total_engagement
        if total <= 0:
            return 0.0
        
        # 对数缩放 + 归一化
        score = math.log10(total + 1) / 6.0  # 假设最大约100万互动
        return min(score, 1.0)
    
    def calculate_recency_score(self, item: TrendItem) -> float:
        """
        计算时效性评分
        
        使用指数衰减模型，内容越新评分越高
        """
        age = item.age_hours
        if age < 0:
            age = 0
        
        # 指数衰减: score = 2^(-age/half_life)
        score = math.pow(2, -age / self.HALF_LIFE_HOURS)
        return score
    
    def calculate_source_score(self, item: TrendItem) -> float:
        """计算来源可靠性评分"""
        return self.SOURCE_RELIABILITY.get(item.source, 0.5)
    
    def calculate_quality_score(self, item: TrendItem) -> float:
        """
        计算内容质量评分
        
        基于标题长度、是否有摘要、标签数量等启发式指标
        """
        score = 0.5  # 基础分
        
        # 标题质量
        title_len = len(item.title)
        if 10 <= title_len <= 100:
            score += 0.2
        elif title_len > 100:
            score += 0.1
        
        # 有摘要加分
        if item.summary and len(item.summary) > 20:
            score += 0.15
        
        # 有标签加分
        if item.tags:
            score += min(len(item.tags) * 0.05, 0.15)
        
        return min(score, 1.0)
    
    def calculate_final_score(self, item: TrendItem) -> float:
        """
        计算最终综合评分
        
        加权求和各维度评分
        """
        engagement_score = self.calculate_engagement_score(item)
        recency_score = self.calculate_recency_score(item)
        source_score = self.calculate_source_score(item)
        quality_score = self.calculate_quality_score(item)
        
        final_score = (
            self.weights["engagement"] * engagement_score +
            self.weights["recency"] * recency_score +
            self.weights["source_reliability"] * source_score +
            self.weights["content_quality"] * quality_score
        )
        
        return round(final_score, 4)
    
    def rank_items(self, items: List[TrendItem]) -> List[TrendItem]:
        """
        对趋势条目进行评分排序
        
        Returns:
            按评分降序排列的条目列表
        """
        # 计算每个条目的评分
        scored_items = []
        for item in items:
            item.raw_data["score"] = self.calculate_final_score(item)
            scored_items.append(item)
        
        # 按评分降序排序
        scored_items.sort(key=lambda x: x.raw_data["score"], reverse=True)
        
        return scored_items
    
    def get_top_items(self, items: List[TrendItem], n: int = 10) -> List[TrendItem]:
        """获取排名前N的条目"""
        ranked = self.rank_items(items)
        return ranked[:n]
    
    def get_category_distribution(self, items: List[TrendItem]) -> Dict[str, int]:
        """获取分类分布统计"""
        distribution = {}
        for item in items:
            category = item.category or "general"
            distribution[category] = distribution.get(category, 0) + 1
        return distribution
