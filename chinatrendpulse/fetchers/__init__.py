#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ChinaTrendPulse Fetchers Module

数据抓取器集合
"""

from .base import BaseFetcher
from .github import GitHubFetcher
from .zhihu import ZhihuFetcher
from .weibo import WeiboFetcher
from .bilibili import BilibiliFetcher

__all__ = ["BaseFetcher", "GitHubFetcher", "ZhihuFetcher", "WeiboFetcher", "BilibiliFetcher"]
