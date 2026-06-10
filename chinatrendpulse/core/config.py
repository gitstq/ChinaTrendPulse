#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ChinaTrendPulse Configuration Module

配置管理，支持配置文件和环境变量
"""

import os
import yaml
from pathlib import Path
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field, asdict


@dataclass
class SourceConfig:
    """数据源配置"""
    enabled: bool = True
    weight: float = 1.0
    timeout: int = 30
    retry_count: int = 3
    rate_limit: float = 1.0  # 请求间隔（秒）


@dataclass
class AIConfig:
    """AI模型配置"""
    api_key: str = ""
    model: str = "glm-5.1"
    base_url: str = "https://open.bigmodel.cn/api/paas/v4/"
    temperature: float = 0.7
    max_tokens: int = 4096
    timeout: int = 60


@dataclass
class OutputConfig:
    """输出配置"""
    format: str = "markdown"  # markdown, html, json
    output_dir: str = "./output"
    max_items: int = 50
    include_summary: bool = True
    include_details: bool = True


@dataclass
class Config:
    """主配置类"""
    
    # 数据源配置
    sources: Dict[str, SourceConfig] = field(default_factory=lambda: {
        "weibo": SourceConfig(enabled=True, weight=1.2, timeout=30),
        "zhihu": SourceConfig(enabled=True, weight=1.0, timeout=30),
        "bilibili": SourceConfig(enabled=True, weight=0.9, timeout=30),
        "github": SourceConfig(enabled=True, weight=1.1, timeout=30),
        "hackernews": SourceConfig(enabled=False, weight=0.8, timeout=30),
        "reddit": SourceConfig(enabled=False, weight=0.8, timeout=30),
    })
    
    # AI配置
    ai: AIConfig = field(default_factory=AIConfig)
    
    # 输出配置
    output: OutputConfig = field(default_factory=OutputConfig)
    
    # 评分配置
    scoring_weights: Dict[str, float] = field(default_factory=lambda: {
        "engagement": 0.35,      # 互动量权重
        "recency": 0.25,         # 时效性权重
        "source_reliability": 0.20,  # 来源可靠性权重
        "content_quality": 0.20,     # 内容质量权重
    })
    
    # 全局配置
    concurrent_requests: int = 5
    request_timeout: int = 30
    cache_ttl: int = 300  # 缓存时间（秒）
    log_level: str = "INFO"
    
    @classmethod
    def from_file(cls, config_path: str) -> "Config":
        """从YAML配置文件加载配置"""
        path = Path(config_path)
        if not path.exists():
            raise FileNotFoundError(f"配置文件不存在: {config_path}")
        
        with open(path, "r", encoding="utf-8") as f:
            data = yaml.safe_load(f)
        
        return cls.from_dict(data)
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Config":
        """从字典创建配置"""
        config = cls()
        
        # 加载数据源配置
        if "sources" in data:
            for name, source_data in data["sources"].items():
                if name in config.sources:
                    for key, value in source_data.items():
                        if hasattr(config.sources[name], key):
                            setattr(config.sources[name], key, value)
        
        # 加载AI配置
        if "ai" in data:
            for key, value in data["ai"].items():
                if hasattr(config.ai, key):
                    setattr(config.ai, key, value)
        
        # 加载输出配置
        if "output" in data:
            for key, value in data["output"].items():
                if hasattr(config.output, key):
                    setattr(config.output, key, value)
        
        # 加载评分权重
        if "scoring_weights" in data:
            config.scoring_weights.update(data["scoring_weights"])
        
        # 加载全局配置
        for key in ["concurrent_requests", "request_timeout", "cache_ttl", "log_level"]:
            if key in data:
                setattr(config, key, data[key])
        
        return config
    
    @classmethod
    def from_env(cls) -> "Config":
        """从环境变量加载配置"""
        config = cls()
        
        # AI配置
        if api_key := os.getenv("CTP_AI_API_KEY"):
            config.ai.api_key = api_key
        if model := os.getenv("CTP_AI_MODEL"):
            config.ai.model = model
        if base_url := os.getenv("CTP_AI_BASE_URL"):
            config.ai.base_url = base_url
        
        # 输出配置
        if output_dir := os.getenv("CTP_OUTPUT_DIR"):
            config.output.output_dir = output_dir
        if output_format := os.getenv("CTP_OUTPUT_FORMAT"):
            config.output.format = output_format
        
        # 全局配置
        if log_level := os.getenv("CTP_LOG_LEVEL"):
            config.log_level = log_level
        
        return config
    
    def to_dict(self) -> Dict[str, Any]:
        """转换为字典"""
        return {
            "sources": {name: asdict(source) for name, source in self.sources.items()},
            "ai": asdict(self.ai),
            "output": asdict(self.output),
            "scoring_weights": self.scoring_weights,
            "concurrent_requests": self.concurrent_requests,
            "request_timeout": self.request_timeout,
            "cache_ttl": self.cache_ttl,
            "log_level": self.log_level,
        }
    
    def save(self, config_path: str) -> None:
        """保存配置到文件"""
        path = Path(config_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        
        with open(path, "w", encoding="utf-8") as f:
            yaml.dump(self.to_dict(), f, allow_unicode=True, default_flow_style=False)
    
    def get_enabled_sources(self) -> List[str]:
        """获取启用的数据源列表"""
        return [name for name, source in self.sources.items() if source.enabled]
