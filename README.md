# 🏷️ DocTag-Engine

> Lightweight Document Intelligent Classification & Tagging Engine | 轻量级文档智能分类与标签引擎
> Zero Dependencies, Multi-Format, Rule Engine, TUI Dashboard, Batch Processing

---

## 🌐 Languages / 语言

[**简体中文**](#) | [**繁體中文**](#-繁體中文) | [**English**](#-english) | [**日本語**](#-日本語)

---

# 🇨🇳 简体中文

## 🎉 项目介绍

**DocTag-Engine** 是一款轻量级文档智能分类与标签引擎，专为开发者、知识管理者和内容创作者打造。它能自动扫描、分析并为您的大量文档生成精准的分类标签，彻底告别手动整理文档的繁琐工作。

### 💡 灵感来源

在GitHub Trending上观察到 `paperless-ai` 等文档智能处理项目备受关注，但现有方案普遍依赖Docker、数据库或外部AI服务，部署复杂、资源消耗大。DocTag-Engine 基于此痛点，采用**零依赖、纯Python标准库**实现，一个文件即可运行，同时提供强大的规则引擎和TUI可视化仪表盘。

### ✨ 自研差异化亮点

- 🚫 **零外部依赖** — 纯Python标准库实现，无需安装任何第三方包
- 🧠 **智能规则引擎** — 基于关键词权重、正则模式、文件特征的复合分类算法
- 📊 **TUI可视化仪表盘** — 终端内实时展示分类统计、标签云、处理进度
- 📁 **多格式支持** — 支持TXT、Markdown、CSV、JSON、HTML、XML、YAML、LOG、代码文件等10+格式
- ⚡ **批量处理** — 支持递归扫描目录，高效处理海量文件
- 🎨 **标签颜色系统** — 每个分类自动分配辨识度高的终端颜色
- 📤 **多格式导出** — 支持JSON、CSV、Markdown报告导出
- 🔧 **自定义规则** — YAML格式规则文件，灵活扩展分类体系

## ✨ 核心特性

| 特性 | 描述 |
|------|------|
| 🧠 **智能分类引擎** | 基于TF关键词权重 + 正则模式匹配 + 文件元数据的复合分类算法 |
| 📊 **TUI仪表盘** | 实时展示分类统计、标签分布、文件处理进度 |
| 📁 **10+格式支持** | TXT、MD、CSV、JSON、HTML、XML、YAML、LOG、PY、JS等 |
| ⚡ **批量处理** | 递归目录扫描，多线程并发处理 |
| 🎨 **标签系统** | 自动颜色分配、标签合并、权重排序 |
| 📤 **报告导出** | JSON、CSV、Markdown三种格式 |
| 🔧 **规则引擎** | YAML自定义规则，支持关键词、正则、文件扩展名多维匹配 |
| 🔍 **文件指纹** | 基于内容hash的重复文件检测 |
| 📈 **统计面板** | 文件大小分布、类型分布、标签热度分析 |
| 🛡️ **安全审计** | 敏感信息检测、文件权限检查 |

## 🚀 快速开始

### 环境要求

- Python 3.7+ （无需安装任何第三方依赖）

### 安装

```bash
# 克隆仓库
git clone https://github.com/gitstq/DocTag-Engine.git
cd DocTag-Engine

# 直接运行（零依赖）
python src/doctag.py --help
```

### 基本使用

```bash
# 分析单个文件
python src/doctag.py analyze /path/to/document.md

# 扫描整个目录
python src/doctag.py scan /path/to/documents/

# 启动TUI仪表盘
python src/doctag.py dashboard /path/to/documents/

# 导出分类报告
python src/doctag.py export /path/to/documents/ --format json --output report.json

# 使用自定义规则
python src/doctag.py scan /path/to/documents/ --rules custom_rules.yaml
```

## 📖 详细使用指南

### 命令行参数

```
usage: doctag.py [-h] {analyze,scan,dashboard,export,stats} ...

DocTag-Engine - 轻量级文档智能分类与标签引擎

子命令:
  analyze    分析单个文件并生成标签
  scan       扫描目录并批量分类
  dashboard  启动TUI可视化仪表盘
  export     导出分类报告
  stats      显示文件统计信息

通用选项:
  -r, --rules     自定义规则文件路径 (默认: rules/default.yaml)
  -v, --verbose   详细输出模式
  -q, --quiet     静默模式
  --no-color      禁用颜色输出
```

### 自定义规则配置

规则文件使用YAML格式（参见 `rules/default.yaml`）：

```yaml
categories:
  - name: "技术文档"
    color: "cyan"
    keywords:
      - weight: 3
        terms: ["API", "SDK", "框架", "架构", "部署"]
      - weight: 2
        terms: ["代码", "函数", "模块", "接口"]
    patterns:
      - "```\\w+"
      - "import\\s+\\w+"
      - "function\\s+\\w+"
    extensions: [".py", ".js", ".ts", ".go", ".rs"]

  - name: "财务报告"
    color: "green"
    keywords:
      - weight: 3
        terms: ["营收", "利润", "资产负债", "现金流"]
      - weight: 2
        terms: ["同比增长", "环比", "财务报表"]
    patterns:
      - "\\$[\\d,]+\\.?\\d*"
      - "[\\d,]+\\s*(万元|亿元|美元)"
    extensions: [".xlsx", ".csv", ".pdf"]
```

### 典型使用场景

**场景一：整理下载文件夹**
```bash
python src/doctag.py scan ~/Downloads/ --rules rules/default.yaml
```

**场景二：分析项目文档结构**
```bash
python src/doctag.py dashboard ./docs/ --export report.md
```

**场景三：批量标记技术文档**
```bash
python src/doctag.py scan ./notes/ --filter "技术文档,教程,笔记" --export tags.json
```

## 💡 设计思路与迭代规划

### 设计理念

1. **零依赖哲学** — 只使用Python标准库，确保在任何环境下都能运行
2. **规则优于模型** — 通过精心设计的规则引擎实现高精度分类，无需GPU或AI服务
3. **终端优先** — TUI界面让开发者无需离开终端即可完成所有操作
4. **可扩展性** — YAML规则文件让用户可以轻松定制分类体系

### 技术选型

| 组件 | 选择 | 原因 |
|------|------|------|
| 语言 | Python 3.7+ | 标准库丰富、跨平台、开发效率高 |
| TUI框架 | 自研ANSI渲染 | 零依赖、轻量、可控 |
| 规则格式 | YAML | 人类可读、表达力强 |
| 数据存储 | JSON | 通用、可移植、易解析 |

### 迭代规划

- [ ] **v1.1** — 增加机器学习分类模型（可选依赖）
- [ ] **v1.2** — 增加Web UI界面
- [ ] **v1.3** — 增加文件自动重命名/移动功能
- [ ] **v2.0** — 增加插件系统，支持社区扩展分类器

## 📦 打包与部署

### 作为脚本使用

```bash
# 添加执行权限
chmod +x src/doctag.py

# 创建软链接到PATH
ln -s $(pwd)/src/doctag.py /usr/local/bin/doctag

# 全局使用
doctag scan /path/to/files/
```

### 作为模块导入

```python
from src.doctag import DocTagEngine

engine = DocTagEngine()
result = engine.analyze_file("document.md")
print(result.tags)
print(result.category)
print(result.confidence)
```

## 🤝 贡献指南

欢迎贡献代码！请遵循以下规范：

1. Fork 本仓库
2. 创建特性分支 (`git checkout -b feature/amazing-feature`)
3. 提交更改 (`git commit -m 'feat: 添加某功能'`)
4. 推送到分支 (`git push origin feature/amazing-feature`)
5. 发起 Pull Request

### 提交规范

- `feat:` 新增功能
- `fix:` 修复问题
- `docs:` 文档更新
- `refactor:` 代码重构
- `test:` 测试相关
- `chore:` 构建/工具链相关

## 📄 开源协议

本项目采用 [MIT License](LICENSE) 开源协议。

---

# 🇹🇼 繁體中文

## 🎉 專案介紹

**DocTag-Engine** 是一款輕量級文件智慧分類與標籤引擎，專為開發者、知識管理者和內容創作者打造。它能自動掃描、分析並為您的大量文件生成精準的分類標籤，徹底告別手動整理文件的繁瑣工作。

### 💡 靈感來源

在 GitHub Trending 上觀察到 `paperless-ai` 等文件智慧處理專案備受關注，但現有方案普遍依賴 Docker、資料庫或外部 AI 服務，部署複雜、資源消耗大。DocTag-Engine 基於此痛點，採用**零依賴、純 Python 標準庫**實現，一個檔案即可運行，同時提供強大的規則引擎和 TUI 可視化儀表板。

### ✨ 自研差異化亮點

- 🚫 **零外部依賴** — 純 Python 標準庫實現，無需安裝任何第三方套件
- 🧠 **智慧規則引擎** — 基於關鍵詞權重、正則模式、檔案特徵的複合分類演算法
- 📊 **TUI 可視化儀表板** — 終端內即時展示分類統計、標籤雲、處理進度
- 📁 **多格式支援** — 支援 TXT、Markdown、CSV、JSON、HTML、XML、YAML、LOG、程式碼檔案等 10+ 格式
- ⚡ **批次處理** — 支援遞迴掃描目錄，高效處理海量檔案
- 🎨 **標籤顏色系統** — 每個分類自動分配辨識度高的終端顏色
- 📤 **多格式匯出** — 支援 JSON、CSV、Markdown 報告匯出
- 🔧 **自訂規則** — YAML 格式規則檔案，靈活擴展分類體系

## ✨ 核心特性

| 特性 | 描述 |
|------|------|
| 🧠 **智慧分類引擎** | 基於 TF 關鍵詞權重 + 正則模式比對 + 檔案元資料的複合分類演算法 |
| 📊 **TUI 儀表板** | 即時展示分類統計、標籤分佈、檔案處理進度 |
| 📁 **10+ 格式支援** | TXT、MD、CSV、JSON、HTML、XML、YAML、LOG、PY、JS 等 |
| ⚡ **批次處理** | 遞迴目錄掃描，多執行緒並發處理 |
| 🎨 **標籤系統** | 自動顏色分配、標籤合併、權重排序 |
| 📤 **報告匯出** | JSON、CSV、Markdown 三種格式 |
| 🔧 **規則引擎** | YAML 自訂規則，支援關鍵詞、正則、副檔名多維比對 |
| 🔍 **檔案指紋** | 基於內容 hash 的重複檔案偵測 |
| 📈 **統計面板** | 檔案大小分佈、類型分佈、標籤熱度分析 |
| 🛡️ **安全稽核** | 敏感資訊偵測、檔案權限檢查 |

## 🚀 快速開始

### 環境需求

- Python 3.7+ （無需安裝任何第三方依賴）

### 安裝

```bash
# 克隆倉庫
git clone https://github.com/gitstq/DocTag-Engine.git
cd DocTag-Engine

# 直接運行（零依賴）
python src/doctag.py --help
```

### 基本使用

```bash
# 分析單一檔案
python src/doctag.py analyze /path/to/document.md

# 掃描整個目錄
python src/doctag.py scan /path/to/documents/

# 啟動 TUI 儀表板
python src/doctag.py dashboard /path/to/documents/

# 匯出分類報告
python src/doctag.py export /path/to/documents/ --format json --output report.json

# 使用自訂規則
python src/doctag.py scan /path/to/documents/ --rules custom_rules.yaml
```

## 📖 詳細使用指南

### 命令列參數

```
usage: doctag.py [-h] {analyze,scan,dashboard,export,stats} ...

DocTag-Engine - 輕量級文件智慧分類與標籤引擎

子命令:
  analyze    分析單一檔案並生成標籤
  scan       掃描目錄並批次分類
  dashboard  啟動 TUI 可視化儀表板
  export     匯出分類報告
  stats      顯示檔案統計資訊

通用選項:
  -r, --rules     自訂規則檔案路徑 (預設: rules/default.yaml)
  -v, --verbose   詳細輸出模式
  -q, --quiet     靜默模式
  --no-color      停用顏色輸出
```

### 自訂規則配置

規則檔案使用 YAML 格式（參見 `rules/default.yaml`）：

```yaml
categories:
  - name: "技術文件"
    color: "cyan"
    keywords:
      - weight: 3
        terms: ["API", "SDK", "框架", "架構", "部署"]
      - weight: 2
        terms: ["程式碼", "函式", "模組", "介面"]
    patterns:
      - "```\\w+"
      - "import\\s+\\w+"
      - "function\\s+\\w+"
    extensions: [".py", ".js", ".ts", ".go", ".rs"]
```

## 💡 設計思路與迭代規劃

### 設計理念

1. **零依賴哲學** — 只使用 Python 標準庫，確保在任何環境下都能運行
2. **規則優於模型** — 透過精心設計的規則引擎實現高精度分類，無需 GPU 或 AI 服務
3. **終端優先** — TUI 介面讓開發者無需離開終端即可完成所有操作
4. **可擴展性** — YAML 規則檔案讓使用者可以輕鬆定制分類體系

### 迭代規劃

- [ ] **v1.1** — 增加機器學習分類模型（可選依賴）
- [ ] **v1.2** — 增加 Web UI 介面
- [ ] **v1.3** — 增加檔案自動重新命名/移動功能
- [ ] **v2.0** — 增加外掛系統，支援社群擴展分類器

## 📦 打包與部署

### 作為腳本使用

```bash
# 新增執行權限
chmod +x src/doctag.py

# 建立軟連結到 PATH
ln -s $(pwd)/src/doctag.py /usr/local/bin/doctag

# 全域使用
doctag scan /path/to/files/
```

### 作為模組匯入

```python
from src.doctag import DocTagEngine

engine = DocTagEngine()
result = engine.analyze_file("document.md")
print(result.tags)
print(result.category)
print(result.confidence)
```

## 🤝 貢獻指南

歡迎貢獻程式碼！請遵循以下規範：

1. Fork 本倉庫
2. 建立特性分支 (`git checkout -b feature/amazing-feature`)
3. 提交變更 (`git commit -m 'feat: 新增某功能'`)
4. 推送到分支 (`git push origin feature/amazing-feature`)
5. 發起 Pull Request

## 📄 開源協議

本專案採用 [MIT License](LICENSE) 開源協議。

---

# 🇬🇧 English

## 🎉 Introduction

**DocTag-Engine** is a lightweight document intelligent classification and tagging engine designed for developers, knowledge managers, and content creators. It automatically scans, analyzes, and generates precise classification tags for your documents, eliminating the tedious work of manual document organization.

### 💡 Inspiration

Observing projects like `paperless-ai` trending on GitHub, we noticed that existing solutions typically depend on Docker, databases, or external AI services — making deployment complex and resource-heavy. DocTag-Engine addresses this pain point with a **zero-dependency, pure Python standard library** implementation that runs from a single file while providing a powerful rule engine and TUI visualization dashboard.

### ✨ Differentiation Highlights

- 🚫 **Zero External Dependencies** — Pure Python standard library, no third-party packages needed
- 🧠 **Intelligent Rule Engine** — Composite classification algorithm based on keyword weighting, regex patterns, and file features
- 📊 **TUI Dashboard** — Real-time classification statistics, tag cloud, and processing progress in terminal
- 📁 **10+ Format Support** — TXT, Markdown, CSV, JSON, HTML, XML, YAML, LOG, source code files, and more
- ⚡ **Batch Processing** — Recursive directory scanning with concurrent processing
- 🎨 **Tag Color System** — Auto-assigned terminal colors for each category
- 📤 **Multi-format Export** — JSON, CSV, and Markdown report export
- 🔧 **Custom Rules** — YAML rule files for flexible classification extension

## ✨ Core Features

| Feature | Description |
|---------|-------------|
| 🧠 **Smart Classification** | TF keyword weighting + regex pattern matching + file metadata composite algorithm |
| 📊 **TUI Dashboard** | Real-time classification stats, tag distribution, file processing progress |
| 📁 **10+ Format Support** | TXT, MD, CSV, JSON, HTML, XML, YAML, LOG, PY, JS, etc. |
| ⚡ **Batch Processing** | Recursive directory scanning, multi-threaded concurrent processing |
| 🎨 **Tag System** | Auto color assignment, tag merging, weight-based sorting |
| 📤 **Report Export** | JSON, CSV, Markdown formats |
| 🔧 **Rule Engine** | YAML custom rules with keyword, regex, and extension matching |
| 🔍 **File Fingerprinting** | Content-hash-based duplicate file detection |
| 📈 **Statistics Panel** | File size distribution, type distribution, tag popularity analysis |
| 🛡️ **Security Audit** | Sensitive information detection, file permission checks |

## 🚀 Quick Start

### Requirements

- Python 3.7+ (No third-party dependencies required)

### Installation

```bash
# Clone the repository
git clone https://github.com/gitstq/DocTag-Engine.git
cd DocTag-Engine

# Run directly (zero dependencies)
python src/doctag.py --help
```

### Basic Usage

```bash
# Analyze a single file
python src/doctag.py analyze /path/to/document.md

# Scan an entire directory
python src/doctag.py scan /path/to/documents/

# Launch TUI dashboard
python src/doctag.py dashboard /path/to/documents/

# Export classification report
python src/doctag.py export /path/to/documents/ --format json --output report.json

# Use custom rules
python src/doctag.py scan /path/to/documents/ --rules custom_rules.yaml
```

## 📖 Detailed Guide

### CLI Arguments

```
usage: doctag.py [-h] {analyze,scan,dashboard,export,stats} ...

DocTag-Engine - Lightweight Document Intelligent Classification & Tagging Engine

Subcommands:
  analyze    Analyze a single file and generate tags
  scan       Scan directory and batch classify
  dashboard  Launch TUI visualization dashboard
  export     Export classification report
  stats      Display file statistics

Global Options:
  -r, --rules     Custom rule file path (default: rules/default.yaml)
  -v, --verbose   Verbose output mode
  -q, --quiet     Quiet mode
  --no-color      Disable colored output
```

### Custom Rule Configuration

Rule files use YAML format (see `rules/default.yaml`):

```yaml
categories:
  - name: "Technical Docs"
    color: "cyan"
    keywords:
      - weight: 3
        terms: ["API", "SDK", "framework", "architecture", "deploy"]
      - weight: 2
        terms: ["code", "function", "module", "interface"]
    patterns:
      - "```\\w+"
      - "import\\s+\\w+"
      - "function\\s+\\w+"
    extensions: [".py", ".js", ".ts", ".go", ".rs"]
```

## 💡 Design Philosophy & Roadmap

### Design Principles

1. **Zero-Dependency Philosophy** — Only Python standard library, runs anywhere
2. **Rules Over Models** — High-precision classification via rule engine, no GPU/AI service needed
3. **Terminal-First** — TUI interface for complete workflow without leaving the terminal
4. **Extensibility** — YAML rule files for easy customization of classification systems

### Roadmap

- [ ] **v1.1** — Optional ML classification model support
- [ ] **v1.2** — Web UI interface
- [ ] **v1.3** — Auto file rename/move functionality
- [ ] **v2.0** — Plugin system for community classifiers

## 📦 Packaging & Deployment

### As a Script

```bash
# Add execute permission
chmod +x src/doctag.py

# Create symlink to PATH
ln -s $(pwd)/src/doctag.py /usr/local/bin/doctag

# Use globally
doctag scan /path/to/files/
```

### As a Module

```python
from src.doctag import DocTagEngine

engine = DocTagEngine()
result = engine.analyze_file("document.md")
print(result.tags)
print(result.category)
print(result.confidence)
```

## 🤝 Contributing

Contributions are welcome! Please follow these guidelines:

1. Fork this repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'feat: add some feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

### Commit Convention

- `feat:` New feature
- `fix:` Bug fix
- `docs:` Documentation update
- `refactor:` Code refactoring
- `test:` Test related
- `chore:` Build/tooling related

## 📄 License

This project is licensed under the [MIT License](LICENSE).

---

# 🇯🇵 日本語

## 🎉 プロジェクト紹介

**DocTag-Engine** は、開発者、ナレッジマネージャー、コンテンツクリエイターのために設計された軽量ドキュメントインテリジェント分類＆タグ付けエンジンです。ドキュメントを自動的にスキャン・分析し、正確な分類タグを生成します。手動でのドキュメント整理という面倒な作業から解放されます。

### 💡 インスピレーション

GitHub Trending で `paperless-ai` などのドキュメントインテリジェント処理プロジェクトが注目を集めているのを観察しましたが、既存のソリューションは Docker、データベース、外部 AI サービスに依存しており、デプロイが複雑でリソース消費が大きいという課題があります。DocTag-Engine はこの課題を解決するため、**ゼロ依存・純 Python 標準ライブラリ**で実装され、単一ファイルで実行可能ながら、強力なルールエンジンと TUI ビジュアルダッシュボードを提供します。

### ✨ 差別化ポイント

- 🚫 **外部依存ゼロ** — 純 Python 標準ライブラリ、サードパーティパッケージ不要
- 🧠 **インテリジェントルールエンジン** — キーワード重み付け、正規表現パターン、ファイル特徴の複合分類アルゴリズム
- 📊 **TUI ダッシュボード** — ターミナル内で分類統計、タグクラウド、処理進捗をリアルタイム表示
- 📁 **10+ フォーマット対応** — TXT、Markdown、CSV、JSON、HTML、XML、YAML、LOG、ソースコード等
- ⚡ **バッチ処理** — ディレクトリの再帰スキャン、並行処理
- 🎨 **タグカラーシステム** — カテゴリごとに自動配色
- 📤 **マルチフォーマットエクスポート** — JSON、CSV、Markdown レポート出力
- 🔧 **カスタムルール** — YAML ルールファイルで分類体系を柔軟に拡張

## 🚀 クイックスタート

### 動作要件

- Python 3.7+ （サードパーティ依存なし）

### インストール

```bash
# リポジトリをクローン
git clone https://github.com/gitstq/DocTag-Engine.git
cd DocTag-Engine

# そのまま実行（ゼロ依存）
python src/doctag.py --help
```

### 基本的な使い方

```bash
# 単一ファイルを分析
python src/doctag.py analyze /path/to/document.md

# ディレクトリ全体をスキャン
python src/doctag.py scan /path/to/documents/

# TUI ダッシュボードを起動
python src/doctag.py dashboard /path/to/documents/

# 分類レポートをエクスポート
python src/doctag.py export /path/to/documents/ --format json --output report.json
```

## 🤝 コントリビューション

コントリビューション歓迎です！以下の手順に従ってください：

1. リポジトリをフォーク
2. フィーチャーブランチを作成 (`git checkout -b feature/amazing-feature`)
3. 変更をコミット (`git commit -m 'feat: 機能を追加'`)
4. ブランチにプッシュ (`git push origin feature/amazing-feature`)
5. Pull Request を作成

## 📄 ライセンス

このプロジェクトは [MIT License](LICENSE) の下で公開されています。

---

## 📊 Project Stats

![Python](https://img.shields.io/badge/Python-3.7+-blue.svg)
![License](https://img.shields.io/badge/License-MIT-green.svg)
![Zero Dependencies](https://img.shields.io/badge/Dependencies-Zero-success.svg)
![Platform](https://img.shields.io/badge/Platform-Cross--Platform-informational.svg)

---

<p align="center">
  Built with ❤️ by <a href="https://github.com/gitstq">gitstq</a>
</p>
