"""Framework detection utilities."""

import os
from pathlib import Path
from typing import Optional, Tuple

from ..models import Framework


def detect_framework(project_path: Path) -> Tuple[Framework, str]:
    """
    Detect the API framework used in the project.

    Returns:
        Tuple of (Framework enum, reasoning)
    """
    # Check for FastAPI indicators
    if _has_fastapi_files(project_path):
        return Framework.FASTAPI, "Detected FastAPI via app definition or requirements"

    # Check for Flask indicators
    if _has_flask_files(project_path):
        return Framework.FLASK, "Detected Flask via app definition or requirements"

    # Check for Django indicators
    if _has_django_files(project_path):
        return Framework.DJANGO, "Detected Django via settings or manage.py"

    # Check for Spring/Java indicators
    if _has_spring_files(project_path):
        return Framework.SPRING, "Detected Spring via pom.xml or Maven structure"

    # Try to detect from source code
    source_framework = _detect_from_source(project_path)
    if source_framework:
        return source_framework, f"Detected {source_framework.value} from source code"

    return Framework.UNKNOWN, "Could not detect framework automatically"


def _has_fastapi_files(path: Path) -> bool:
    """Check for FastAPI indicators."""
    # Check requirements.txt or pyproject.toml
    for req_file in ["requirements.txt", "pyproject.toml", "setup.py"]:
        req_path = path / req_file
        if req_path.exists():
            content = req_path.read_text(encoding="utf-8", errors="ignore")
            if "fastapi" in content.lower():
                return True

    # Check for main.py or app.py with FastAPI import
    for py_file in path.glob("*.py"):
        if py_file.name.startswith("test"):
            continue
        content = py_file.read_text(encoding="utf-8", errors="ignore")
        if "from fastapi import" in content or "import fastapi" in content:
            return True
        if "FastAPI()" in content:
            return True

    return False


def _has_flask_files(path: Path) -> bool:
    """Check for Flask indicators."""
    for req_file in ["requirements.txt", "pyproject.toml", "setup.py"]:
        req_path = path / req_file
        if req_path.exists():
            content = req_path.read_text(encoding="utf-8", errors="ignore")
            # Flask but not FastAPI
            if "flask" in content.lower() and "fastapi" not in content.lower():
                return True

    for py_file in path.glob("*.py"):
        if py_file.name.startswith("test"):
            continue
        content = py_file.read_text(encoding="utf-8", errors="ignore")
        if "from flask import" in content or "import flask" in content:
            return True
        if "Flask(" in content:
            return True

    return False


def _has_django_files(path: Path) -> bool:
    """Check for Django indicators."""
    # Check for manage.py
    if (path / "manage.py").exists():
        return True

    # Check for settings.py
    for settings_file in path.rglob("settings.py"):
        if "__pycache__" not in str(settings_file):
            return True

    # Check requirements
    for req_file in ["requirements.txt", "pyproject.toml"]:
        req_path = path / req_file
        if req_path.exists():
            content = req_path.read_text(encoding="utf-8", errors="ignore")
            if "django" in content.lower():
                return True

    return False


def _has_spring_files(path: Path) -> bool:
    """Check for Spring/Java indicators."""
    # Check for pom.xml or build.gradle
    for build_file in ["pom.xml", "build.gradle", "build.gradle.kts"]:
        if (path / build_file).exists():
            content = (path / build_file).read_text(encoding="utf-8", errors="ignore")
            if "spring" in content.lower():
                return True

    # Check for Java source files
    for java_file in path.rglob("*.java"):
        if "@RestController" in java_file.read_text(encoding="utf-8", errors="ignore"):
            return True
        if "@RequestMapping" in java_file.read_text(encoding="utf-8", errors="ignore"):
            return True

    return False


def _detect_from_source(path: Path) -> Optional[Framework]:
    """Try to detect framework from source code patterns."""
    # FastAPI decorators
    fastapi_patterns = ["@app.get", "@app.post", "@router.get", "@router.post"]
    # Flask decorators
    flask_patterns = ["@app.route", "@ Blueprint"]
    # Django patterns
    django_patterns = ["path(", "re_path("]

    for py_file in path.rglob("*.py"):
        if "__pycache__" in str(py_file):
            continue
        try:
            content = py_file.read_text(encoding="utf-8", errors="ignore")

            for pattern in fastapi_patterns:
                if pattern in content:
                    return Framework.FASTAPI

            for pattern in flask_patterns:
                if pattern in content:
                    return Framework.FLASK

            for pattern in django_patterns:
                if pattern in content:
                    return Framework.DJANGO
        except Exception:
            continue

    return None