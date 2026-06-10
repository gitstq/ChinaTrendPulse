#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Tests for Config
"""

import os
import tempfile
import unittest
from pathlib import Path

from chinatrendpulse.core.config import Config, SourceConfig, AIConfig, OutputConfig


class TestConfig(unittest.TestCase):
    """测试Config"""
    
    def test_default_config(self):
        """测试默认配置"""
        config = Config()
        
        self.assertIn("github", config.sources)
        self.assertIn("zhihu", config.sources)
        self.assertIn("weibo", config.sources)
        self.assertIn("bilibili", config.sources)
        
        self.assertTrue(config.sources["github"].enabled)
    
    def test_source_config(self):
        """测试SourceConfig"""
        source = SourceConfig(
            enabled=True,
            weight=1.5,
            timeout=60,
        )
        
        self.assertTrue(source.enabled)
        self.assertEqual(source.weight, 1.5)
        self.assertEqual(source.timeout, 60)
    
    def test_from_env(self):
        """测试从环境变量加载"""
        os.environ["CTP_AI_API_KEY"] = "test_key"
        os.environ["CTP_OUTPUT_DIR"] = "/test/output"
        
        config = Config.from_env()
        
        self.assertEqual(config.ai.api_key, "test_key")
        self.assertEqual(config.output.output_dir, "/test/output")
        
        # 清理环境变量
        del os.environ["CTP_AI_API_KEY"]
        del os.environ["CTP_OUTPUT_DIR"]
    
    def test_get_enabled_sources(self):
        """测试获取启用的数据源"""
        config = Config()
        
        # 禁用一些数据源
        config.sources["weibo"].enabled = False
        
        enabled = config.get_enabled_sources()
        
        self.assertIn("github", enabled)
        self.assertIn("zhihu", enabled)
        self.assertNotIn("weibo", enabled)
        self.assertIn("bilibili", enabled)


if __name__ == "__main__":
    unittest.main()
