#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ChinaTrendPulse Markdown Reporter

Markdown格式报告生成器
"""

from typing import List

from .base import BaseReporter
from ..core.scorer import TrendItem


class MarkdownReporter(BaseReporter):
    """Markdown报告生成器"""
    
    def generate(self, items: List[TrendItem], analysis: str = "") -> str:
        """
        生成Markdown格式报告
        
        Args:
            items: 趋势条目列表
            analysis: AI分析摘要
            
        Returns:
            Markdown格式报告内容
        """
        meta = self._get_report_metadata(items)
        
        lines = []
        
        # 报告标题
        lines.append("# 🔥 中国热点趋势聚合报告")
        lines.append("")
        lines.append(f"**生成时间**: {meta['generated_at']}")
        lines.append("")
        
        # 统计概览
        lines.append("## 📊 数据概览")
        lines.append("")
        lines.append(f"- **总条目数**: {meta['total_items']}")
        lines.append(f"- **总互动量**: {meta['total_engagement']:,}")
        lines.append("")
        
        # 来源分布
        lines.append("### 数据来源分布")
        lines.append("")
        for source, count in sorted(meta['sources'].items(), key=lambda x: x[1], reverse=True):
            lines.append(f"- {source}: {count} 条")
        lines.append("")
        
        # 分类分布
        lines.append("### 内容分类分布")
        lines.append("")
        for category, count in sorted(meta['categories'].items(), key=lambda x: x[1], reverse=True):
            lines.append(f"- {category}: {count} 条")
        lines.append("")
        
        # AI分析摘要
        if analysis:
            lines.append("---")
            lines.append("")
            lines.append("## 🤖 AI 智能分析")
            lines.append("")
            lines.append(analysis)
            lines.append("")
            lines.append("---")
            lines.append("")
        
        # 热门条目详情
        lines.append("## 🔝 热门条目详情")
        lines.append("")
        
        for i, item in enumerate(items[:50], 1):
            score = item.raw_data.get("score", 0)
            
            lines.append(f"### {i}. {item.title}")
            lines.append("")
            lines.append(f"- **来源**: {item.source}")
            lines.append(f"- **分类**: {item.category}")
            lines.append(f"- **评分**: {score:.4f}")
            lines.append(f"- **链接**: [{item.url}]({item.url})")
            
            if item.author:
                lines.append(f"- **作者**: {item.author}")
            
            # 互动数据
            engagement_str = self._format_engagement(item.engagement)
            lines.append(f"- **互动数据**: {engagement_str}")
            
            if item.summary:
                lines.append(f"- **摘要**: {item.summary}")
            
            if item.tags:
                tags_str = " ".join([f"`{tag}`" for tag in item.tags])
                lines.append(f"- **标签**: {tags_str}")
            
            lines.append("")
        
        # 页脚
        lines.append("---")
        lines.append("")
        lines.append("*本报告由 [ChinaTrendPulse](https://github.com/blueeagle/ChinaTrendPulse) 自动生成*")
        lines.append("")
        
        return "\n".join(lines)
