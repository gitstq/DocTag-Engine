#!/usr/bin/env python3
"""
DocTag-Engine - Lightweight Document Intelligent Classification & Tagging Engine
轻量级文档智能分类与标签引擎

Zero Dependencies | Multi-Format | Rule Engine | TUI Dashboard | Batch Processing
"""

import argparse
import json
import os
import re
import sys
import time
import hashlib
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

__version__ = "1.0.0"
__author__ = "gitstq"


# ============================================================
# ANSI Color Utilities
# ============================================================

class Colors:
    """ANSI terminal color codes."""
    RESET = "\033[0m"
    BOLD = "\033[1m"
    DIM = "\033[2m"
    UNDERLINE = "\033[4m"

    BLACK = "\033[30m"
    RED = "\033[31m"
    GREEN = "\033[32m"
    YELLOW = "\033[33m"
    BLUE = "\033[34m"
    MAGENTA = "\033[35m"
    CYAN = "\033[36m"
    WHITE = "\033[37m"
    GRAY = "\033[90m"

    BG_BLACK = "\033[40m"
    BG_RED = "\033[41m"
    BG_GREEN = "\033[42m"
    BG_YELLOW = "\033[43m"
    BG_BLUE = "\033[44m"
    BG_MAGENTA = "\033[45m"
    BG_CYAN = "\033[46m"
    BG_WHITE = "\033[47m"

    COLOR_MAP = {
        "red": RED, "green": GREEN, "yellow": YELLOW, "blue": BLUE,
        "magenta": MAGENTA, "cyan": CYAN, "white": WHITE, "gray": GRAY,
        "black": BLACK,
    }

    @classmethod
    def get(cls, name, default=None):
        return cls.COLOR_MAP.get(name, default or cls.WHITE)

    @classmethod
    def disable(cls):
        for attr in dir(cls):
            if attr.isupper():
                setattr(cls, attr, "")


# ============================================================
# Data Models
# ============================================================

class TagResult:
    """Represents a single tag with its metadata."""

    def __init__(self, name, score=0.0, source="keyword", color="white"):
        self.name = name
        self.score = score
        self.source = source  # keyword, pattern, extension, metadata
        self.color = color

    def __repr__(self):
        return f"TagResult(name={self.name!r}, score={self.score:.2f}, source={self.source!r})"

    def to_dict(self):
        return {
            "name": self.name,
            "score": round(self.score, 4),
            "source": self.source,
            "color": self.color,
        }


class FileAnalysis:
    """Complete analysis result for a file."""

    def __init__(self, filepath):
        self.filepath = str(filepath)
        self.filename = os.path.basename(filepath)
        self.extension = os.path.splitext(filepath)[1].lower()
        self.size = 0
        self.tags = []
        self.category = "未分类"
        self.confidence = 0.0
        self.category_color = "white"
        self.content_hash = ""
        self.line_count = 0
        self.word_count = 0
        self.char_count = 0
        self.language_hint = ""
        self.created_time = ""
        self.modified_time = ""
        self.is_binary = False
        self.encoding = "utf-8"
        self.sensitive_info = []
        self.analysis_time_ms = 0

    def add_tag(self, tag):
        self.tags.append(tag)
        self.tags.sort(key=lambda t: t.score, reverse=True)

    def set_category(self, name, confidence, color="white"):
        self.category = name
        self.confidence = confidence
        self.category_color = color

    def to_dict(self):
        return {
            "filepath": self.filepath,
            "filename": self.filename,
            "extension": self.extension,
            "size_bytes": self.size,
            "category": self.category,
            "confidence": round(self.confidence, 4),
            "tags": [t.to_dict() for t in self.tags],
            "content_hash": self.content_hash,
            "line_count": self.line_count,
            "word_count": self.word_count,
            "char_count": self.char_count,
            "language_hint": self.language_hint,
            "is_binary": self.is_binary,
            "encoding": self.encoding,
            "sensitive_info": self.sensitive_info,
            "analysis_time_ms": round(self.analysis_time_ms, 2),
        }


# ============================================================
# YAML Parser (Zero-dependency simple YAML subset parser)
# ============================================================

class SimpleYAMLParser:
    """Minimal YAML parser for rule files (no external dependencies)."""

    @staticmethod
    def parse(filepath):
        """Parse a simple YAML file into a Python dictionary."""
        result = {}
        current_key = None
        current_list = []
        current_dict = None
        in_list = False
        list_item_dict = None

        try:
            with open(filepath, "r", encoding="utf-8") as f:
                lines = f.readlines()
        except (IOError, OSError) as e:
            print(f"{Colors.RED}Error reading YAML file: {e}{Colors.RESET}")
            return result

        for line in lines:
            stripped = line.rstrip()
            if not stripped or stripped.lstrip().startswith("#"):
                continue

            indent = len(line) - len(line.lstrip())
            content = stripped.strip()

            # List item
            if content.startswith("- "):
                item_content = content[2:].strip()

                # Check if it's a dictionary item
                if ":" in item_content and not item_content.startswith('"'):
                    key, _, value = item_content.partition(":")
                    key = key.strip().strip('"').strip("'")
                    value = value.strip().strip('"').strip("'")

                    if in_list and isinstance(current_list, list) and current_list:
                        if isinstance(current_list[-1], dict):
                            current_list[-1][key] = SimpleYAMLParser._parse_value(value)
                        else:
                            current_list.append({key: SimpleYAMLParser._parse_value(value)})
                    else:
                        current_list.append({key: SimpleYAMLParser._parse_value(value)})
                        in_list = True
                else:
                    if in_list:
                        current_list.append(SimpleYAMLParser._parse_value(item_content))
                    else:
                        current_list = [SimpleYAMLParser._parse_value(item_content)]
                        in_list = True
                continue

            # Key-value pair
            if ":" in content and not content.startswith("-"):
                key, _, value = content.partition(":")
                key = key.strip().strip('"').strip("'")
                value = value.strip()

                if value:
                    result[key] = SimpleYAMLParser._parse_value(value)
                    in_list = False
                    current_list = []
                else:
                    result[key] = []
                    current_list = result[key]
                    in_list = True

        return result

    @staticmethod
    def _parse_value(value):
        """Parse a YAML value string into appropriate Python type."""
        if not value:
            return []
        value = value.strip().strip('"').strip("'")

        # Boolean
        if value.lower() in ("true", "yes", "on"):
            return True
        if value.lower() in ("false", "no", "off"):
            return False

        # None
        if value.lower() in ("null", "none", "~"):
            return None

        # Number
        try:
            if "." in value:
                return float(value)
            return int(value)
        except ValueError:
            pass

        # String
        return value


# ============================================================
# Rule Engine
# ============================================================

class ClassificationRule:
    """Represents a single classification category rule."""

    def __init__(self, name, color="white", keywords=None, patterns=None, extensions=None):
        self.name = name
        self.color = color
        self.keywords = keywords or []  # List of {"weight": int, "terms": [str]}
        self.patterns = patterns or []  # List of regex strings
        self.extensions = extensions or []  # List of file extensions

    @classmethod
    def from_dict(cls, data):
        """Create a rule from a dictionary."""
        keywords = []
        for kw in data.get("keywords", []):
            if isinstance(kw, dict):
                keywords.append({
                    "weight": kw.get("weight", 1),
                    "terms": kw.get("terms", []),
                })
            elif isinstance(kw, str):
                keywords.append({"weight": 1, "terms": [kw]})

        return cls(
            name=data.get("name", "Unknown"),
            color=data.get("color", "white"),
            keywords=keywords,
            patterns=data.get("patterns", []),
            extensions=data.get("extensions", []),
        )


class RuleEngine:
    """Classification rule engine that scores files against defined categories."""

    def __init__(self, rules_file=None):
        self.rules = []
        self._compiled_patterns = {}
        if rules_file and os.path.exists(rules_file):
            self.load_rules(rules_file)
        else:
            self._load_default_rules()

    def load_rules(self, filepath):
        """Load classification rules from a YAML file."""
        data = SimpleYAMLParser.parse(filepath)
        categories = data.get("categories", [])
        self.rules = [ClassificationRule.from_dict(cat) for cat in categories]
        self._compile_patterns()

    def _load_default_rules(self):
        """Load built-in default rules when no rule file is provided."""
        self.rules = [
            ClassificationRule(
                name="技术文档", color="cyan",
                keywords=[
                    {"weight": 3, "terms": ["API", "SDK", "框架", "架构", "部署", "微服务", "容器", "Kubernetes", "Docker", "CI/CD", "pipeline", "endpoint", "middleware", "repository", "module", "interface", "abstract", "implement", "class ", "def ", "async ", "await "]},
                    {"weight": 2, "terms": ["代码", "函数", "模块", "接口", "编译", "调试", "测试", "重构", "版本", "依赖", "配置", "环境", "服务器", "数据库", "缓存", "索引", "算法", "优化", "性能", "并发", "线程", "进程", "异常", "日志", "序列化", "反序列化", "JSON", "XML", "REST", "GraphQL", "WebSocket", "HTTP", "TCP", "UDP", "OAuth", "JWT", "token", "session", "cookie", "header", "request", "response", "status code"]},
                    {"weight": 1, "terms": ["import", "from ", "require", "package", "install", "build", "run", "execute", "compile", "deploy", "config", "setup", "init", "main", "app", "server", "client", "router", "controller", "model", "view", "template", "component", "service", "factory", "singleton", "observer", "strategy", "adapter", "decorator", "proxy", "facade"]},
                ],
                patterns=[r"```\w+", r"import\s+\w+", r"from\s+\w+\s+import", r"function\s+\w+", r"class\s+\w+", r"def\s+\w+", r"const\s+\w+\s*=", r"let\s+\w+\s*=", r"var\s+\w+\s*=", r"public\s+class", r"private\s+", r"protected\s+", r"@\w+\s*\(", r"#\s*TODO", r"#\s*FIXME", r"//\s*TODO"],
                extensions=[".py", ".js", ".ts", ".tsx", ".jsx", ".go", ".rs", ".java", ".cpp", ".c", ".h", ".hpp", ".cs", ".rb", ".php", ".swift", ".kt", ".scala", ".r", ".m", ".mm"],
            ),
            ClassificationRule(
                name="AI/ML文档", color="magenta",
                keywords=[
                    {"weight": 3, "terms": ["neural network", "deep learning", "machine learning", "transformer", "GPT", "BERT", "LLM", "大模型", "人工智能", "机器学习", "深度学习", "神经网络", "训练", "推理", "fine-tune", "微调", "prompt", "embedding", "向量", "token", "attention", "gradient", "loss function", "optimizer", "epoch", "batch", "dataset", "label", "feature", "model", "prediction", "classification", "regression", "clustering", "NLP", "CV", "RL", "reinforcement learning"]},
                    {"weight": 2, "terms": ["PyTorch", "TensorFlow", "scikit-learn", "pandas", "numpy", "matplotlib", "seaborn", "huggingface", "openai", "langchain", "RAG", "agent", "chain-of-thought", "few-shot", "zero-shot", "temperature", "top-k", "top-p", "beam search", "perplexity", "BLEU", "ROUGE", "F1 score", "accuracy", "precision", "recall", "AUC", "ROC"]},
                    {"weight": 1, "terms": ["tensor", "activation", "softmax", "sigmoid", "relu", "dropout", "batch norm", "layer norm", "convolution", "pooling", "encoder", "decoder", "attention head", "self-attention", "cross-attention", "positional encoding", "tokenizer", "vocabulary", "corpus", "pretrained", "checkpoint", "inference", "serving", "ONNX", "quantization"]},
                ],
                patterns=[r"import\s+(torch|tensorflow|numpy|pandas|sklearn)", r"from\s+(transformers|langchain|openai)", r"model\.(train|eval|predict)", r"nn\.Module", r"tf\.keras", r"\.fit\(", r"\.predict\(", r"\.transform\("],
                extensions=[".ipynb", ".pt", ".pth", ".onnx", ".h5", ".pkl", ".joblib"],
            ),
            ClassificationRule(
                name="教程/指南", color="green",
                keywords=[
                    {"weight": 3, "terms": ["教程", "指南", "入门", "快速开始", "step by step", "how to", "getting started", "tutorial", "guide", "walkthrough", "beginner", "learn", "lesson", "chapter", "练习", "实战", "案例", "example", "demo", "sample"]},
                    {"weight": 2, "terms": ["第一步", "第二步", "接下来", "然后", "最后", "首先", "安装", "配置", "运行", "测试", "验证", "完成", "注意", "提示", "警告", "重要", "说明", "参考", "链接", "下载"]},
                    {"weight": 1, "terms": ["click", "open", "navigate", "follow", "copy", "paste", "enter", "select", "choose", "type", "press", "click", "double-click", "right-click", "drag", "drop", "scroll", "hover"]},
                ],
                patterns=[r"#{1,4}\s+(步骤|Step|Chapter|第.+章|第.+节)", r"\d+\.\s+\w+", r"```bash", r"```shell", r"\*\*注意", r"> \[!", r"💡", r"📌", r"✅"],
                extensions=[".md", ".rst", ".txt", ".adoc"],
            ),
            ClassificationRule(
                name="财务/商业", color="yellow",
                keywords=[
                    {"weight": 3, "terms": ["营收", "利润", "资产负债", "现金流", "收入", "支出", "预算", "成本", "投资", "回报", "ROI", "毛利率", "净利率", "EBITDA", "revenue", "profit", "loss", "income", "expense", "budget", "forecast", "quarterly", "annual report", "财报", "年报", "季报", "招股书", "IPO"]},
                    {"weight": 2, "terms": ["同比增长", "环比", "财务报表", "资产负债表", "利润表", "现金流量表", "审计", "税务", "汇率", "股价", "市值", "估值", "融资", "并购", "收购", "战略合作", "市场份额", "复合增长率", "CAGR", "YoY", "QoQ", "GMV", "ARPU", "LTV", "CAC"]},
                    {"weight": 1, "terms": ["美元", "万元", "亿元", "百万", "十亿", "billion", "million", "thousand", "USD", "CNY", "EUR", "JPY", "GBP", "财务年度", "会计期间", "折旧", "摊销", "商誉", "无形资产", "固定资产", "流动资产", "流动负债"]},
                ],
                patterns=[r"\$[\d,]+\.?\d*\s*(million|billion|万|亿)?", r"[\d,]+\.?\d*\s*(万元|亿元|百万|十亿|dollars|USD)", r"\d+\.?\d*%"],
                extensions=[".xlsx", ".xls", ".csv", ".pdf", ".docx"],
            ),
            ClassificationRule(
                name="笔记/备忘", color="blue",
                keywords=[
                    {"weight": 3, "terms": ["TODO", "FIXME", "NOTE", "HACK", "XXX", "待办", "备忘", "笔记", "记录", "想法", "灵感", "reminder", "memo", "scratch", "draft"]},
                    {"weight": 2, "terms": ["记得", "别忘了", "重要", "紧急", "稍后", "明天", "下周", "会议", "讨论", "确认", "审批", "反馈", "跟进", "待定", "进行中", "已完成", "已取消"]},
                    {"weight": 1, "terms": ["idea", "thought", "random", "quick note", "scratch pad", "wip", "work in progress", "draft", "rough", "temp", "临时"]},
                ],
                patterns=[r"TODO\s*[:\(]?", r"FIXME\s*[:\(]?", r"NOTE\s*[:\(]?", r"HACK\s*[:\(]?", r"- \[ \]", r"- \[x\]", r"\*\*TODO\*\*", r"#\s*TODO"],
                extensions=[".md", ".txt", ".org", ".rst"],
            ),
            ClassificationRule(
                name="配置文件", color="gray",
                keywords=[
                    {"weight": 3, "terms": ["version", "dependencies", "scripts", "config", "settings", "environment", "production", "development", "staging", "test"]},
                    {"weight": 2, "terms": ["host", "port", "database", "username", "password", "timeout", "retry", "cache", "logging", "debug", "verbose", "enable", "disable", "true", "false"]},
                    {"weight": 1, "terms": ["name", "description", "author", "license", "repository", "homepage", "main", "entry", "output", "input", "source", "target", "build", "dist", "src", "lib", "bin"]},
                ],
                patterns=[r"^\w+\s*[:=]\s*", r"^\[[\w.]+\]", r"^\s+\w+\s*=", r"export\s+\w+", r"set\s+\w+"],
                extensions=[".yaml", ".yml", ".toml", ".ini", ".cfg", ".conf", ".env", ".json", ".xml", ".properties"],
            ),
            ClassificationRule(
                name="日志文件", color="red",
                keywords=[
                    {"weight": 3, "terms": ["ERROR", "WARNING", "INFO", "DEBUG", "TRACE", "CRITICAL", "FATAL", "exception", "stacktrace", "traceback"]},
                    {"weight": 2, "terms": ["started", "stopped", "connected", "disconnected", "failed", "success", "timeout", "refused", "denied", "unauthorized", "forbidden", "not found", "internal server", "bad request"]},
                    {"weight": 1, "terms": ["pid", "thread", "timestamp", "level", "logger", "handler", "formatter", "appender", "rolling", "rotation", "archive", "compress"]},
                ],
                patterns=[r"\d{4}-\d{2}-\d{2}[T ]\d{2}:\d{2}:\d{2}", r"\[(ERROR|WARN|INFO|DEBUG|TRACE)\]", r"Exception in thread", r"Traceback \(most recent", r"at\s+\w+\.\w+\(", r"Caused by:", r"java\.lang\.\w+Exception"],
                extensions=[".log", ".logs", ".out", ".err"],
            ),
            ClassificationRule(
                name="数据文件", color="yellow",
                keywords=[
                    {"weight": 2, "terms": ["id", "name", "email", "phone", "address", "city", "country", "date", "time", "amount", "price", "quantity", "status", "type", "category", "description", "created_at", "updated_at"]},
                    {"weight": 1, "terms": ["null", "true", "false", "array", "object", "string", "number", "integer", "float", "boolean", "timestamp", "uuid"]},
                ],
                patterns=[r'"id"\s*:', r'"name"\s*:', r'"email"\s*:', r'\[\s*\{', r'\{\s*"[^"]+"\s*:'],
                extensions=[".json", ".csv", ".tsv", ".xml", ".yaml", ".yml", ".parquet", ".avro"],
            ),
        ]
        self._compile_patterns()

    def _compile_patterns(self):
        """Pre-compile regex patterns for performance."""
        self._compiled_patterns = {}
        for rule in self.rules:
            compiled = []
            for pattern in rule.patterns:
                try:
                    compiled.append(re.compile(pattern, re.IGNORECASE | re.MULTILINE))
                except re.error:
                    pass
            self._compiled_patterns[rule.name] = compiled

    def classify(self, content, extension="", filename=""):
        """Classify content and return (category_name, confidence, matched_tags)."""
        scores = {}
        all_tags = []

        for rule in self.rules:
            score = 0.0
            tags = []

            # Extension matching
            if extension and extension.lower() in [e.lower() for e in rule.extensions]:
                score += 2.0
                tags.append(TagResult(f"扩展名匹配: {extension}", 2.0, "extension", rule.color))

            # Keyword matching
            content_lower = content.lower()
            for kw_group in rule.keywords:
                weight = kw_group.get("weight", 1)
                terms = kw_group.get("terms", [])
                match_count = 0
                for term in terms:
                    if term.lower() in content_lower:
                        match_count += 1
                        tag_score = weight * (1.0 / max(1, len(terms) * 0.3))
                        tags.append(TagResult(term, tag_score, "keyword", rule.color))
                if match_count > 0:
                    score += weight * min(match_count, 5) * 0.5

            # Pattern matching
            compiled = self._compiled_patterns.get(rule.name, [])
            for pattern in compiled:
                matches = pattern.findall(content)
                if matches:
                    score += len(matches) * 0.5
                    tags.append(TagResult(f"模式匹配: {pattern.pattern[:30]}", len(matches) * 0.5, "pattern", rule.color))

            if score > 0:
                scores[rule.name] = score
                all_tags.extend(tags)

        if not scores:
            return "未分类", 0.0, []

        # Normalize scores
        max_score = max(scores.values())
        best_category = max(scores, key=scores.get)
        confidence = min(1.0, scores[best_category] / max(max_score, 1.0))

        # Get color for best category
        best_color = "white"
        for rule in self.rules:
            if rule.name == best_category:
                best_color = rule.color
                break

        return best_category, confidence, all_tags


# ============================================================
# File Analyzer
# ============================================================

class FileAnalyzer:
    """Analyzes individual files and generates classification results."""

    # Binary file signatures
    BINARY_SIGNATURES = [
        b"\x89PNG", b"\xff\xd8\xff", b"GIF8", b"\x00\x00\x01\x00",
        b"PK\x03\x04", b"%PDF", b"\x7fELF", b"MZ", b"\x1f\x8b",
        b"BZ", b"\xfd7zXZ", b"Rar!", b"\x25\x50\x44\x46",
    ]

    # Sensitive info patterns
    SENSITIVE_PATTERNS = [
        (r"(?i)api[_-]?key\s*[=:]\s*['\"]?[\w-]{20,}", "API Key"),
        (r"(?i)password\s*[=:]\s*['\"]?[^\s'\"]{8,}", "Password"),
        (r"(?i)secret[_-]?key\s*[=:]\s*['\"]?[\w-]{20,}", "Secret Key"),
        (r"(?i)access[_-]?token\s*[=:]\s*['\"]?[\w.-]{20,}", "Access Token"),
        (r"(?i)private[_-]?key\s*[=:]", "Private Key"),
        (r"\b[\w.-]+@[\w.-]+\.\w+\b", "Email"),
        (r"\b1[3-9]\d{9}\b", "Phone Number"),
        (r"\b\d{3}-\d{2}-\d{4}\b", "SSN"),
        (r"\b\d{16,19}\b", "Credit Card"),
    ]

    # Language detection patterns
    LANGUAGE_PATTERNS = [
        (r"import\s+\w+|from\s+\w+\s+import", "Python"),
        (r"require\s*\(|module\.exports|const\s+\w+\s*=", "JavaScript/TypeScript"),
        (r"package\s+\w+|import\s+java\.|public\s+class", "Java"),
        (r"#include\s*<|int\s+main\s*\(", "C/C++"),
        (r"func\s+\w+\s*\(|package\s+main", "Go"),
        (r"fn\s+\w+\s*\(|let\s+mut\s+", "Rust"),
        (r"use\s+\w+::|fn\s+main\s*\(\)", "Rust"),
        (r"\$\w+\s*=|<\?php", "PHP"),
        (r"func\s+\w+|var\s+\w+\s+\w+", "Swift"),
        (r"fun\s+\w+|val\s+\w+", "Kotlin"),
    ]

    def __init__(self, rule_engine=None):
        self.rule_engine = rule_engine or RuleEngine()

    def _is_binary(self, filepath):
        """Check if a file is binary based on content."""
        try:
            with open(filepath, "rb") as f:
                header = f.read(512)
            for sig in self.BINARY_SIGNATURES:
                if header.startswith(sig):
                    return True
            # Check for null bytes
            if b"\x00" in header:
                return True
            return False
        except (IOError, OSError):
            return True

    def _detect_encoding(self, filepath):
        """Simple encoding detection."""
        try:
            with open(filepath, "rb") as f:
                raw = f.read(4096)
            if raw.startswith(b"\xef\xbb\xbf"):
                return "utf-8-sig"
            if raw.startswith(b"\xff\xfe"):
                return "utf-16-le"
            if raw.startswith(b"\xfe\xff"):
                return "utf-16-be"
            try:
                raw.decode("utf-8")
                return "utf-8"
            except UnicodeDecodeError:
                try:
                    raw.decode("gbk")
                    return "gbk"
                except UnicodeDecodeError:
                    return "latin-1"
        except (IOError, OSError):
            return "utf-8"

    def _read_content(self, filepath, encoding="utf-8"):
        """Read file content with encoding fallback."""
        for enc in [encoding, "utf-8", "gbk", "latin-1"]:
            try:
                with open(filepath, "r", encoding=enc) as f:
                    return f.read()
            except (UnicodeDecodeError, IOError, OSError):
                continue
        return ""

    def _detect_language(self, content, extension):
        """Detect programming language from content."""
        ext_map = {
            ".py": "Python", ".js": "JavaScript", ".ts": "TypeScript",
            ".tsx": "TypeScript/React", ".jsx": "JavaScript/React",
            ".go": "Go", ".rs": "Rust", ".java": "Java", ".cpp": "C++",
            ".c": "C", ".cs": "C#", ".rb": "Ruby", ".php": "PHP",
            ".swift": "Swift", ".kt": "Kotlin", ".scala": "Scala",
            ".r": "R", ".m": "Objective-C", ".sh": "Shell",
            ".bash": "Shell", ".zsh": "Shell", ".ps1": "PowerShell",
            ".lua": "Lua", ".vim": "VimScript", ".sql": "SQL",
            ".html": "HTML", ".css": "CSS", ".scss": "SCSS",
            ".vue": "Vue", ".svelte": "Svelte",
        }
        if extension in ext_map:
            return ext_map[extension]

        for pattern, lang in self.LANGUAGE_PATTERNS:
            if re.search(pattern, content[:2000]):
                return lang
        return ""

    def _detect_sensitive_info(self, content):
        """Detect potentially sensitive information in content."""
        findings = []
        for pattern, label in self.SENSITIVE_PATTERNS:
            matches = re.findall(pattern, content)
            if matches:
                findings.append({
                    "type": label,
                    "count": len(matches),
                    "sample": matches[0][:20] + "..." if len(matches[0]) > 20 else matches[0],
                })
        return findings

    def _compute_hash(self, content):
        """Compute SHA-256 hash of content."""
        return hashlib.sha256(content.encode("utf-8", errors="ignore")).hexdigest()[:16]

    def analyze_file(self, filepath):
        """Analyze a single file and return FileAnalysis result."""
        start_time = time.time()
        result = FileAnalysis(filepath)

        # File metadata
        try:
            stat = os.stat(filepath)
            result.size = stat.st_size
            result.created_time = datetime.fromtimestamp(stat.st_ctime).isoformat()
            result.modified_time = datetime.fromtimestamp(stat.st_mtime).isoformat()
        except OSError:
            pass

        # Binary check
        result.is_binary = self._is_binary(filepath)
        if result.is_binary:
            result.set_category("二进制文件", 1.0, "gray")
            result.analysis_time_ms = (time.time() - start_time) * 1000
            return result

        # Read content
        result.encoding = self._detect_encoding(filepath)
        content = self._read_content(filepath, result.encoding)
        if not content:
            result.set_category("空文件", 1.0, "gray")
            result.analysis_time_ms = (time.time() - start_time) * 1000
            return result

        # Content statistics
        result.content_hash = self._compute_hash(content)
        result.line_count = content.count("\n") + (1 if content and not content.endswith("\n") else 0)
        result.word_count = len(re.findall(r"\b\w+\b", content))
        result.char_count = len(content)

        # Language detection
        result.language_hint = self._detect_language(content, result.extension)

        # Sensitive info detection
        result.sensitive_info = self._detect_sensitive_info(content)

        # Classification
        category, confidence, tags = self.rule_engine.classify(
            content, result.extension, result.filename
        )
        result.set_category(category, confidence)

        # Add top tags (limit to 10)
        sorted_tags = sorted(tags, key=lambda t: t.score, reverse=True)[:10]
        for tag in sorted_tags:
            result.add_tag(tag)

        # Add metadata tags
        if result.word_count > 10000:
            result.add_tag(TagResult("长文档", 1.0, "metadata", "yellow"))
        if result.line_count > 500:
            result.add_tag(TagResult("大文件", 1.0, "metadata", "yellow"))
        if result.sensitive_info:
            result.add_tag(TagResult("⚠️ 含敏感信息", 2.0, "metadata", "red"))

        result.analysis_time_ms = (time.time() - start_time) * 1000
        return result


# ============================================================
# Directory Scanner
# ============================================================

class DirectoryScanner:
    """Scans directories and batch-processes files."""

    SKIP_DIRS = {
        ".git", ".svn", ".hg", "__pycache__", "node_modules",
        ".venv", "venv", "env", ".env", ".tox", ".mypy_cache",
        ".pytest_cache", ".idea", ".vscode", "dist", "build",
        ".next", ".nuxt", "target", "vendor", ".bundle",
    }

    SKIP_EXTENSIONS = {
        ".pyc", ".pyo", ".class", ".o", ".obj", ".so", ".dylib",
        ".dll", ".exe", ".bin", ".dat", ".lock", ".log",
        ".min.js", ".min.css", ".map",
    }

    MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB

    def __init__(self, rule_engine=None, verbose=False):
        self.analyzer = FileAnalyzer(rule_engine)
        self.verbose = verbose
        self.results = []
        self.errors = []
        self.stats = {
            "total_files": 0,
            "processed": 0,
            "skipped": 0,
            "errors": 0,
            "total_size": 0,
            "categories": Counter(),
            "extensions": Counter(),
            "languages": Counter(),
            "total_tags": Counter(),
            "start_time": None,
            "end_time": None,
        }

    def scan(self, path, recursive=True, filter_categories=None):
        """Scan a directory or single file."""
        self.stats["start_time"] = time.time()
        target = Path(path)

        if target.is_file():
            self._process_file(target, filter_categories)
        elif target.is_dir():
            self._scan_directory(target, recursive, filter_categories)
        else:
            print(f"{Colors.RED}Error: {path} does not exist{Colors.RESET}")
            return

        self.stats["end_time"] = time.time()
        return self.results

    def _scan_directory(self, directory, recursive, filter_categories):
        """Recursively scan a directory."""
        if recursive:
            pattern = "**/*"
        else:
            pattern = "*"

        files = list(directory.glob(pattern))
        files = sorted(files, key=lambda f: f.name.lower())

        for filepath in files:
            if filepath.is_dir():
                continue

            # Skip hidden files
            if filepath.name.startswith("."):
                self.stats["skipped"] += 1
                continue

            # Skip directories
            parts = filepath.parts
            if any(part in self.SKIP_DIRS for part in parts):
                self.stats["skipped"] += 1
                continue

            # Skip extensions
            if filepath.suffix.lower() in self.SKIP_EXTENSIONS:
                self.stats["skipped"] += 1
                continue

            # Skip large files
            try:
                if filepath.stat().st_size > self.MAX_FILE_SIZE:
                    self.stats["skipped"] += 1
                    continue
            except OSError:
                self.stats["skipped"] += 1
                continue

            self._process_file(filepath, filter_categories)

    def _process_file(self, filepath, filter_categories):
        """Process a single file."""
        self.stats["total_files"] += 1

        try:
            result = self.analyzer.analyze_file(filepath)

            # Apply category filter
            if filter_categories and result.category not in filter_categories:
                self.stats["skipped"] += 1
                return

            self.results.append(result)
            self.stats["processed"] += 1
            self.stats["total_size"] += result.size
            self.stats["categories"][result.category] += 1
            self.stats["extensions"][result.extension or "无扩展名"] += 1
            if result.language_hint:
                self.stats["languages"][result.language_hint] += 1
            for tag in result.tags:
                self.stats["total_tags"][tag.name] += 1

            if self.verbose:
                color = Colors.get(result.category_color)
                print(f"  {Colors.DIM}[{result.extension or '?'}]{Colors.RESET} "
                      f"{color}{result.category}{Colors.RESET} "
                      f"{Colors.DIM}{result.filename}{Colors.RESET}")

        except Exception as e:
            self.stats["errors"] += 1
            self.errors.append({"file": str(filepath), "error": str(e)})
            if self.verbose:
                print(f"  {Colors.RED}Error: {filepath} - {e}{Colors.RESET}")


# ============================================================
# Report Exporter
# ============================================================

class ReportExporter:
    """Exports analysis results to various formats."""

    @staticmethod
    def to_json(results, stats, output_path):
        """Export results as JSON."""
        data = {
            "report_generated": datetime.now().isoformat(),
            "engine_version": __version__,
            "summary": {
                "total_files": stats["total_files"],
                "processed": stats["processed"],
                "skipped": stats["skipped"],
                "errors": stats["errors"],
                "total_size_bytes": stats["total_size"],
                "processing_time_seconds": round(
                    (stats["end_time"] or time.time()) - (stats["start_time"] or time.time()), 2
                ),
            },
            "category_distribution": dict(stats["categories"]),
            "extension_distribution": dict(stats["extensions"]),
            "language_distribution": dict(stats["languages"]),
            "files": [r.to_dict() for r in results],
        }

        with open(output_path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

        return output_path

    @staticmethod
    def to_csv(results, output_path):
        """Export results as CSV."""
        lines = ["文件路径,文件名,扩展名,大小(字节),分类,置信度,标签,语言,行数,词数,编码,是否二进制"]

        for r in results:
            tags_str = "; ".join(f"{t.name}({t.score:.1f})" for t in r.tags[:5])
            line = (
                f'"{r.filepath}","{r.filename}","{r.extension}",{r.size},'
                f'"{r.category}",{r.confidence:.4f},"{tags_str}",'
                f'"{r.language_hint}",{r.line_count},{r.word_count},"{r.encoding}",{r.is_binary}'
            )
            lines.append(line)

        with open(output_path, "w", encoding="utf-8") as f:
            f.write("\n".join(lines))

        return output_path

    @staticmethod
    def to_markdown(results, stats, output_path):
        """Export results as Markdown."""
        lines = [
            f"# DocTag-Engine 分类报告",
            f"",
            f"> 生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} | "
            f"引擎版本: v{__version__}",
            f"",
            f"## 📊 概览统计",
            f"",
            f"| 指标 | 数值 |",
            f"|------|------|",
            f"| 总文件数 | {stats['total_files']} |",
            f"| 已处理 | {stats['processed']} |",
            f"| 已跳过 | {stats['skipped']} |",
            f"| 错误数 | {stats['errors']} |",
            f"| 总大小 | {stats['total_size'] / 1024:.1f} KB |",
            f"",
            f"## 📁 分类分布",
            f"",
            f"| 分类 | 文件数 | 占比 |",
            f"|------|--------|------|",
        ]

        total = max(stats["processed"], 1)
        for cat, count in stats["categories"].most_common():
            pct = count / total * 100
            lines.append(f"| {cat} | {count} | {pct:.1f}% |")

        lines.extend([
            f"",
            f"## 📄 文件详情",
            f"",
            f"| 文件名 | 分类 | 置信度 | 标签 | 大小 |",
            f"|--------|------|--------|------|------|",
        ])

        for r in results:
            tags = ", ".join(t.name for t in r.tags[:3])
            size_str = f"{r.size / 1024:.1f}KB" if r.size > 1024 else f"{r.size}B"
            lines.append(f"| {r.filename} | {r.category} | {r.confidence:.0%} | {tags} | {size_str} |")

        with open(output_path, "w", encoding="utf-8") as f:
            f.write("\n".join(lines))

        return output_path


# ============================================================
# TUI Dashboard
# ============================================================

class TUIDashboard:
    """Terminal UI Dashboard for visualizing analysis results."""

    BAR_CHARS = "█▓▒░ "
    BOX_CHARS = {
        "tl": "┌", "tr": "┐", "bl": "└", "br": "┘",
        "h": "─", "v": "│", "l": "├", "r": "┤", "t": "┬", "b": "┴", "x": "┼",
    }

    def __init__(self, results, stats):
        self.results = results
        self.stats = stats

    def render(self):
        """Render the complete TUI dashboard."""
        self._clear_screen()
        self._render_header()
        self._render_summary()
        self._render_category_chart()
        self._render_extension_chart()
        self._render_language_chart()
        self._render_top_tags()
        self._render_file_list()
        self._render_footer()

    def _clear_screen(self):
        print("\033[2J\033[H", end="")

    def _render_header(self):
        title = f"🏷️  DocTag-Engine v{__version__} — 文档智能分类仪表盘"
        width = 70
        print(f"{Colors.CYAN}{Colors.BOLD}{self.BOX_CHARS['tl']}{self.BOX_CHARS['h'] * width}{self.BOX_CHARS['tr']}{Colors.RESET}")
        padding = (width - len(title) - 2) // 2
        print(f"{Colors.CYAN}{Colors.BOLD}{self.BOX_CHARS['v']}{Colors.RESET}"
              f"{' ' * padding}{Colors.BOLD}{title}{' ' * (width - len(title) - padding * 2)}{Colors.RESET}"
              f"{Colors.CYAN}{Colors.BOLD}{self.BOX_CHARS['v']}{Colors.RESET}")
        print(f"{Colors.CYAN}{Colors.BOLD}{self.BOX_CHARS['bl']}{self.BOX_CHARS['h'] * width}{self.BOX_CHARS['br']}{Colors.RESET}")
        print()

    def _render_summary(self):
        elapsed = (self.stats["end_time"] or time.time()) - (self.stats["start_time"] or time.time())
        items = [
            (f"📁 总文件数", f"{self.stats['total_files']}", Colors.WHITE),
            (f"✅ 已处理", f"{self.stats['processed']}", Colors.GREEN),
            (f"⏭️  已跳过", f"{self.stats['skipped']}", Colors.YELLOW),
            (f"❌ 错误", f"{self.stats['errors']}", Colors.RED if self.stats["errors"] > 0 else Colors.GREEN),
            (f"📦 总大小", f"{self._format_size(self.stats['total_size'])}", Colors.CYAN),
            (f"⏱️  耗时", f"{elapsed:.2f}s", Colors.MAGENTA),
        ]

        print(f"{Colors.BOLD}  📊 概览统计{Colors.RESET}")
        for i, (label, value, color) in enumerate(items):
            print(f"  {label}: {color}{Colors.BOLD}{value}{Colors.RESET}", end="")
            if (i + 1) % 3 == 0:
                print()
        if len(items) % 3 != 0:
            print()
        print()

    def _render_category_chart(self):
        print(f"{Colors.BOLD}  📂 分类分布{Colors.RESET}")
        total = max(self.stats["processed"], 1)
        max_count = max(self.stats["categories"].values()) if self.stats["categories"] else 1

        for cat, count in self.stats["categories"].most_common(8):
            pct = count / total * 100
            bar_len = int(count / max_count * 30)
            bar = self.BAR_CHARS[0] * bar_len + self.BAR_CHARS[3] * (30 - bar_len)

            # Find color for category
            color = Colors.WHITE
            for rule in (self.results[0] if self.results else []).__class__.__dict__:
                pass
            # Use a simple color mapping
            cat_colors = {
                "技术文档": Colors.CYAN, "AI/ML文档": Colors.MAGENTA,
                "教程/指南": Colors.GREEN, "财务/商业": Colors.YELLOW,
                "笔记/备忘": Colors.BLUE, "配置文件": Colors.GRAY,
                "日志文件": Colors.RED, "数据文件": Colors.YELLOW,
                "未分类": Colors.WHITE, "二进制文件": Colors.GRAY,
                "空文件": Colors.GRAY,
            }
            color = cat_colors.get(cat, Colors.WHITE)

            print(f"  {color}{cat:12s}{Colors.RESET} "
                  f"{Colors.DIM}{bar}{Colors.RESET} "
                  f"{count:>4d} ({pct:5.1f}%)")
        print()

    def _render_extension_chart(self):
        if not self.stats["extensions"]:
            return
        print(f"{Colors.BOLD}  📄 文件类型 Top 10{Colors.RESET}")
        for ext, count in self.stats["extensions"].most_common(10):
            bar_len = min(int(count / max(self.stats["extensions"].values()) * 20), 20)
            bar = self.BAR_CHARS[0] * bar_len
            print(f"  {ext or '(无)':12s} {Colors.DIM}{bar}{Colors.RESET} {count:>4d}")
        print()

    def _render_language_chart(self):
        if not self.stats["languages"]:
            return
        print(f"{Colors.BOLD}  💻 编程语言分布{Colors.RESET}")
        for lang, count in self.stats["languages"].most_common(8):
            bar_len = min(int(count / max(self.stats["languages"].values()) * 20), 20)
            bar = self.BAR_CHARS[0] * bar_len
            print(f"  {lang:20s} {Colors.DIM}{bar}{Colors.RESET} {count:>4d}")
        print()

    def _render_top_tags(self):
        if not self.stats["total_tags"]:
            return
        print(f"{Colors.BOLD}  🏷️  热门标签 Top 15{Colors.RESET}")
        for tag, count in self.stats["total_tags"].most_common(15):
            tag_display = tag[:25] + "..." if len(tag) > 25 else tag
            print(f"  {Colors.CYAN}{tag_display:28s}{Colors.RESET} {count:>4d}")
        print()

    def _render_file_list(self):
        if not self.results:
            return
        print(f"{Colors.BOLD}  📋 文件分类详情 (前20个){Colors.RESET}")
        print(f"  {'文件名':30s} {'分类':12s} {'置信度':>6s}  {'标签'}")
        print(f"  {'─' * 30} {'─' * 12} {'─' * 6}  {'─' * 20}")

        for r in self.results[:20]:
            color = Colors.get(r.category_color)
            tags = ", ".join(t.name[:12] for t in r.tags[:2])
            name = r.filename[:28] + ".." if len(r.filename) > 30 else r.filename
            print(f"  {Colors.DIM}{name:30s}{Colors.RESET} "
                  f"{color}{r.category:12s}{Colors.RESET} "
                  f"{r.confidence:>5.0%}  "
                  f"{Colors.DIM}{tags}{Colors.RESET}")

        if len(self.results) > 20:
            print(f"  {Colors.DIM}... 还有 {len(self.results) - 20} 个文件{Colors.RESET}")
        print()

    def _render_footer(self):
        print(f"{Colors.DIM}{'─' * 72}{Colors.RESET}")
        print(f"  {Colors.DIM}Powered by DocTag-Engine v{__version__} | "
              f"{Colors.CYAN}https://github.com/gitstq/DocTag-Engine{Colors.RESET}")

    @staticmethod
    def _format_size(size_bytes):
        for unit in ["B", "KB", "MB", "GB"]:
            if size_bytes < 1024:
                return f"{size_bytes:.1f}{unit}"
            size_bytes /= 1024
        return f"{size_bytes:.1f}TB"


# ============================================================
# CLI Entry Point
# ============================================================

def create_parser():
    """Create the argument parser."""
    parser = argparse.ArgumentParser(
        prog="doctag",
        description="DocTag-Engine - 轻量级文档智能分类与标签引擎",
        epilog="示例: python doctag.py scan ./docs/ --rules rules/default.yaml",
    )
    parser.add_argument("-v", "--version", action="version", version=f"%(prog)s v{__version__}")

    subparsers = parser.add_subparsers(dest="command", help="可用子命令")

    # Analyze command
    analyze_parser = subparsers.add_parser("analyze", help="分析单个文件并生成标签")
    analyze_parser.add_argument("file", help="要分析的文件路径")
    analyze_parser.add_argument("-r", "--rules", default=None, help="自定义规则文件路径")
    analyze_parser.add_argument("--no-color", action="store_true", help="禁用颜色输出")

    # Scan command
    scan_parser = subparsers.add_parser("scan", help="扫描目录并批量分类")
    scan_parser.add_argument("path", help="要扫描的目录或文件路径")
    scan_parser.add_argument("-r", "--rules", default=None, help="自定义规则文件路径")
    scan_parser.add_argument("--no-recursive", action="store_true", help="不递归扫描子目录")
    scan_parser.add_argument("--filter", default=None, help="按分类过滤 (逗号分隔)")
    scan_parser.add_argument("-v", "--verbose", action="store_true", help="详细输出")
    scan_parser.add_argument("--no-color", action="store_true", help="禁用颜色输出")

    # Dashboard command
    dash_parser = subparsers.add_parser("dashboard", help="启动TUI可视化仪表盘")
    dash_parser.add_argument("path", help="要分析的目录或文件路径")
    dash_parser.add_argument("-r", "--rules", default=None, help="自定义规则文件路径")
    dash_parser.add_argument("--no-color", action="store_true", help="禁用颜色输出")

    # Export command
    export_parser = subparsers.add_parser("export", help="导出分类报告")
    export_parser.add_argument("path", help="要分析的目录或文件路径")
    export_parser.add_argument("-f", "--format", choices=["json", "csv", "markdown", "md"],
                               default="json", help="导出格式 (默认: json)")
    export_parser.add_argument("-o", "--output", default=None, help="输出文件路径")
    export_parser.add_argument("-r", "--rules", default=None, help="自定义规则文件路径")
    export_parser.add_argument("--no-color", action="store_true", help="禁用颜色输出")

    # Stats command
    stats_parser = subparsers.add_parser("stats", help="显示文件统计信息")
    stats_parser.add_argument("path", help="要分析的目录或文件路径")
    stats_parser.add_argument("-r", "--rules", default=None, help="自定义规则文件路径")
    stats_parser.add_argument("--no-color", action="store_true", help="禁用颜色输出")

    return parser


def cmd_analyze(args):
    """Handle the analyze command."""
    if args.no_color:
        Colors.disable()

    rule_engine = RuleEngine(args.rules)
    analyzer = FileAnalyzer(rule_engine)
    result = analyzer.analyze_file(args.file)

    # Display results
    color = Colors.get(result.category_color)
    print(f"\n{Colors.BOLD}{'═' * 50}{Colors.RESET}")
    print(f"{Colors.BOLD}  📄 文件分析结果{Colors.RESET}")
    print(f"{Colors.BOLD}{'═' * 50}{Colors.RESET}")
    print(f"  📁 文件路径: {Colors.CYAN}{result.filepath}{Colors.RESET}")
    print(f"  📝 文件名:   {result.filename}")
    print(f"  📎 扩展名:   {result.extension or '(无)'}")
    print(f"  📦 大小:     {result.size} bytes ({result.size / 1024:.1f} KB)")
    print(f"  📂 分类:     {color}{Colors.BOLD}{result.category}{Colors.RESET} "
          f"(置信度: {result.confidence:.0%})")
    print(f"  📊 行数:     {result.line_count}")
    print(f"  🔤 词数:     {result.word_count}")
    print(f"  🔣 字符数:   {result.char_count}")
    if result.language_hint:
        print(f"  💻 语言:     {result.language_hint}")
    print(f"  🔐 编码:     {result.encoding}")
    print(f"  🆔 Hash:     {result.content_hash}")
    print(f"  ⏱️  分析耗时: {result.analysis_time_ms:.2f}ms")

    if result.tags:
        print(f"\n{Colors.BOLD}  🏷️  标签 ({len(result.tags)}个){Colors.RESET}")
        for tag in result.tags:
            tag_color = Colors.get(tag.color)
            bar = "█" * int(tag.score * 5)
            print(f"    {tag_color}{tag.name:25s}{Colors.RESET} "
                  f"{Colors.DIM}{bar}{Colors.RESET} {tag.score:.2f} [{tag.source}]")

    if result.sensitive_info:
        print(f"\n{Colors.RED}{Colors.BOLD}  ⚠️  敏感信息检测{Colors.RESET}")
        for info in result.sensitive_info:
            print(f"    {Colors.RED}● {info['type']}: {info['count']}处 "
                  f"(示例: {info['sample']}){Colors.RESET}")

    print(f"\n{Colors.BOLD}{'═' * 50}{Colors.RESET}\n")

    return result


def cmd_scan(args):
    """Handle the scan command."""
    if args.no_color:
        Colors.disable()

    rule_engine = RuleEngine(args.rules)
    scanner = DirectoryScanner(rule_engine, verbose=args.verbose)

    filter_cats = None
    if args.filter:
        filter_cats = [c.strip() for c in args.filter.split(",")]

    print(f"\n{Colors.BOLD}🔍 正在扫描: {args.path}{Colors.RESET}\n")
    scanner.scan(args.path, recursive=not args.no_recursive, filter_categories=filter_cats)

    # Display summary
    stats = scanner.stats
    elapsed = (stats["end_time"] or time.time()) - (stats["start_time"] or time.time())

    print(f"\n{Colors.BOLD}{'─' * 50}{Colors.RESET}")
    print(f"{Colors.BOLD}  📊 扫描完成{Colors.RESET}")
    print(f"{Colors.BOLD}{'─' * 50}{Colors.RESET}")
    print(f"  ✅ 处理: {Colors.GREEN}{stats['processed']}{Colors.RESET}  "
          f"⏭️  跳过: {Colors.YELLOW}{stats['skipped']}{Colors.RESET}  "
          f"❌ 错误: {Colors.RED}{stats['errors']}{Colors.RESET}")
    print(f"  ⏱️  耗时: {elapsed:.2f}s  "
          f"📦 总大小: {TUIDashboard._format_size(stats['total_size'])}")

    if stats["categories"]:
        print(f"\n{Colors.BOLD}  📂 分类统计:{Colors.RESET}")
        for cat, count in stats["categories"].most_common():
            pct = count / max(stats["processed"], 1) * 100
            print(f"    {cat:15s} {count:>4d} ({pct:5.1f}%)")

    print()


def cmd_dashboard(args):
    """Handle the dashboard command."""
    if args.no_color:
        Colors.disable()

    rule_engine = RuleEngine(args.rules)
    scanner = DirectoryScanner(rule_engine)
    scanner.scan(args.path)

    if not scanner.results:
        print(f"{Colors.YELLOW}未找到可分析的文件{Colors.RESET}")
        return

    dashboard = TUIDashboard(scanner.results, scanner.stats)
    dashboard.render()


def cmd_export(args):
    """Handle the export command."""
    if args.no_color:
        Colors.disable()

    rule_engine = RuleEngine(args.rules)
    scanner = DirectoryScanner(rule_engine)
    scanner.scan(args.path)

    if not scanner.results:
        print(f"{Colors.YELLOW}未找到可分析的文件{Colors.RESET}")
        return

    # Determine output path
    if args.output:
        output_path = args.output
    else:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        ext_map = {"json": ".json", "csv": ".csv", "markdown": ".md", "md": ".md"}
        output_path = f"doctag_report_{timestamp}{ext_map[args.format]}"

    # Export
    fmt = args.format
    if fmt == "md":
        fmt = "markdown"

    if fmt == "json":
        ReportExporter.to_json(scanner.results, scanner.stats, output_path)
    elif fmt == "csv":
        ReportExporter.to_csv(scanner.results, output_path)
    elif fmt == "markdown":
        ReportExporter.to_markdown(scanner.results, scanner.stats, output_path)

    print(f"{Colors.GREEN}✅ 报告已导出: {output_path}{Colors.RESET}")
    print(f"   包含 {len(scanner.results)} 个文件的分析结果")


def cmd_stats(args):
    """Handle the stats command."""
    if args.no_color:
        Colors.disable()

    rule_engine = RuleEngine(args.rules)
    scanner = DirectoryScanner(rule_engine)
    scanner.scan(args.path)

    stats = scanner.stats
    elapsed = (stats["end_time"] or time.time()) - (stats["start_time"] or time.time())

    print(f"\n{Colors.BOLD}📊 文件统计信息{Colors.RESET}\n")
    print(f"  扫描路径:  {args.path}")
    print(f"  总文件数:  {stats['total_files']}")
    print(f"  已处理:    {stats['processed']}")
    print(f"  已跳过:    {stats['skipped']}")
    print(f"  错误数:    {stats['errors']}")
    print(f"  总大小:    {TUIDashboard._format_size(stats['total_size'])}")
    print(f"  处理耗时:  {elapsed:.2f}s")
    print(f"  平均速度:  {stats['processed'] / max(elapsed, 0.001):.1f} 文件/秒")

    if stats["extensions"]:
        print(f"\n{Colors.BOLD}  📄 扩展名分布:{Colors.RESET}")
        for ext, count in stats["extensions"].most_common(15):
            pct = count / max(stats["processed"], 1) * 100
            print(f"    {ext or '(无)':12s} {count:>4d} ({pct:5.1f}%)")

    if stats["languages"]:
        print(f"\n{Colors.BOLD}  💻 语言分布:{Colors.RESET}")
        for lang, count in stats["languages"].most_common(10):
            print(f"    {lang:20s} {count:>4d}")

    print()


def main():
    """Main entry point."""
    parser = create_parser()
    args = parser.parse_args()

    if not args.command:
        parser.print_help()
        sys.exit(0)

    commands = {
        "analyze": cmd_analyze,
        "scan": cmd_scan,
        "dashboard": cmd_dashboard,
        "export": cmd_export,
        "stats": cmd_stats,
    }

    handler = commands.get(args.command)
    if handler:
        handler(args)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
