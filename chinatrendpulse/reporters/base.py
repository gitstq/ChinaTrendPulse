#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ChinaTrendPulse Base Reporter

报告生成器基类
"""

from abc import ABC, abstractmethod
from datetime import datetime
from typing import List, Dict, Any

from ..core.scorer import TrendItem


class BaseReporter(ABC):
    """报告生成器基类"""
    
    def __init__(self):
        """初始化报告生成器"""
        pass
    
    @abstractmethod
    def generate(self, items: List[TrendItem], analysis: str = "") -> str:
        """
        生成报告
        
        Args:
            items: 趋势条目列表
            analysis: AI分析摘要
            
        Returns:
            报告内容字符串
        """
        pass
    
    def _get_report_metadata(self, items: List[TrendItem]) -> Dict[str, Any]:
        """
        获取报告元数据
        
        Args:
            items: 趋势条目列表
            
        Returns:
            元数据字典
        """
        # 统计信息
        sources = {}
        categories = {}
        total_engagement = 0
        
        for item in items:
            source = item.source
            category = item.category or "general"
            
            sources[source] = sources.get(source, 0) + 1
            categories[category] = categories.get(category, 0) + 1
            total_engagement += item.total_engagement
        
        return {
            "generated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "total_items": len(items),
            "sources": sources,
            "categories": categories,
            "total_engagement": total_engagement,
        }
    
    def _format_engagement(self, engagement: Dict[str, int]) -> str:
        """
        格式化互动数据
        
        Args:
            engagement: 互动数据字典
            
        Returns:
            格式化字符串
        """
        parts = []
        
        # 定义显示顺序和标签
        labels = {
            "stars": "⭐",
            "forks": "🍴",
            "view": "👁️",
            "like": "👍",
            "voteup_count": "👍",
            "answer_count": "💬",
            "reply": "💬",
            "comment_count": "💬",
            "share": "🔄",
            "favorite": "⭐",
            "coin": "🪙",
            "danmaku": "📺",
            "hot_score": "🔥",
            "hot_rank": "📊",
        }
        
        for key, emoji in labels.items():
            if key in engagement and engagement[key] > 0:
                value = engagement[key]
                # 格式化大数字
                if value >= 10000:
                    parts.append(f"{emoji} {value/10000:.1f}万")
                else:
                    parts.append(f"{emoji} {value}")
        
        return " | ".join(parts) if parts else "暂无数据"
