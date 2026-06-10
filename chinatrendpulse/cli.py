#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ChinaTrendPulse CLI

命令行界面
"""

import asyncio
import os
import sys
from pathlib import Path

import click
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.text import Text

from . import __version__
from .core.config import Config
from .core.engine import TrendEngine


console = Console()


@click.group()
@click.version_option(version=__version__, prog_name="chinatrendpulse")
@click.option("--config", "-c", type=click.Path(), help="配置文件路径")
@click.pass_context
def cli(ctx, config):
    """
    🔥 ChinaTrendPulse - 中国热点趋势聚合分析工具
    
    跨平台智能研究引擎，聚合微博、知乎、B站、GitHub等中文互联网热点，
    使用AI智能分析生成结构化研究报告。
    
    示例:
        chinatrendpulse run                    # 运行完整分析
        chinatrendpulse run --format html      # 生成HTML报告
        chinatrendpulse config                 # 查看当前配置
        chinatrendpulse config --init          # 初始化配置文件
    """
    # 确保上下文对象存在
    ctx.ensure_object(dict)
    
    # 加载配置
    if config and Path(config).exists():
        ctx.obj["config"] = Config.from_file(config)
    else:
        ctx.obj["config"] = Config.from_env()


@cli.command()
@click.option("--format", "-f", type=click.Choice(["markdown", "html", "json"]), 
              default="markdown", help="报告输出格式")
@click.option("--output", "-o", type=click.Path(), help="输出目录")
@click.option("--sources", "-s", multiple=True, 
              type=click.Choice(["weibo", "zhihu", "bilibili", "github"]),
              help="指定数据源（可多次使用）")
@click.option("--max-items", "-n", type=int, default=50, help="最大条目数")
@click.option("--no-ai", is_flag=True, help="跳过AI分析")
@click.pass_context
def run(ctx, format, output, sources, max_items, no_ai):
    """
    🚀 运行热点趋势分析
    
    抓取各平台热点数据，进行智能评分和AI分析，生成结构化报告。
    """
    config = ctx.obj["config"]
    
    # 应用命令行参数
    if output:
        config.output.output_dir = output
    config.output.format = format
    config.output.max_items = max_items
    
    # 指定数据源
    if sources:
        for name in config.sources:
            config.sources[name].enabled = name in sources
    
    # 禁用AI
    if no_ai:
        config.ai.api_key = ""
    
    # 检查API密钥
    if not config.ai.api_key and not no_ai:
        console.print(Panel(
            "[yellow]警告: 未设置AI API密钥，将跳过AI分析。\n"
            "可通过环境变量 CTP_AI_API_KEY 设置，或使用 --no-ai 跳过。[/yellow]",
            title="配置提示",
            border_style="yellow"
        ))
    
    # 创建引擎并运行
    engine = TrendEngine(config)
    
    try:
        report_path = asyncio.run(engine.run(format))
        
        if report_path:
            console.print(f"\n[bold green]✅ 报告已生成: {report_path}[/bold green]")
        else:
            console.print("\n[bold red]❌ 报告生成失败[/bold red]")
            sys.exit(1)
            
    except KeyboardInterrupt:
        console.print("\n[yellow]⚠️ 操作已取消[/yellow]")
        sys.exit(130)
    except Exception as e:
        console.print(f"\n[bold red]❌ 错误: {e}[/bold red]")
        sys.exit(1)


@cli.command()
@click.option("--init", is_flag=True, help="初始化配置文件")
@click.option("--path", type=click.Path(), default="./config.yaml", help="配置文件路径")
@click.pass_context
def config(ctx, init, path):
    """
    ⚙️ 查看和管理配置
    
    显示当前配置或初始化配置文件模板。
    """
    if init:
        # 初始化配置文件
        default_config = Config()
        default_config.save(path)
        console.print(f"[bold green]✅ 配置文件已创建: {path}[/bold green]")
        console.print("\n[yellow]请编辑配置文件，设置您的API密钥和其他选项。[/yellow]")
        return
    
    # 显示当前配置
    config = ctx.obj["config"]
    
    table = Table(title="当前配置", show_header=True, header_style="bold magenta")
    table.add_column("配置项", style="cyan")
    table.add_column("值", style="green")
    
    # 数据源配置
    table.add_row("数据源", "")
    for name, source in config.sources.items():
        status = "[green]✓[/green]" if source.enabled else "[red]✗[/red]"
        table.add_row(f"  {name}", f"{status} (权重: {source.weight})")
    
    # AI配置
    table.add_row("AI模型", config.ai.model)
    table.add_row("AI API密钥", "[green]已设置[/green]" if config.ai.api_key else "[red]未设置[/red]")
    
    # 输出配置
    table.add_row("输出格式", config.output.format)
    table.add_row("输出目录", config.output.output_dir)
    table.add_row("最大条目数", str(config.output.max_items))
    
    # 全局配置
    table.add_row("并发请求数", str(config.concurrent_requests))
    table.add_row("日志级别", config.log_level)
    
    console.print(table)
    
    console.print("\n[yellow]提示: 使用 `chinatrendpulse config --init` 创建配置文件模板[/yellow]")


@cli.command()
@click.pass_context
def sources(ctx):
    """
    📡 查看可用数据源
    
    显示所有支持的数据源及其状态。
    """
    config = ctx.obj["config"]
    
    table = Table(title="可用数据源", show_header=True, header_style="bold magenta")
    table.add_column("数据源", style="cyan")
    table.add_column("状态", style="green")
    table.add_column("权重", style="yellow")
    table.add_column("说明", style="white")
    
    descriptions = {
        "weibo": "微博热搜榜",
        "zhihu": "知乎热榜",
        "bilibili": "B站热门视频和热搜",
        "github": "GitHub Trending项目",
    }
    
    for name, source in config.sources.items():
        status = "[green]已启用[/green]" if source.enabled else "[red]已禁用[/red]"
        table.add_row(
            name,
            status,
            str(source.weight),
            descriptions.get(name, "")
        )
    
    console.print(table)


@cli.command()
@click.argument("query")
@click.option("--source", type=click.Choice(["weibo", "zhihu", "bilibili", "github"]),
              help="指定数据源")
@click.pass_context
def search(ctx, query, source):
    """
    🔍 搜索热点内容
    
    在指定数据源中搜索相关内容。
    
    示例:
        chinatrendpulse search "AI" --source github
    """
    console.print(f"[yellow]搜索功能开发中... 查询: {query}[/yellow]")
    if source:
        console.print(f"数据源: {source}")


def main():
    """CLI入口点"""
    cli()


if __name__ == "__main__":
    main()
