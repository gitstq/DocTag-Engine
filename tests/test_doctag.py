"""Unit tests for DocTag-Engine."""

import json
import os
import sys
import tempfile
import unittest

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from doctag import (
    Colors, TagResult, FileAnalysis, FileAnalyzer,
    RuleEngine, ClassificationRule, DirectoryScanner,
    ReportExporter, SimpleYAMLParser, __version__,
)


class TestColors(unittest.TestCase):
    """Test ANSI color utilities."""

    def test_color_map(self):
        self.assertIsNotNone(Colors.get("red"))
        self.assertIsNotNone(Colors.get("green"))
        self.assertIsNotNone(Colors.get("cyan"))
        self.assertEqual(Colors.get("nonexistent", "white"), "white")

    def test_disable_colors(self):
        Colors.disable()
        self.assertEqual(Colors.RED, "")
        self.assertEqual(Colors.GREEN, "")


class TestTagResult(unittest.TestCase):
    """Test TagResult data model."""

    def test_creation(self):
        tag = TagResult("test", 0.8, "keyword", "cyan")
        self.assertEqual(tag.name, "test")
        self.assertAlmostEqual(tag.score, 0.8)
        self.assertEqual(tag.source, "keyword")

    def test_to_dict(self):
        tag = TagResult("test", 0.8, "keyword", "cyan")
        d = tag.to_dict()
        self.assertEqual(d["name"], "test")
        self.assertEqual(d["source"], "keyword")

    def test_repr(self):
        tag = TagResult("test", 0.8, "keyword", "cyan")
        self.assertIn("test", repr(tag))


class TestFileAnalysis(unittest.TestCase):
    """Test FileAnalysis data model."""

    def test_creation(self):
        analysis = FileAnalysis("/tmp/test.md")
        self.assertEqual(analysis.filename, "test.md")
        self.assertEqual(analysis.extension, ".md")
        self.assertEqual(analysis.category, "未分类")

    def test_add_tag(self):
        analysis = FileAnalysis("/tmp/test.md")
        analysis.add_tag(TagResult("tag1", 0.5, "keyword"))
        analysis.add_tag(TagResult("tag2", 0.9, "pattern"))
        self.assertEqual(len(analysis.tags), 2)
        self.assertEqual(analysis.tags[0].name, "tag2")  # Sorted by score

    def test_set_category(self):
        analysis = FileAnalysis("/tmp/test.md")
        analysis.set_category("技术文档", 0.85, "cyan")
        self.assertEqual(analysis.category, "技术文档")
        self.assertAlmostEqual(analysis.confidence, 0.85)

    def test_to_dict(self):
        analysis = FileAnalysis("/tmp/test.md")
        analysis.set_category("技术文档", 0.85)
        d = analysis.to_dict()
        self.assertEqual(d["category"], "技术文档")
        self.assertIn("tags", d)


class TestSimpleYAMLParser(unittest.TestCase):
    """Test the simple YAML parser."""

    def test_parse_basic(self):
        with tempfile.NamedTemporaryFile(mode="w", suffix=".yaml", delete=False) as f:
            f.write("name: test\n")
            f.write("version: 1.0\n")
            f.write("enabled: true\n")
            f.write("disabled: false\n")
            f.write("count: 42\n")
            f.write("price: 3.14\n")
            filepath = f.name

        try:
            result = SimpleYAMLParser.parse(filepath)
            self.assertEqual(result["name"], "test")
            self.assertEqual(result["version"], 1.0)
            self.assertTrue(result["enabled"])
            self.assertFalse(result["disabled"])
            self.assertEqual(result["count"], 42)
        finally:
            os.unlink(filepath)

    def test_parse_nonexistent(self):
        result = SimpleYAMLParser.parse("/nonexistent/file.yaml")
        self.assertEqual(result, {})


class TestRuleEngine(unittest.TestCase):
    """Test the classification rule engine."""

    def test_default_rules(self):
        engine = RuleEngine()
        self.assertGreater(len(engine.rules), 0)

    def test_classify_tech_doc(self):
        engine = RuleEngine()
        content = """
# API Documentation

This document describes the REST API endpoints for our service.

## Installation

```bash
pip install mypackage
```

## Usage

```python
import mypackage
from mypackage import Client

client = Client()
response = client.get("/api/v1/users")
```

## Configuration

Set the following environment variables:
- API_KEY: your api key
- HOST: server hostname
- PORT: 8080

## Functions

- `get_user(id)` - Fetch user by ID
- `create_user(data)` - Create new user
- `delete_user(id)` - Remove user
"""
        category, confidence, tags = engine.classify(content, ".md")
        self.assertIn(category, ["技术文档", "教程/指南"])
        self.assertGreater(confidence, 0.0)
        self.assertGreater(len(tags), 0)

    def test_classify_ai_doc(self):
        engine = RuleEngine()
        content = """
# Deep Learning with Transformers

This tutorial covers training a neural network using PyTorch.

## Model Architecture

We use a transformer model with multi-head attention mechanism.
The model is pretrained on a large corpus.

## Training

```python
import torch
from transformers import AutoModelForSequenceClassification

model = AutoModelForSequenceClassification.from_pretrained("bert-base-uncased")
optimizer = torch.optim.AdamW(model.parameters(), lr=2e-5)

for epoch in range(num_epochs):
    model.train()
    loss = model(input_ids, labels=labels).loss
    loss.backward()
    optimizer.step()
```

## Evaluation

We measure accuracy, precision, recall, and F1 score.
"""
        category, confidence, tags = engine.classify(content, ".md")
        self.assertIn(category, ["AI/ML文档", "教程/指南", "技术文档"])
        self.assertGreater(confidence, 0.0)

    def test_classify_config(self):
        engine = RuleEngine()
        content = """
version: "3.8"
services:
  web:
    build: .
    ports:
      - "8080:8080"
    environment:
      - DATABASE_HOST=localhost
      - DATABASE_PORT=5432
      - REDIS_URL=redis://localhost:6379
    depends_on:
      - db
      - redis
"""
        category, confidence, tags = engine.classify(content, ".yaml")
        self.assertIn(category, ["配置文件", "技术文档"])

    def test_classify_log(self):
        engine = RuleEngine()
        content = """
2024-01-15 10:23:45 [INFO] Application started on port 8080
2024-01-15 10:23:46 [DEBUG] Loading configuration from /etc/app/config.yaml
2024-01-15 10:23:47 [WARN] Connection pool size is below recommended minimum
2024-01-15 10:23:48 [ERROR] Failed to connect to database: Connection refused
2024-01-15 10:23:49 [ERROR] Exception in thread "main" java.lang.NullPointerException
Traceback (most recent call last):
  at com.example.App.main(App.java:15)
"""
        category, confidence, tags = engine.classify(content, ".log")
        self.assertEqual(category, "日志文件")
        self.assertGreater(confidence, 0.0)

    def test_classify_empty(self):
        engine = RuleEngine()
        category, confidence, tags = engine.classify("", ".bin")
        # Empty content with non-matching extension should have low confidence
        self.assertLessEqual(confidence, 0.5)


class TestFileAnalyzer(unittest.TestCase):
    """Test the file analyzer."""

    def setUp(self):
        self.engine = RuleEngine()
        self.analyzer = FileAnalyzer(self.engine)

    def test_analyze_text_file(self):
        with tempfile.NamedTemporaryFile(mode="w", suffix=".md", delete=False, encoding="utf-8") as f:
            f.write("# API Documentation\n\nThis is a test API document.\n\n"
                    "```python\nimport requests\nresponse = requests.get('https://api.example.com')\n```\n")
            filepath = f.name

        try:
            result = self.analyzer.analyze_file(filepath)
            self.assertEqual(result.filename.endswith(".md"), True)
            self.assertGreater(result.line_count, 0)
            self.assertGreater(result.word_count, 0)
            self.assertNotEqual(result.category, "未分类")
        finally:
            os.unlink(filepath)

    def test_analyze_empty_file(self):
        with tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=False) as f:
            f.write("")
            filepath = f.name

        try:
            result = self.analyzer.analyze_file(filepath)
            self.assertEqual(result.category, "空文件")
        finally:
            os.unlink(filepath)

    def test_analyze_binary_file(self):
        with tempfile.NamedTemporaryFile(mode="wb", suffix=".bin", delete=False) as f:
            f.write(b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR")
            filepath = f.name

        try:
            result = self.analyzer.analyze_file(filepath)
            self.assertEqual(result.category, "二进制文件")
            self.assertTrue(result.is_binary)
        finally:
            os.unlink(filepath)

    def test_sensitive_info_detection(self):
        with tempfile.NamedTemporaryFile(mode="w", suffix=".env", delete=False) as f:
            f.write('API_KEY=sk-1234567890abcdefghijklmnopqrst\n'
                    'DATABASE_PASSWORD=super_secret_password_123\n'
                    'ADMIN_EMAIL=admin@example.com\n')
            filepath = f.name

        try:
            result = self.analyzer.analyze_file(filepath)
            self.assertGreater(len(result.sensitive_info), 0)
        finally:
            os.unlink(filepath)

    def test_content_hash(self):
        with tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=False) as f:
            f.write("Hello, World!")
            filepath = f.name

        try:
            result = self.analyzer.analyze_file(filepath)
            self.assertEqual(len(result.content_hash), 16)
        finally:
            os.unlink(filepath)


class TestDirectoryScanner(unittest.TestCase):
    """Test the directory scanner."""

    def setUp(self):
        self.temp_dir = tempfile.mkdtemp()
        # Create test files
        test_files = {
            "readme.md": "# Project README\n\nThis is a getting started guide.\n## Installation\n```bash\nnpm install\n```",
            "config.yaml": "version: 1.0\nhost: localhost\nport: 8080\ndebug: true",
            "app.py": "import os\nfrom flask import Flask\n\napp = Flask(__name__)\n\n@app.route('/api')\ndef api():\n    return {'status': 'ok'}",
            "notes.md": "# TODO List\n\n- [ ] Fix the bug\n- [x] Write tests\n\nFIXME: This needs attention\n",
            "data.json": '{"users": [{"id": 1, "name": "Alice", "email": "alice@example.com"}]}',
        }
        for name, content in test_files.items():
            with open(os.path.join(self.temp_dir, name), "w", encoding="utf-8") as f:
                f.write(content)

    def tearDown(self):
        import shutil
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def test_scan_directory(self):
        scanner = DirectoryScanner()
        results = scanner.scan(self.temp_dir)
        self.assertEqual(len(results), 5)
        self.assertGreater(scanner.stats["processed"], 0)

    def test_category_distribution(self):
        scanner = DirectoryScanner()
        scanner.scan(self.temp_dir)
        self.assertGreater(len(scanner.stats["categories"]), 0)

    def test_extension_distribution(self):
        scanner = DirectoryScanner()
        scanner.scan(self.temp_dir)
        self.assertGreater(len(scanner.stats["extensions"]), 0)


class TestReportExporter(unittest.TestCase):
    """Test the report exporter."""

    def setUp(self):
        self.temp_dir = tempfile.mkdtemp()
        # Create test files
        for i in range(3):
            with open(os.path.join(self.temp_dir, f"test{i}.py"), "w") as f:
                f.write(f"# Test file {i}\nimport os\nprint('hello')\n")

        scanner = DirectoryScanner()
        scanner.scan(self.temp_dir)
        self.results = scanner.results
        self.stats = scanner.stats

    def tearDown(self):
        import shutil
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def test_json_export(self):
        output = os.path.join(self.temp_dir, "report.json")
        ReportExporter.to_json(self.results, self.stats, output)
        self.assertTrue(os.path.exists(output))
        with open(output, "r") as f:
            data = json.load(f)
        self.assertIn("summary", data)
        self.assertIn("files", data)
        self.assertEqual(len(data["files"]), 3)

    def test_csv_export(self):
        output = os.path.join(self.temp_dir, "report.csv")
        ReportExporter.to_csv(self.results, output)
        self.assertTrue(os.path.exists(output))
        with open(output, "r") as f:
            content = f.read()
        self.assertIn("文件路径", content)

    def test_markdown_export(self):
        output = os.path.join(self.temp_dir, "report.md")
        ReportExporter.to_markdown(self.results, self.stats, output)
        self.assertTrue(os.path.exists(output))
        with open(output, "r") as f:
            content = f.read()
        self.assertIn("# DocTag-Engine", content)


class TestVersion(unittest.TestCase):
    """Test version info."""

    def test_version(self):
        self.assertEqual(__version__, "1.0.0")


if __name__ == "__main__":
    unittest.main()
