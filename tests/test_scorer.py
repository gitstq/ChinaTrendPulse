#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Tests for TrendScorer
"""

import unittest
from datetime import datetime, timedelta

from chinatrendpulse.core.scorer import TrendScorer, TrendItem


class TestTrendScorer(unittest.TestCase):
    """测试TrendScorer"""
    
    def setUp(self):
        """设置测试环境"""
        self.scorer = TrendScorer()
    
    def test_create_item(self):
        """测试创建TrendItem"""
        item = TrendItem(
            title="测试标题",
            url="https://example.com",
            source="github",
            engagement={"stars": 100, "forks": 50},
            published_at=datetime.now(),
        )
        
        self.assertEqual(item.title, "测试标题")
        self.assertEqual(item.total_engagement, 150)
    
    def test_engagement_score(self):
        """测试互动量评分"""
        item = TrendItem(
            title="测试",
            url="https://example.com",
            source="github",
            engagement={"stars": 1000000},
            published_at=datetime.now(),
        )
        
        score = self.scorer.calculate_engagement_score(item)
        self.assertGreater(score, 0)
        self.assertLessEqual(score, 1.0)
    
    def test_recency_score(self):
        """测试时效性评分"""
        # 新内容
        new_item = TrendItem(
            title="新内容",
            url="https://example.com",
            source="github",
            engagement={},
            published_at=datetime.now(),
        )
        
        # 旧内容
        old_item = TrendItem(
            title="旧内容",
            url="https://example.com",
            source="github",
            engagement={},
            published_at=datetime.now() - timedelta(days=7),
        )
        
        new_score = self.scorer.calculate_recency_score(new_item)
        old_score = self.scorer.calculate_recency_score(old_item)
        
        self.assertGreater(new_score, old_score)
    
    def test_rank_items(self):
        """测试排序功能"""
        items = [
            TrendItem(
                title="低互动",
                url="https://example.com/1",
                source="github",
                engagement={"stars": 10},
                published_at=datetime.now(),
            ),
            TrendItem(
                title="高互动",
                url="https://example.com/2",
                source="github",
                engagement={"stars": 10000},
                published_at=datetime.now(),
            ),
        ]
        
        ranked = self.scorer.rank_items(items)
        self.assertEqual(ranked[0].title, "高互动")
    
    def test_source_reliability(self):
        """测试来源可靠性"""
        github_item = TrendItem(
            title="GitHub",
            url="https://github.com",
            source="github",
            engagement={},
            published_at=datetime.now(),
        )
        
        weibo_item = TrendItem(
            title="Weibo",
            url="https://weibo.com",
            source="weibo",
            engagement={},
            published_at=datetime.now(),
        )
        
        github_score = self.scorer.calculate_source_score(github_item)
        weibo_score = self.scorer.calculate_source_score(weibo_item)
        
        self.assertGreater(github_score, weibo_score)


if __name__ == "__main__":
    unittest.main()
