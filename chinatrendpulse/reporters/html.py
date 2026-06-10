#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ChinaTrendPulse HTML Reporter

HTML格式报告生成器
"""

from typing import List

from .base import BaseReporter
from ..core.scorer import TrendItem


class HTMLReporter(BaseReporter):
    """HTML报告生成器"""
    
    def generate(self, items: List[TrendItem], analysis: str = "") -> str:
        """
        生成HTML格式报告
        
        Args:
            items: 趋势条目列表
            analysis: AI分析摘要
            
        Returns:
            HTML格式报告内容
        """
        meta = self._get_report_metadata(items)
        
        # 生成条目HTML
        items_html = self._generate_items_html(items)
        
        # 生成统计HTML
        stats_html = self._generate_stats_html(meta)
        
        # 生成分析HTML
        analysis_html = ""
        if analysis:
            analysis_html = f"""
            <div class="analysis-section">
                <h2>🤖 AI 智能分析</h2>
                <div class="analysis-content">
                    {self._markdown_to_html(analysis)}
                </div>
            </div>
            """
        
        html = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>🔥 中国热点趋势聚合报告</title>
    <style>
        :root {{
            --primary-color: #2563eb;
            --secondary-color: #64748b;
            --bg-color: #f8fafc;
            --card-bg: #ffffff;
            --border-color: #e2e8f0;
            --text-color: #1e293b;
            --text-muted: #64748b;
        }}
        
        * {{
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }}
        
        body {{
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
            background-color: var(--bg-color);
            color: var(--text-color);
            line-height: 1.6;
        }}
        
        .container {{
            max-width: 1200px;
            margin: 0 auto;
            padding: 2rem;
        }}
        
        header {{
            text-align: center;
            padding: 2rem 0;
            margin-bottom: 2rem;
        }}
        
        header h1 {{
            font-size: 2.5rem;
            color: var(--primary-color);
            margin-bottom: 0.5rem;
        }}
        
        header .meta {{
            color: var(--text-muted);
            font-size: 0.9rem;
        }}
        
        .stats-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
            gap: 1rem;
            margin-bottom: 2rem;
        }}
        
        .stat-card {{
            background: var(--card-bg);
            border-radius: 12px;
            padding: 1.5rem;
            box-shadow: 0 1px 3px rgba(0,0,0,0.1);
        }}
        
        .stat-card h3 {{
            font-size: 0.9rem;
            color: var(--text-muted);
            margin-bottom: 0.5rem;
            text-transform: uppercase;
        }}
        
        .stat-card .value {{
            font-size: 2rem;
            font-weight: bold;
            color: var(--primary-color);
        }}
        
        .stat-card ul {{
            list-style: none;
            margin-top: 0.5rem;
        }}
        
        .stat-card li {{
            padding: 0.25rem 0;
            color: var(--text-muted);
            font-size: 0.9rem;
        }}
        
        .analysis-section {{
            background: var(--card-bg);
            border-radius: 12px;
            padding: 2rem;
            margin-bottom: 2rem;
            box-shadow: 0 1px 3px rgba(0,0,0,0.1);
        }}
        
        .analysis-section h2 {{
            color: var(--primary-color);
            margin-bottom: 1rem;
        }}
        
        .analysis-content {{
            line-height: 1.8;
        }}
        
        .analysis-content h3 {{
            margin-top: 1.5rem;
            margin-bottom: 0.5rem;
        }}
        
        .items-section {{
            margin-top: 2rem;
        }}
        
        .items-section h2 {{
            color: var(--primary-color);
            margin-bottom: 1rem;
        }}
        
        .item-card {{
            background: var(--card-bg);
            border-radius: 12px;
            padding: 1.5rem;
            margin-bottom: 1rem;
            box-shadow: 0 1px 3px rgba(0,0,0,0.1);
            transition: transform 0.2s, box-shadow 0.2s;
        }}
        
        .item-card:hover {{
            transform: translateY(-2px);
            box-shadow: 0 4px 12px rgba(0,0,0,0.15);
        }}
        
        .item-header {{
            display: flex;
            justify-content: space-between;
            align-items: flex-start;
            margin-bottom: 0.75rem;
        }}
        
        .item-title {{
            font-size: 1.2rem;
            font-weight: 600;
            color: var(--text-color);
            text-decoration: none;
            flex: 1;
        }}
        
        .item-title:hover {{
            color: var(--primary-color);
        }}
        
        .item-rank {{
            background: var(--primary-color);
            color: white;
            width: 32px;
            height: 32px;
            border-radius: 50%;
            display: flex;
            align-items: center;
            justify-content: center;
            font-weight: bold;
            margin-right: 1rem;
            flex-shrink: 0;
        }}
        
        .item-score {{
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 0.25rem 0.75rem;
            border-radius: 20px;
            font-size: 0.85rem;
            font-weight: 600;
        }}
        
        .item-meta {{
            display: flex;
            gap: 1rem;
            margin-bottom: 0.5rem;
            flex-wrap: wrap;
        }}
        
        .item-meta span {{
            color: var(--text-muted);
            font-size: 0.85rem;
        }}
        
        .item-engagement {{
            color: var(--secondary-color);
            font-size: 0.9rem;
            margin-bottom: 0.5rem;
        }}
        
        .item-summary {{
            color: var(--text-muted);
            font-size: 0.9rem;
            line-height: 1.5;
        }}
        
        .item-tags {{
            display: flex;
            gap: 0.5rem;
            margin-top: 0.75rem;
            flex-wrap: wrap;
        }}
        
        .tag {{
            background: var(--bg-color);
            color: var(--secondary-color);
            padding: 0.25rem 0.5rem;
            border-radius: 4px;
            font-size: 0.8rem;
        }}
        
        footer {{
            text-align: center;
            padding: 2rem;
            color: var(--text-muted);
            font-size: 0.85rem;
        }}
        
        footer a {{
            color: var(--primary-color);
            text-decoration: none;
        }}
        
        @media (max-width: 768px) {{
            .container {{
                padding: 1rem;
            }}
            
            header h1 {{
                font-size: 1.75rem;
            }}
            
            .item-header {{
                flex-direction: column;
            }}
            
            .item-score {{
                margin-top: 0.5rem;
            }}
        }}
    </style>
</head>
<body>
    <div class="container">
        <header>
            <h1>🔥 中国热点趋势聚合报告</h1>
            <p class="meta">生成时间: {meta['generated_at']} | 共 {meta['total_items']} 条数据</p>
        </header>
        
        {stats_html}
        
        {analysis_html}
        
        <div class="items-section">
            <h2>🔝 热门条目详情</h2>
            {items_html}
        </div>
        
        <footer>
            <p>本报告由 <a href="https://github.com/blueeagle/ChinaTrendPulse" target="_blank">ChinaTrendPulse</a> 自动生成</p>
        </footer>
    </div>
</body>
</html>"""
        
        return html
    
    def _generate_stats_html(self, meta: dict) -> str:
        """生成统计HTML"""
        sources_html = "\n".join([
            f"<li>{source}: {count} 条</li>"
            for source, count in sorted(meta['sources'].items(), key=lambda x: x[1], reverse=True)
        ])
        
        categories_html = "\n".join([
            f"<li>{category}: {count} 条</li>"
            for category, count in sorted(meta['categories'].items(), key=lambda x: x[1], reverse=True)
        ])
        
        return f"""
        <div class="stats-grid">
            <div class="stat-card">
                <h3>总条目数</h3>
                <div class="value">{meta['total_items']}</div>
            </div>
            <div class="stat-card">
                <h3>总互动量</h3>
                <div class="value">{meta['total_engagement']:,}</div>
            </div>
            <div class="stat-card">
                <h3>数据来源</h3>
                <ul>{sources_html}</ul>
            </div>
            <div class="stat-card">
                <h3>内容分类</h3>
                <ul>{categories_html}</ul>
            </div>
        </div>
        """
    
    def _generate_items_html(self, items: List[TrendItem]) -> str:
        """生成条目HTML"""
        items_html = []
        
        for i, item in enumerate(items[:50], 1):
            score = item.raw_data.get("score", 0)
            engagement_str = self._format_engagement(item.engagement)
            
            tags_html = ""
            if item.tags:
                tags_html = "\n".join([
                    f'<span class="tag">{tag}</span>'
                    for tag in item.tags
                ])
            
            author_html = f'<span>👤 {item.author}</span>' if item.author else ''
            summary_html = f'<p class="item-summary">{item.summary}</p>' if item.summary else ''
            
            items_html.append(f"""
            <div class="item-card">
                <div class="item-header">
                    <div style="display: flex; align-items: center;">
                        <span class="item-rank">{i}</span>
                        <a href="{item.url}" target="_blank" class="item-title">{item.title}</a>
                    </div>
                    <span class="item-score">{score:.4f}</span>
                </div>
                <div class="item-meta">
                    <span>📡 {item.source}</span>
                    <span>📂 {item.category}</span>
                    {author_html}
                </div>
                <div class="item-engagement">{engagement_str}</div>
                {summary_html}
                <div class="item-tags">
                    {tags_html}
                </div>
            </div>
            """)
        
        return "\n".join(items_html)
    
    def _markdown_to_html(self, text: str) -> str:
        """简单的Markdown转HTML"""
        import re
        
        # 转换标题
        text = re.sub(r'^### (.+)$', r'<h3>\1</h3>', text, flags=re.MULTILINE)
        text = re.sub(r'^## (.+)$', r'<h2>\1</h2>', text, flags=re.MULTILINE)
        text = re.sub(r'^# (.+)$', r'<h1>\1</h1>', text, flags=re.MULTILINE)
        
        # 转换粗体
        text = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', text)
        
        # 转换列表
        lines = text.split('\n')
        result = []
        in_list = False
        
        for line in lines:
            if line.strip().startswith('- '):
                if not in_list:
                    result.append('<ul>')
                    in_list = True
                result.append(f'<li>{line.strip()[2:]}</li>')
            else:
                if in_list:
                    result.append('</ul>')
                    in_list = False
                result.append(line)
        
        if in_list:
            result.append('</ul>')
        
        text = '\n'.join(result)
        
        # 转换段落
        paragraphs = text.split('\n\n')
        formatted = []
        for p in paragraphs:
            p = p.strip()
            if p and not p.startswith('<') and not p.endswith('>'):
                formatted.append(f'<p>{p}</p>')
            else:
                formatted.append(p)
        
        return '\n'.join(formatted)
