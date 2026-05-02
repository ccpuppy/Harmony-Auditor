"""Test Agent - analyzes test coverage and assertions."""

import ast
import re
from pathlib import Path
from typing import List, Optional, Dict, Any, Set, Tuple

from .base_agent import BaseAgent
from ..models import Endpoint, Finding, Severity, Framework
from ..utils import find_test_directories, find_python_files


class TestAgent(BaseAgent):
    """Agent that analyzes test coverage and assertions."""

    def __init__(self, project_path: Path):
        super().__init__(project_path)
        self.test_coverage: Dict[str, Set[str]] = {}  # endpoint_key -> {test names}
        self.assertion_map: Dict[str, List[Dict]] = {}  # endpoint_key -> [assertions]

    @property
    def agent_name(self) -> str:
        return "test"

    def analyze(self, endpoints: Optional[List[Endpoint]] = None) -> List[Finding]:
        """Analyze tests and find coverage issues."""
        self.findings = []
        self.endpoints = []
        self.test_coverage = {}
        self.assertion_map = {}

        # Find and analyze test files
        test_dirs = find_test_directories(self.project_path)

        for test_dir in test_dirs:
            test_files = find_python_files(test_dir)
            for test_file in test_files:
                if test_file.name.startswith("test_") or test_file.name.endswith("_test.py"):
                    self._analyze_test_file(test_file)

        # Check coverage against known endpoints
        if endpoints:
            self._check_coverage(endpoints)

        return self.findings

    def _analyze_test_file(self, file_path: Path):
        """Analyze a single test file."""
        content = file_path.read_text(encoding="utf-8")

        try:
            tree = ast.parse(content, filename=str(file_path))
        except SyntaxError:
            return

        # Find test functions
        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef) and node.name.startswith("test_"):
                self._analyze_test_function(node, content)

        # Also check for pytest fixtures and parametrize
        self._check_pytest_features(tree, content)

    def _analyze_test_function(self, func: ast.FunctionDef, source: str):
        """Analyze a test function for API calls and assertions."""
        test_name = func.name

        # Look for API calls in the function
        api_calls = self._extract_api_calls(func, source)

        for call in api_calls:
            endpoint_key = call["key"]

            if endpoint_key not in self.test_coverage:
                self.test_coverage[endpoint_key] = set()
            self.test_coverage[endpoint_key].add(test_name)

            # Extract assertions
            assertions = self._extract_assertions(func, call, source)
            if endpoint_key not in self.assertion_map:
                self.assertion_map[endpoint_key] = []
            self.assertion_map[endpoint_key].extend(assertions)

    def _extract_api_calls(self, func: ast.FunctionDef, source: str) -> List[Dict]:
        """Extract API calls from test function."""
        calls = []

        # Look for common test client patterns
        for node in ast.walk(func):
            if isinstance(node, ast.Call):
                calls.extend(self._analyze_call(node, source))

        # Also do regex-based extraction for more patterns
        func_source = ast.get_source_segment(source, func)
        if func_source:
            calls.extend(self._regex_api_calls(func_source))

        return calls

    def _analyze_call(self, node: ast.Call, source: str) -> List[Dict]:
        """Analyze a single call node for API patterns."""
        calls = []

        # Pattern 1: client.get/post/etc
        if isinstance(node.func, ast.Attribute):
            if node.func.attr in ["get", "post", "put", "delete", "patch", "options", "head"]:
                method = node.func.attr.upper()
                if node.args:
                    path_arg = node.args[0]
                    if isinstance(path_arg, ast.Constant):
                        path = path_arg.value
                        calls.append({
                            "method": method,
                            "path": path,
                            "key": f"{method}:{path}"
                        })

        # Pattern 2: self.client.get/post/etc
        elif isinstance(node.func, ast.Attribute):
            if isinstance(node.func.value, ast.Attribute):
                if node.func.value.attr == "client":
                    method = node.func.attr.upper()
                    if node.args:
                        path_arg = node.args[0]
                        if isinstance(path_arg, ast.Constant):
                            path = path_arg.value
                            calls.append({
                                "method": method,
                                "path": path,
                                "key": f"{method}:{path}"
                            })

        return calls

    def _regex_api_calls(self, source: str) -> List[Dict]:
        """Use regex to extract API calls from source."""
        calls = []

        # Common patterns
        patterns = [
            r'(?:self\.)?client\.(\w+)\s*\(\s*["\']([^"\']+)["\']',  # client.get("/users")
            r'(?:self\.)?(\w+)\.request\s*\(\s*["\'](\w+)["\']\s*,\s*["\']([^"\']+)["\']',  # session.request("GET", "/users")
            r'(\w+)\s*=\s*["\']/(?:api/)?(\w+)["\']',  # path = "/users"
        ]

        for match in re.finditer(patterns[0], source):
            method = match.group(1).upper()
            path = match.group(2)
            calls.append({
                "method": method,
                "path": path,
                "key": f"{method}:{path}"
            })

        return calls

    def _extract_assertions(self, func: ast.FunctionDef, api_call: Dict, source: str) -> List[Dict]:
        """Extract assertions from test function."""
        assertions = []

        # Look for assert statements
        for node in ast.walk(func):
            if isinstance(node, ast.Assert):
                assertion = self._analyze_assertion(node, api_call, source)
                if assertion:
                    assertions.append(assertion)

        return assertions

    def _analyze_assertion(self, node: ast.Assert, api_call: Dict, source: str) -> Optional[Dict]:
        """Analyze a single assertion."""
        # Get assertion source
        assertion_text = ast.unparse(node) if hasattr(ast, 'unparse') else str(node)

        # Check for status code assertions
        status_match = re.search(r'\.status(?:_code)?\s*==\s*(\d+)', assertion_text)
        if status_match:
            return {
                "type": "status_code",
                "expected": int(status_match.group(1)),
                "actual": None,
                "source": assertion_text
            }

        # Check for JSON assertions
        json_match = re.search(r'(?:json|response)\s*\[(["\'])(.+?)\1\]', assertion_text)
        if json_match:
            return {
                "type": "json_field",
                "field": json_match.group(2),
                "source": assertion_text
            }

        # Check for response body assertions
        if "response" in assertion_text.lower() and "json" in assertion_text.lower():
            return {
                "type": "json_response",
                "source": assertion_text
            }

        return None

    def _check_pytest_features(self, tree: ast.AST, source: str):
        """Check for pytest-specific features."""
        for node in ast.walk(tree):
            # Check for @pytest.mark.parametrize
            if isinstance(node, ast.Call):
                # Look for parametrize calls
                pass

    def _check_coverage(self, endpoints: List[Endpoint]):
        """Check test coverage against known endpoints."""
        covered_keys = set(self.test_coverage.keys())
        endpoint_keys = {e.key for e in endpoints}

        # Check for uncovered endpoints
        uncovered = endpoint_keys - covered_keys

        for key in uncovered:
            # Find the endpoint
            for ep in endpoints:
                if ep.key == key:
                    self.findings.append(self._create_finding(
                        endpoint=ep,
                        severity=Severity.CRITICAL,
                        title="Endpoint has no test coverage",
                        description=f"Endpoint {ep.method} {ep.path} has no tests",
                        suggestion="Add tests for this endpoint",
                        category="UNCOVERED_ENDPOINT",
                        metadata={"endpoint": key}
                    ))

        # Check for endpoints with incomplete assertions
        for key, assertions in self.assertion_map.items():
            if len(assertions) == 0:
                continue

            # Find the endpoint
            ep = None
            for endpoint in endpoints:
                if endpoint.key == key:
                    ep = endpoint
                    break

            if not ep:
                continue

            # Check if only success path is tested
            has_error_status = any(a.get("type") == "status_code" and a.get("expected") >= 400 for a in assertions)

            if not has_error_status:
                self.findings.append(self._create_finding(
                    endpoint=ep,
                    severity=Severity.WARNING,
                    title="Only success path tested",
                    description=f"Tests only cover the success case, no error handling tested",
                    suggestion="Add tests for error cases (400, 404, 500)",
                    category="INCOMPLETE_COVERAGE",
                    metadata={"assertions_count": len(assertions)}
                ))

            # Check for status code assertions
            has_status = any(a.get("type") == "status_code" for a in assertions)
            if not has_status:
                self.findings.append(self._create_finding(
                    endpoint=ep,
                    severity=Severity.WARNING,
                    title="No status code assertion",
                    description="Test does not assert the response status code",
                    suggestion="Add explicit status code assertions",
                    category="MISSING_ASSERTION",
                ))