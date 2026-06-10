# 🔥 ChinaTrendPulse - 中国热点趋势聚合分析工具

[English](README.md) | [简体中文](README_zh.md) | [繁體中文](README_zh_TW.md) | [日本語](README_ja.md) | [한국어](README_ko.md)

---

## 🎉 项目介绍

**ChinaTrendPulse** 是一款专为中文互联网设计的热点趋势聚合分析工具，能够同时从微博、知乎、B站、GitHub等多个主流平台抓取热点内容，通过智能评分算法和AI分析，为您呈现结构化的热点趋势报告。

### ✨ 核心亮点

- 🚀 **多平台聚合**：一站式采集微博热搜、知乎热榜、B站热门、GitHub Trending等数据
- 🤖 **AI智能分析**：集成GLM-5.1大模型，自动生成趋势洞察报告
- 📊 **智能评分算法**：基于互动量、时效性、来源可靠性等维度综合评分
- 📝 **多格式输出**：支持Markdown、HTML、JSON三种报告格式
- ⚡ **异步高性能**：基于asyncio异步架构，支持并发抓取
- 🔧 **高度可配置**：灵活的数据源权重、评分参数配置

### 💡 设计理念

本项目灵感来源于 [last30days-skill](https://github.com/mvanhorn/last30days-skill)，但在以下方面进行了差异化创新：

| 特性 | last30days-skill | ChinaTrendPulse |
|------|------------------|-----------------|
| 数据源 | Reddit/X/YouTube等英文平台 | 微博/知乎/B站等中文平台 |
| AI模型 | 通用大模型 | 集成GLM-5.1 |
| 评分算法 | 单一评分 | 多维度加权评分 |
| 输出格式 | 简报 | Markdown/HTML/JSON |

---

## 🚀 快速开始

### 📋 环境要求

- Python 3.10+
- pip 包管理器
- 网络连接（访问各平台API）

### 🛠️ 安装步骤

#### 方式一：pip安装（推荐）

```bash
pip install chinatrendpulse
```

#### 方式二：从源码安装

```bash
# 克隆仓库
git clone https://github.com/blueeagle/ChinaTrendPulse.git
cd ChinaTrendPulse

# 安装依赖
pip install -r requirements.txt

# 安装包
pip install -e .
```

### ⚡ 快速运行

```bash
# 查看帮助
ctp --help

# 运行完整分析（生成Markdown报告）
ctp run

# 生成HTML报告
ctp run --format html

# 指定数据源
ctp run --sources weibo --sources zhihu

# 查看配置
ctp config

# 初始化配置文件
ctp config --init
```

### 🔑 配置API密钥

#### 方式一：环境变量（推荐）

```bash
export CTP_AI_API_KEY="your_glm_api_key_here"
ctp run
```

#### 方式二：配置文件

```bash
# 初始化配置文件
ctp config --init

# 编辑配置文件，填入API密钥
vim config.yaml
```

---

## 📖 详细使用指南

### 📊 命令行参数

| 参数 | 说明 | 示例 |
|------|------|------|
| `--format, -f` | 报告格式 | `markdown`, `html`, `json` |
| `--output, -o` | 输出目录 | `./output` |
| `--sources, -s` | 指定数据源 | `--sources weibo --sources zhihu` |
| `--max-items, -n` | 最大条目数 | `50` |
| `--no-ai` | 跳过AI分析 | - |
| `--config, -c` | 配置文件路径 | `./config.yaml` |

### ⚙️ 配置文件详解

```yaml
# 数据源配置
sources:
  weibo:
    enabled: true      # 是否启用
    weight: 1.2        # 评分权重
    timeout: 30        # 请求超时（秒）
    retry_count: 3     # 重试次数
    rate_limit: 1.0    # 请求间隔（秒）
  
  zhihu:
    enabled: true
    weight: 1.0
  
  bilibili:
    enabled: true
    weight: 0.9
  
  github:
    enabled: true
    weight: 1.1

# AI模型配置
ai:
  api_key: ""                    # GLM API密钥
  model: "glm-5.1"              # 模型名称
  base_url: "https://open.bigmodel.cn/api/paas/v4/"  # API地址
  temperature: 0.7              # 温度参数
  max_tokens: 4096             # 最大token数
  timeout: 60                  # 超时时间

# 输出配置
output:
  format: "markdown"           # 报告格式
  output_dir: "./output"       # 输出目录
  max_items: 50               # 最大条目数

# 评分权重
scoring_weights:
  engagement: 0.35            # 互动量权重
  recency: 0.25               # 时效性权重
  source_reliability: 0.20   # 来源可靠性权重
  content_quality: 0.20      # 内容质量权重
```

### 📝 典型使用场景

#### 场景一：每日热点监控

```bash
# 设置定时任务，每天早上9点自动生成报告
crontab -e
# 添加：0 9 * * * /usr/local/bin/ctp run --format html --output ~/reports
```

#### 场景二：特定领域分析

```bash
# 仅分析技术相关热点
ctp run --sources github --sources zhihu --format html
```

#### 场景三：快速概览（无AI）

```bash
# 跳过AI分析，快速获取数据
ctp run --no-ai --format json
```

---

## 💡 设计思路与迭代规划

### 🎨 架构设计

```
┌─────────────────────────────────────────────────────────┐
│                      CLI 界面层                          │
│                   (Click + Rich)                        │
├─────────────────────────────────────────────────────────┤
│                     核心引擎层                           │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌─────────┐ │
│  │ 配置管理  │  │ 数据抓取  │  │ 智能评分  │  │ 报告生成│ │
│  └──────────┘  └──────────┘  └──────────┘  └─────────┘ │
├─────────────────────────────────────────────────────────┤
│                     数据源层                             │
│  ┌────────┐ ┌────────┐ ┌─────────┐ ┌─────────┐       │
│  │ 微博   │ │ 知乎   │ │ B站     │ │ GitHub  │       │
│  └────────┘ └────────┘ └─────────┘ └─────────┘       │
├─────────────────────────────────────────────────────────┤
│                      AI层                               │
│                   (GLM-5.1 + zhipuai)                  │
└─────────────────────────────────────────────────────────┘
```

### 🔮 后续迭代计划

- [ ] **v1.1**：增加小红书、抖音热搜数据源
- [ ] **v1.2**：支持定时任务和Webhook通知
- [ ] **v1.3**：增加Web界面和实时监控大屏
- [ ] **v2.0**：支持分布式抓取和增量更新
- [ ] **v2.1**：集成更多AI模型和自定义分析模板

### 🤝 贡献指南

欢迎提交Issue和Pull Request！

1. Fork 本仓库
2. 创建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 创建Pull Request

---

## 📦 打包与部署

### 🐳 Docker部署

```dockerfile
FROM python:3.10-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .
RUN pip install -e .

CMD ["ctp", "run", "--format", "html"]
```

### ☁️ 云函数部署

支持部署到阿里云函数计算、腾讯云SCF等Serverless平台。

---

## 📄 开源协议

本项目采用 [MIT License](LICENSE) 开源协议。

---

## 🙏 致谢

- 灵感来源：[last30days-skill](https://github.com/mvanhorn/last30days-skill)
- AI模型：[智谱GLM-5.1](https://www.zhipuai.cn/)
- 异步HTTP：[aiohttp](https://aiohttp.readthedocs.io/)
- CLI框架：[Click](https://click.palletsprojects.com/)
- 终端美化：[Rich](https://rich.readthedocs.io/)

---

<p align="center">
  <strong>Made with ❤️ by ChinaTrendPulse Team</strong>
  <br>
  <a href="https://github.com/blueeagle/ChinaTrendPulse">GitHub</a> •
  <a href="https://github.com/blueeagle/ChinaTrendPulse/issues">Issues</a>
</p>
