"""Unit tests for utility modules."""

import tempfile
from pathlib import Path
import pytest

from api_harmony.utils.framework_detector import detect_framework
from api_harmony.utils.file_discovery import find_openapi_files, find_python_files
from api_harmony.models import Framework


class TestFrameworkDetector:
    def test_detect_fastapi(self, tmp_path):
        """Test FastAPI detection."""
        # Create a simple FastAPI app
        app_file = tmp_path / "main.py"
        app_file.write_text("""
from fastapi import FastAPI
app = FastAPI()

@app.get("/users")
def get_users():
    pass
""")
        framework, reason = detect_framework(tmp_path)
        assert framework == Framework.FASTAPI

    def test_detect_flask(self, tmp_path):
        """Test Flask detection."""
        app_file = tmp_path / "main.py"
        app_file.write_text("""
from flask import Flask
app = Flask(__name__)

@app.route("/users")
def get_users():
    pass
""")
        framework, reason = detect_framework(tmp_path)
        assert framework == Framework.FLASK

    def test_detect_from_requirements(self, tmp_path):
        """Test detection from requirements.txt."""
        req_file = tmp_path / "requirements.txt"
        req_file.write_text("fastapi\nuvicorn\n")
        framework, reason = detect_framework(tmp_path)
        assert framework == Framework.FASTAPI

    def test_unknown_framework(self, tmp_path):
        """Test unknown framework."""
        # Empty directory
        framework, reason = detect_framework(tmp_path)
        assert framework == Framework.UNKNOWN


class TestFileDiscovery:
    def test_find_python_files(self, tmp_path):
        """Test finding Python files."""
        # Create test files
        (tmp_path / "main.py").write_text("x = 1")
        (tmp_path / "test_main.py").write_text("y = 2")
        (tmp_path / "utils.py").write_text("z = 3")

        py_files = find_python_files(tmp_path)
        assert len(py_files) == 3

    def test_find_python_files_excludes_cache(self, tmp_path):
        """Test that __pycache__ is excluded."""
        (tmp_path / "main.py").write_text("x = 1")
        cache_dir = tmp_path / "__pycache__"
        cache_dir.mkdir()
        (cache_dir / "main.pyc").write_text("")

        py_files = find_python_files(tmp_path)
        assert len(py_files) == 1

    def test_find_openapi_files(self, tmp_path):
        """Test finding OpenAPI files."""
        (tmp_path / "openapi.yaml").write_text("openapi: 3.0")
        (tmp_path / "docs").mkdir()
        (tmp_path / "docs" / "api.yaml").write_text("openapi: 3.0")

        files = find_openapi_files(tmp_path)
        assert len(files) == 2