#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ChinaTrendPulse - 中国热点趋势聚合分析工具

跨平台智能研究引擎，聚合微博、知乎、B站、GitHub等中文互联网热点，
使用AI智能分析生成结构化研究报告。
"""

__version__ = "1.0.0"
__author__ = "ChinaTrendPulse Team"
__license__ = "MIT"

from .core.engine import TrendEngine
from .core.config import Config

__all__ = ["TrendEngine", "Config", "__version__"]
