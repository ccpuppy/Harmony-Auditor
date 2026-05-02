"""File discovery utilities."""

import os
from pathlib import Path
from typing import List, Optional


def find_openapi_files(project_path: Path) -> List[Path]:
    """Find OpenAPI/Swagger specification files."""
    patterns = [
        "openapi.yaml",
        "openapi.yml",
        "openapi.json",
        "swagger.yaml",
        "swagger.yml",
        "swagger.json",
        "api.yaml",
        "api.yml",
        "api.json",
        "spec.yaml",
        "spec.yml",
        "spec.json",
    ]

    found = []

    # Check root directory
    for pattern in patterns:
        file_path = project_path / pattern
        if file_path.exists():
            found.append(file_path)

    # Check common subdirectories
    for subdir in ["docs", "doc", "api", "spec", "openapi", "swagger"]:
        subdir_path = project_path / subdir
        if subdir_path.exists() and subdir_path.is_dir():
            for pattern in patterns:
                file_path = subdir_path / pattern
                if file_path.exists():
                    found.append(file_path)

    return found


def find_test_directories(project_path: Path) -> List[Path]:
    """Find test directories in the project."""
    test_dirs = []

    # Common test directory names
    test_names = ["tests", "test", "spec", "__tests__"]

    # Check root level
    for name in test_names:
        test_path = project_path / name
        if test_path.exists() and test_path.is_dir():
            test_dirs.append(test_path)

    # Check common locations like tests/, src/tests/, etc.
    for subdir in ["src", "app"]:
        for name in test_names:
            test_path = project_path / subdir / name
            if test_path.exists() and test_path.is_dir():
                test_dirs.append(test_path)

    return test_dirs


def find_source_directories(project_path: Path) -> List[Path]:
    """Find source code directories."""
    source_dirs = []
    skip_dirs = {".git", "__pycache__", "venv", ".venv", "env", ".env", "node_modules", ".tox", "tests", "test", "docs", "doc"}

    # Check if there's a src directory
    src_path = project_path / "src"
    if src_path.exists() and src_path.is_dir():
        source_dirs.append(src_path)

    # Otherwise use project root as source
    if not source_dirs:
        for item in project_path.iterdir():
            if item.is_dir() and item.name not in skip_dirs and not item.name.startswith("."):
                source_dirs.append(item)

    # Ensure project_root is always included
    if project_path not in source_dirs:
        source_dirs.insert(0, project_path)

    return source_dirs


def find_python_files(directory: Path) -> List[Path]:
    """Find all Python files in a directory."""
    if not directory.exists():
        return []

    python_files = []
    skip_dirs = {".git", "__pycache__", "venv", ".venv", "env", ".env", "node_modules", ".tox"}

    def _visit(dir_path: Path):
        try:
            for item in dir_path.iterdir():
                if item.is_dir():
                    if item.name not in skip_dirs and not item.name.startswith("."):
                        _visit(item)
                elif item.suffix == ".py":
                    python_files.append(item)
        except PermissionError:
            pass

    _visit(directory)
    return python_files


def find_java_files(directory: Path) -> List[Path]:
    """Find all Java files in a directory."""
    if not directory.exists():
        return []

    java_files = []
    skip_dirs = {".git", "target", "node_modules", ".gradle", "build"}

    def _visit(dir_path: Path):
        try:
            for item in dir_path.iterdir():
                if item.is_dir():
                    if item.name not in skip_dirs:
                        _visit(item)
                elif item.suffix == ".java":
                    java_files.append(item)
        except PermissionError:
            pass

    _visit(directory)
    return java_files