#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Tests for Reporters
"""

import unittest
from datetime import datetime

from chinatrendpulse.core.scorer import TrendItem
from chinatrendpulse.reporters.markdown import MarkdownReporter
from chinatrendpulse.reporters.html import HTMLReporter
from chinatrendpulse.reporters.json import JSONReporter


class TestReporters(unittest.TestCase):
    """测试报告生成器"""
    
    def setUp(self):
        """设置测试数据"""
        self.items = [
            TrendItem(
                title="测试标题1",
                url="https://example.com/1",
                source="github",
                engagement={"stars": 1000, "forks": 100},
                published_at=datetime.now(),
                category="python",
                author="testuser",
                summary="这是一个测试摘要",
                tags=["python", "ai"],
            ),
            TrendItem(
                title="测试标题2",
                url="https://example.com/2",
                source="zhihu",
                engagement={"voteup_count": 500, "comment_count": 50},
                published_at=datetime.now(),
                category="科技",
                summary="另一个测试摘要",
                tags=["科技", "ai"],
            ),
        ]
        
        # 设置评分
        for i, item in enumerate(self.items):
            item.raw_data["score"] = 0.8 - i * 0.1
    
    def test_markdown_reporter(self):
        """测试Markdown报告生成"""
        reporter = MarkdownReporter()
        report = reporter.generate(self.items, "测试分析")
        
        self.assertIn("# 🔥 中国热点趋势聚合报告", report)
        self.assertIn("测试标题1", report)
        self.assertIn("测试分析", report)
        self.assertIn("github", report)
    
    def test_html_reporter(self):
        """测试HTML报告生成"""
        reporter = HTMLReporter()
        report = reporter.generate(self.items, "测试分析")
        
        self.assertIn("<!DOCTYPE html>", report)
        self.assertIn("测试标题1", report)
        self.assertIn("测试分析", report)
        self.assertIn("<html", report)
    
    def test_json_reporter(self):
        """测试JSON报告生成"""
        reporter = JSONReporter()
        report = reporter.generate(self.items)
        
        import json
        data = json.loads(report)
        
        self.assertIn("metadata", data)
        self.assertIn("items", data)
        self.assertEqual(len(data["items"]), 2)
        self.assertEqual(data["items"][0]["title"], "测试标题1")


if __name__ == "__main__":
    unittest.main()
