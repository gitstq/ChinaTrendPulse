#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ChinaTrendPulse AI Analyzer

AI智能分析模块，使用GLM-5.1模型进行趋势分析
"""

import json
import asyncio
from typing import List, Dict, Any, Optional

from ..core.config import AIConfig


class AIAnalyzer:
    """AI趋势分析器"""
    
    def __init__(self, config: AIConfig):
        """
        初始化AI分析器
        
        Args:
            config: AI配置
        """
        self.config = config
        self.client = None
        self._init_client()
    
    def _init_client(self) -> None:
        """初始化AI客户端"""
        try:
            from zhipuai import ZhipuAI
            self.client = ZhipuAI(
                api_key=self.config.api_key,
                base_url=self.config.base_url,
            )
        except ImportError:
            print("警告: 未安装zhipuai库，将使用requests进行API调用")
            self.client = None
    
    async def analyze_trends(self, trends_data: List[Dict[str, Any]]) -> str:
        """
        分析趋势数据并生成摘要
        
        Args:
            trends_data: 趋势数据列表
            
        Returns:
            AI生成的分析摘要
        """
        if not self.config.api_key:
            return ""
        
        # 构建提示词
        prompt = self._build_analysis_prompt(trends_data)
        
        try:
            if self.client:
                # 使用zhipuai SDK
                response = await asyncio.to_thread(
                    self._call_api_sync,
                    prompt
                )
            else:
                # 使用requests
                response = await self._call_api_async(prompt)
            
            return response
            
        except Exception as e:
            print(f"AI分析失败: {e}")
            return ""
    
    def _call_api_sync(self, prompt: str) -> str:
        """同步调用API（用于线程池）"""
        response = self.client.chat.completions.create(
            model=self.config.model,
            messages=[
                {"role": "system", "content": "你是一个专业的趋势分析助手，擅长分析互联网热点趋势并生成结构化的分析报告。"},
                {"role": "user", "content": prompt}
            ],
            temperature=self.config.temperature,
            max_tokens=self.config.max_tokens,
        )
        return response.choices[0].message.content
    
    async def _call_api_async(self, prompt: str) -> str:
        """异步调用API"""
        import aiohttp
        
        headers = {
            "Authorization": f"Bearer {self.config.api_key}",
            "Content-Type": "application/json",
        }
        
        payload = {
            "model": self.config.model,
            "messages": [
                {"role": "system", "content": "你是一个专业的趋势分析助手，擅长分析互联网热点趋势并生成结构化的分析报告。"},
                {"role": "user", "content": prompt}
            ],
            "temperature": self.config.temperature,
            "max_tokens": self.config.max_tokens,
        }
        
        async with aiohttp.ClientSession() as session:
            async with session.post(
                f"{self.config.base_url}chat/completions",
                headers=headers,
                json=payload,
                timeout=aiohttp.ClientTimeout(total=self.config.timeout)
            ) as response:
                response.raise_for_status()
                data = await response.json()
                return data["choices"][0]["message"]["content"]
    
    def _build_analysis_prompt(self, trends_data: List[Dict[str, Any]]) -> str:
        """
        构建分析提示词
        
        Args:
            trends_data: 趋势数据
            
        Returns:
            提示词字符串
        """
        # 统计数据
        sources = {}
        categories = {}
        for item in trends_data:
            source = item.get("source", "unknown")
            category = item.get("category", "general")
            sources[source] = sources.get(source, 0) + 1
            categories[category] = categories.get(category, 0) + 1
        
        # 构建数据摘要
        data_summary = json.dumps(trends_data[:15], ensure_ascii=False, indent=2)
        
        prompt = f"""请分析以下互联网热点趋势数据，生成一份专业的趋势分析报告。

## 数据概览
- 总条目数: {len(trends_data)}
- 数据来源分布: {json.dumps(sources, ensure_ascii=False)}
- 内容分类分布: {json.dumps(categories, ensure_ascii=False)}

## 热门条目详情（前15条）
```json
{data_summary}
```

## 分析要求
请从以下几个维度进行分析：

1. **总体趋势概述**: 当前互联网热点的整体特征和走向
2. **热门领域分析**: 哪些领域/话题最热门，原因是什么
3. **跨平台对比**: 不同平台的热点差异和共性
4. **潜在机会**: 基于热点趋势，有哪些值得关注的机会
5. **风险提示**: 需要关注的风险或负面趋势

请用中文输出，格式清晰，包含具体的条目引用和数据支撑。"""
        
        return prompt
    
    async def generate_summary(self, title: str, content: str) -> str:
        """
        生成内容摘要
        
        Args:
            title: 标题
            content: 内容
            
        Returns:
            摘要文本
        """
        if not self.config.api_key:
            return content[:200]
        
        prompt = f"""请为以下内容生成一段简洁的摘要（100字以内）：

标题: {title}
内容: {content[:1000]}

摘要:"""
        
        try:
            if self.client:
                response = await asyncio.to_thread(
                    self._call_api_sync,
                    prompt
                )
            else:
                response = await self._call_api_async(prompt)
            
            return response.strip()
            
        except Exception as e:
            print(f"摘要生成失败: {e}")
            return content[:200]
    
    async def classify_content(self, title: str, content: str) -> str:
        """
        内容分类
        
        Args:
            title: 标题
            content: 内容
            
        Returns:
            分类标签
        """
        if not self.config.api_key:
            return "general"
        
        prompt = f"""请将以下内容分类到最合适的类别（只输出类别名称）：

可选类别: 科技, 娱乐, 社会, 财经, 游戏, 教育, 健康, 体育, 政治, 其他

标题: {title}
内容: {content[:500]}

类别:"""
        
        try:
            if self.client:
                response = await asyncio.to_thread(
                    self._call_api_sync,
                    prompt
                )
            else:
                response = await self._call_api_async(prompt)
            
            return response.strip()
            
        except Exception as e:
            print(f"分类失败: {e}")
            return "general"
