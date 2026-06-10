# 🔥 ChinaTrendPulse - 中國熱點趨勢聚合分析工具

[English](README.md) | [简体中文](README_zh.md) | [繁體中文](README_zh_TW.md) | [日本語](README_ja.md) | [한국어](README_ko.md)

---

## 🎉 項目介紹

**ChinaTrendPulse** 是一款專為中文互聯網設計的熱點趨勢聚合分析工具，能夠同時從微博、知乎、B站、GitHub等多個主流平台抓取熱點內容，通過智能評分算法和AI分析，為您呈現結構化的熱點趨勢報告。

### ✨ 核心亮點

- 🚀 **多平台聚合**：一站式採集微博熱搜、知乎熱榜、B站熱門、GitHub Trending等數據
- 🤖 **AI智能分析**：集成GLM-5.1大模型，自動生成趨勢洞察報告
- 📊 **智能評分算法**：基於互動量、時效性、來源可靠性等維度綜合評分
- 📝 **多格式輸出**：支持Markdown、HTML、JSON三種報告格式
- ⚡ **異步高性能**：基於asyncio異步架構，支持並發抓取
- 🔧 **高度可配置**：靈活的數據源權重、評分參數配置

### 💡 設計理念

本項目靈感來源於 [last30days-skill](https://github.com/mvanhorn/last30days-skill)，但在以下方面進行了差異化創新：

| 特性 | last30days-skill | ChinaTrendPulse |
|------|------------------|-----------------|
| 數據源 | Reddit/X/YouTube等英文平台 | 微博/知乎/B站等中文平台 |
| AI模型 | 通用大模型 | 集成GLM-5.1 |
| 評分算法 | 單一評分 | 多維度加權評分 |
| 輸出格式 | 簡報 | Markdown/HTML/JSON |

---

## 🚀 快速開始

### 📋 環境要求

- Python 3.10+
- pip 包管理器
- 網絡連接（訪問各平台API）

### 🛠️ 安裝步驟

#### 方式一：pip安裝（推薦）

```bash
pip install chinatrendpulse
```

#### 方式二：從源碼安裝

```bash
# 克隆倉庫
git clone https://github.com/blueeagle/ChinaTrendPulse.git
cd ChinaTrendPulse

# 安裝依賴
pip install -r requirements.txt

# 安裝包
pip install -e .
```

### ⚡ 快速運行

```bash
# 查看幫助
ctp --help

# 運行完整分析（生成Markdown報告）
ctp run

# 生成HTML報告
ctp run --format html

# 指定數據源
ctp run --sources weibo --sources zhihu

# 查看配置
ctp config

# 初始化配置文件
ctp config --init
```

### 🔑 配置API密鑰

#### 方式一：環境變量（推薦）

```bash
export CTP_AI_API_KEY="your_glm_api_key_here"
ctp run
```

#### 方式二：配置文件

```bash
# 初始化配置文件
ctp config --init

# 編輯配置文件，填入API密鑰
vim config.yaml
```

---

## 📖 詳細使用指南

### 📊 命令行參數

| 參數 | 說明 | 示例 |
|------|------|------|
| `--format, -f` | 報告格式 | `markdown`, `html`, `json` |
| `--output, -o` | 輸出目錄 | `./output` |
| `--sources, -s` | 指定數據源 | `--sources weibo --sources zhihu` |
| `--max-items, -n` | 最大條目數 | `50` |
| `--no-ai` | 跳過AI分析 | - |
| `--config, -c` | 配置文件路徑 | `./config.yaml` |

### ⚙️ 配置文件詳解

```yaml
# 數據源配置
sources:
  weibo:
    enabled: true      # 是否啟用
    weight: 1.2        # 評分權重
    timeout: 30        # 請求超時（秒）
    retry_count: 3     # 重試次數
    rate_limit: 1.0    # 請求間隔（秒）
  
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
  api_key: ""                    # GLM API密鑰
  model: "glm-5.1"              # 模型名稱
  base_url: "https://open.bigmodel.cn/api/paas/v4/"  # API地址
  temperature: 0.7              # 溫度參數
  max_tokens: 4096             # 最大token數
  timeout: 60                  # 超時時間

# 輸出配置
output:
  format: "markdown"           # 報告格式
  output_dir: "./output"       # 輸出目錄
  max_items: 50               # 最大條目數

# 評分權重
scoring_weights:
  engagement: 0.35            # 互動量權重
  recency: 0.25               # 時效性權重
  source_reliability: 0.20   # 來源可靠性權重
  content_quality: 0.20      # 內容質量權重
```

### 📝 典型使用場景

#### 場景一：每日熱點監控

```bash
# 設置定時任務，每天早上9點自動生成報告
crontab -e
# 添加：0 9 * * * /usr/local/bin/ctp run --format html --output ~/reports
```

#### 場景二：特定領域分析

```bash
# 僅分析技術相關熱點
ctp run --sources github --sources zhihu --format html
```

#### 場景三：快速概覽（無AI）

```bash
# 跳過AI分析，快速獲取數據
ctp run --no-ai --format json
```

---

## 💡 設計思路與迭代規劃

### 🎨 架構設計

```
┌─────────────────────────────────────────────────────────┐
│                      CLI 界面層                          │
│                   (Click + Rich)                        │
├─────────────────────────────────────────────────────────┤
│                     核心引擎層                           │
│  ┌──────────┐  ┌──────────┐  ┌──────────┐  ┌─────────┐ │
│  │ 配置管理  │  │ 數據抓取  │  │ 智能評分  │  │ 報告生成│ │
│  └──────────┘  └──────────┘  └──────────┘  └─────────┘ │
├─────────────────────────────────────────────────────────┤
│                     數據源層                             │
│  ┌────────┐ ┌────────┐ ┌─────────┐ ┌─────────┐       │
│  │ 微博   │ │ 知乎   │ │ B站     │ │ GitHub  │       │
│  └────────┘ └────────┘ └─────────┘ └─────────┘       │
├─────────────────────────────────────────────────────────┤
│                      AI層                               │
│                   (GLM-5.1 + zhipuai)                  │
└─────────────────────────────────────────────────────────┘
```

### 🔮 後續迭代計劃

- [ ] **v1.1**：增加小紅書、抖音熱搜數據源
- [ ] **v1.2**：支持定時任務和Webhook通知
- [ ] **v1.3**：增加Web界面和實時監控大屏
- [ ] **v2.0**：支持分佈式抓取和增量更新
- [ ] **v2.1**：集成更多AI模型和自定義分析模板

### 🤝 貢獻指南

歡迎提交Issue和Pull Request！

1. Fork 本倉庫
2. 創建特性分支 (`git checkout -b feature/AmazingFeature`)
3. 提交更改 (`git commit -m 'Add some AmazingFeature'`)
4. 推送到分支 (`git push origin feature/AmazingFeature`)
5. 創建Pull Request

---

## 📦 打包與部署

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

### ☁️ 雲函數部署

支持部署到阿里雲函數計算、騰訊雲SCF等Serverless平台。

---

## 📄 開源協議

本項目採用 [MIT License](LICENSE) 開源協議。

---

## 🙏 致謝

- 靈感來源：[last30days-skill](https://github.com/mvanhorn/last30days-skill)
- AI模型：[智譜GLM-5.1](https://www.zhipuai.cn/)
- 異步HTTP：[aiohttp](https://aiohttp.readthedocs.io/)
- CLI框架：[Click](https://click.palletsprojects.com/)
- 終端美化：[Rich](https://rich.readthedocs.io/)

---

<p align="center">
  <strong>Made with ❤️ by ChinaTrendPulse Team</strong>
  <br>
  <a href="https://github.com/blueeagle/ChinaTrendPulse">GitHub</a> •
  <a href="https://github.com/blueeagle/ChinaTrendPulse/issues">Issues</a>
</p>
