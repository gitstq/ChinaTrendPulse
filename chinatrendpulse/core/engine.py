#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ChinaTrendPulse Engine Module

核心引擎，协调数据抓取、评分和报告生成
"""

import asyncio
import json
import logging
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Any

from rich.console import Console
from rich.progress import Progress, SpinnerColumn, TextColumn

from .config import Config
from .scorer import TrendScorer, TrendItem
from ..fetchers.base import BaseFetcher
from ..fetchers.github import GitHubFetcher
from ..fetchers.zhihu import ZhihuFetcher
from ..fetchers.weibo import WeiboFetcher
from ..fetchers.bilibili import BilibiliFetcher
from ..ai.analyzer import AIAnalyzer
from ..reporters.markdown import MarkdownReporter
from ..reporters.html import HTMLReporter
from ..reporters.json import JSONReporter


console = Console()


class TrendEngine:
    """趋势分析引擎"""
    
    def __init__(self, config: Optional[Config] = None):
        """
        初始化引擎
        
        Args:
            config: 配置对象，如未提供则使用默认配置
        """
        self.config = config or Config()
        self.scorer = TrendScorer(self.config.scoring_weights)
        self.analyzer = AIAnalyzer(self.config.ai)
        self.fetchers: Dict[str, BaseFetcher] = {}
        self.logger = self._setup_logger()
        
        # 注册数据源
        self._register_fetchers()
    
    def _setup_logger(self) -> logging.Logger:
        """配置日志记录器"""
        logger = logging.getLogger("chinatrendpulse")
        logger.setLevel(getattr(logging, self.config.log_level.upper(), logging.INFO))
        
        if not logger.handlers:
            handler = logging.StreamHandler()
            formatter = logging.Formatter(
                "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
            )
            handler.setFormatter(formatter)
            logger.addHandler(handler)
        
        return logger
    
    def _register_fetchers(self) -> None:
        """注册数据抓取器"""
        fetcher_classes = {
            "github": GitHubFetcher,
            "zhihu": ZhihuFetcher,
            "weibo": WeiboFetcher,
            "bilibili": BilibiliFetcher,
        }
        
        for name, fetcher_class in fetcher_classes.items():
            if name in self.config.sources and self.config.sources[name].enabled:
                self.fetchers[name] = fetcher_class(self.config.sources[name])
                self.logger.info(f"已注册数据源: {name}")
    
    async def fetch_all(self) -> List[TrendItem]:
        """
        并发抓取所有启用数据源的数据
        
        Returns:
            合并后的趋势条目列表
        """
        all_items = []
        
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console,
        ) as progress:
            
            tasks = []
            for name, fetcher in self.fetchers.items():
                task = progress.add_task(f"正在抓取 {name}...", total=None)
                tasks.append(self._fetch_with_progress(fetcher, task, progress))
            
            results = await asyncio.gather(*tasks, return_exceptions=True)
            
            for name, result in zip(self.fetchers.keys(), results):
                if isinstance(result, Exception):
                    self.logger.error(f"抓取 {name} 失败: {result}")
                else:
                    all_items.extend(result)
                    self.logger.info(f"从 {name} 获取 {len(result)} 条数据")
        
        return all_items
    
    async def _fetch_with_progress(
        self, 
        fetcher: BaseFetcher, 
        task_id: int, 
        progress: Progress
    ) -> List[TrendItem]:
        """带进度显示的抓取"""
        try:
            items = await fetcher.fetch()
            progress.update(task_id, description=f"[green]✓ {fetcher.name} 完成 ({len(items)} 条)")
            return items
        except Exception as e:
            progress.update(task_id, description=f"[red]✗ {fetcher.name} 失败")
            raise e
    
    def score_items(self, items: List[TrendItem]) -> List[TrendItem]:
        """
        对趋势条目进行评分排序
        
        Args:
            items: 趋势条目列表
            
        Returns:
            评分排序后的条目列表
        """
        self.logger.info(f"开始对 {len(items)} 条数据进行评分...")
        ranked = self.scorer.rank_items(items)
        self.logger.info("评分完成")
        return ranked
    
    async def generate_analysis(self, items: List[TrendItem]) -> str:
        """
        使用AI生成分析报告
        
        Args:
            items: 趋势条目列表
            
        Returns:
            AI生成的分析摘要
        """
        if not self.config.ai.api_key:
            self.logger.warning("未配置AI API密钥，跳过AI分析")
            return ""
        
        self.logger.info("正在生成AI分析...")
        
        # 准备分析数据
        top_items = items[:20]  # 取前20条进行分析
        analysis_data = []
        for item in top_items:
            analysis_data.append({
                "title": item.title,
                "source": item.source,
                "category": item.category,
                "engagement": item.total_engagement,
                "score": item.raw_data.get("score", 0),
            })
        
        try:
            analysis = await self.analyzer.analyze_trends(analysis_data)
            self.logger.info("AI分析完成")
            return analysis
        except Exception as e:
            self.logger.error(f"AI分析失败: {e}")
            return ""
    
    def generate_report(
        self, 
        items: List[TrendItem], 
        analysis: str = "",
        output_format: Optional[str] = None
    ) -> str:
        """
        生成报告
        
        Args:
            items: 趋势条目列表
            analysis: AI分析摘要
            output_format: 输出格式
            
        Returns:
            报告文件路径
        """
        output_format = output_format or self.config.output.format
        
        # 创建输出目录
        output_dir = Path(self.config.output.output_dir)
        output_dir.mkdir(parents=True, exist_ok=True)
        
        # 生成文件名
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"chinatrendpulse_report_{timestamp}"
        
        # 选择报告生成器
        if output_format == "html":
            reporter = HTMLReporter()
            filepath = output_dir / f"{filename}.html"
        elif output_format == "json":
            reporter = JSONReporter()
            filepath = output_dir / f"{filename}.json"
        else:
            reporter = MarkdownReporter()
            filepath = output_dir / f"{filename}.md"
        
        # 生成报告
        self.logger.info(f"正在生成 {output_format} 报告...")
        report_content = reporter.generate(items, analysis)
        
        # 保存报告
        with open(filepath, "w", encoding="utf-8") as f:
            f.write(report_content)
        
        self.logger.info(f"报告已保存: {filepath}")
        return str(filepath)
    
    async def run(self, output_format: Optional[str] = None) -> str:
        """
        执行完整的分析流程
        
        Args:
            output_format: 输出格式
            
        Returns:
            报告文件路径
        """
        console.print("\n[bold blue]🚀 ChinaTrendPulse 开始运行[/bold blue]\n")
        
        # 1. 抓取数据
        console.print("[bold]📡 阶段 1: 数据抓取[/bold]")
        items = await self.fetch_all()
        console.print(f"[green]共获取 {len(items)} 条数据[/green]\n")
        
        if not items:
            console.print("[red]未获取到任何数据，请检查数据源配置[/red]")
            return ""
        
        # 2. 评分排序
        console.print("[bold]📊 阶段 2: 智能评分[/bold]")
        ranked_items = self.score_items(items)
        console.print(f"[green]评分完成，最高分: {ranked_items[0].raw_data.get('score', 0):.4f}[/green]\n")
        
        # 3. AI分析
        console.print("[bold]🤖 阶段 3: AI 智能分析[/bold]")
        analysis = await self.generate_analysis(ranked_items)
        if analysis:
            console.print("[green]AI分析完成[/green]\n")
        else:
            console.print("[yellow]跳过AI分析[/yellow]\n")
        
        # 4. 生成报告
        console.print("[bold]📝 阶段 4: 生成报告[/bold]")
        report_path = self.generate_report(ranked_items, analysis, output_format)
        console.print(f"[green]报告已生成: {report_path}[/green]\n")
        
        # 5. 统计信息
        console.print("[bold]📈 统计信息[/bold]")
        distribution = self.scorer.get_category_distribution(ranked_items)
        for category, count in sorted(distribution.items(), key=lambda x: x[1], reverse=True):
            console.print(f"  {category}: {count} 条")
        
        console.print(f"\n[bold green]✨ 分析完成！[/bold green]")
        
        return report_path
