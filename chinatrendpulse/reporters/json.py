#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ChinaTrendPulse JSON Reporter

JSON格式报告生成器
"""

import json
from typing import List, Dict, Any

from .base import BaseReporter
from ..core.scorer import TrendItem


class JSONReporter(BaseReporter):
    """JSON报告生成器"""
    
    def generate(self, items: List[TrendItem], analysis: str = "") -> str:
        """
        生成JSON格式报告
        
        Args:
            items: 趋势条目列表
            analysis: AI分析摘要
            
        Returns:
            JSON格式报告内容
        """
        meta = self._get_report_metadata(items)
        
        # 构建报告数据
        report_data = {
            "metadata": meta,
            "analysis": analysis,
            "items": []
        }
        
        # 转换条目数据
        for i, item in enumerate(items, 1):
            item_data = {
                "rank": i,
                "title": item.title,
                "url": item.url,
                "source": item.source,
                "category": item.category,
                "author": item.author,
                "summary": item.summary,
                "tags": item.tags,
                "engagement": item.engagement,
                "total_engagement": item.total_engagement,
                "score": item.raw_data.get("score", 0),
                "published_at": item.published_at.isoformat() if item.published_at else None,
                "age_hours": item.age_hours,
            }
            report_data["items"].append(item_data)
        
        # 生成JSON字符串
        return json.dumps(report_data, ensure_ascii=False, indent=2)
