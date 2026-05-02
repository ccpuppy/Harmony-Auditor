"""Implementation Agent - analyzes actual API code."""

import ast
import re
from pathlib import Path
from typing import List, Optional, Dict, Any, Set, Tuple

from .base_agent import BaseAgent
from ..models import Endpoint, Finding, Severity, Framework
from ..utils import find_python_files, detect_framework


class ImplementationAgent(BaseAgent):
    """Agent that analyzes implementation code."""

    def __init__(self, project_path: Path, framework: Optional[Framework] = None):
        super().__init__(project_path)
        self.framework = framework or Framework.UNKNOWN

    @property
    def agent_name(self) -> str:
        return "implementation"

    def analyze(self, endpoints: Optional[List[Endpoint]] = None) -> List[Finding]:
        """Analyze implementation code and find issues."""
        self.findings = []
        self.endpoints = []

        # Auto-detect framework if not specified
        if self.framework == Framework.UNKNOWN:
            self.framework, _ = detect_framework(self.project_path)

        # Find and analyze source files
        Python_files = find_python_files(self.project_path)

        for py_file in Python_files:
            try:
                self._analyze_python_file(py_file)
            except Exception:
                continue

        # Check for issues
        if endpoints:
            self._check_implementation_against_contract(endpoints)

        return self.findings

    def _analyze_python_file(self, file_path: Path):
        """Analyze a single Python file for API endpoints."""
        content = file_path.read_text(encoding="utf-8")

        try:
            tree = ast.parse(content, filename=str(file_path))
        except SyntaxError:
            return

        # Find FastAPI or Flask decorators
        for node in ast.walk(tree):
            if isinstance(node, ast.FunctionDef):
                self._check_function(node, content)

    def _check_function(self, func: ast.FunctionDef, source: str):
        """Check a function for API decorators."""
        # Get decorator names
        decorators = []
        for dec in func.decorator_list:
            if isinstance(dec, ast.Name):
                decorators.append(dec.id)
            elif isinstance(dec, ast.Attribute):
                decorators.append(dec.attr)
            elif isinstance(dec, ast.Call) and isinstance(dec.func, ast.Name):
                decorators.append(dec.func.id)
            elif isinstance(dec, ast.Call) and isinstance(dec.func, ast.Attribute):
                decorators.append(dec.func.attr)

        # Check for FastAPI decorators
        for dec in decorators:
            if dec in self._get_fastapi_decorators():
                endpoint = self._extract_fastapi_endpoint(func, decorators, source)
                if endpoint:
                    self.endpoints.append(endpoint)

            # Check for Flask decorators
            if dec in ["route", "get", "post", "put", "delete", "patch"]:
                endpoint = self._extract_flask_endpoint(func, decorators, source)
                if endpoint:
                    self.endpoints.append(endpoint)

    def _get_fastapi_decorators(self) -> Set[str]:
        return {"get", "post", "put", "delete", "patch", "options", "head", "route"}

    def _extract_fastapi_endpoint(
        self,
        func: ast.FunctionDef,
        decorators: List[str],
        source: str
    ) -> Optional[Endpoint]:
        """Extract endpoint info from FastAPI function."""
        method = "GET"
        path = ""

        # Get the method from decorator
        for dec in decorators:
            if dec in ["get", "post", "put", "delete", "patch", "options", "head"]:
                method = dec.upper()
                break

        # Get the path from first decorator argument
        for dec_node in func.decorator_list:
            if isinstance(dec_node, ast.Call):
                if isinstance(dec_node.func, ast.Name):
                    if dec_node.func.id in ["get", "post", "put", "delete", "patch"]:
                        if dec_node.args:
                            if isinstance(dec_node.args[0], ast.Constant):
                                path = dec_node.args[0].value
                elif isinstance(dec_node.func, ast.Attribute):
                    if dec_node.func.attr in ["get", "post", "put", "delete", "patch"]:
                        if dec_node.args:
                            if isinstance(dec_node.args[0], ast.Constant):
                                path = dec_node.args[0].value

        if not path:
            return None

        # Get function docstring for description
        docstring = ast.get_docstring(func)

        # Check function length
        line_count = func.end_lineno - func.lineno + 1 if func.end_lineno else 0

        endpoint = Endpoint(
            method=method,
            path=self._normalize_path(path),
            framework=self.framework,
            summary=func.name,
            description=docstring,
        )

        # Check for issues
        if line_count > 30:
            self.findings.append(self._create_finding(
                endpoint=endpoint,
                severity=Severity.INFO,
                title=f"Route handler '{func.name}' is too long ({line_count} lines)",
                description="Long route handlers reduce maintainability",
                suggestion="Consider extracting business logic into separate functions",
                category="LONG_HANDLER",
                metadata={"line_count": line_count}
            ))

        # Check for missing return type hint
        if not func.returns:
            self.findings.append(self._create_finding(
                endpoint=endpoint,
                severity=Severity.INFO,
                title=f"Route handler '{func.name}' missing return type hint",
                description="Adding return type hints improves code clarity",
                suggestion="Add return type annotation to the function",
                category="MISSING_TYPE_HINT",
            ))

        return endpoint

    def _extract_flask_endpoint(
        self,
        func: ast.FunctionDef,
        decorators: List[str],
        source: str
    ) -> Optional[Endpoint]:
        """Extract endpoint info from Flask function."""
        # Look for @app.route or @bp.route decorators
        path = None
        methods = ["GET"]

        for dec_node in func.decorator_list:
            if isinstance(dec_node, ast.Call):
                # Check for route decorator with methods
                if isinstance(dec_node.func, ast.Attribute):
                    if dec_node.func.attr == "route":
                        if dec_node.args:
                            if isinstance(dec_node.args[0], ast.Constant):
                                path = dec_node.args[0].value
                        # Check for methods parameter
                        for keyword in dec_node.keywords:
                            if keyword.arg == "methods":
                                if isinstance(keyword.value, ast.List):
                                    methods = []
                                    for elt in keyword.value.elts:
                                        if isinstance(elt, ast.Constant):
                                            methods.append(elt.value.upper())
                    elif dec_node.func.attr in ["get", "post", "put", "delete", "patch"]:
                        method = dec_node.func.attr.upper()
                        if dec_node.args:
                            if isinstance(dec_node.args[0], ast.Constant):
                                path = dec_node.args[0].value

        if not path:
            return None

        docstring = ast.get_docstring(func)

        method = methods[0] if methods else "GET"

        return Endpoint(
            method=method,
            path=self._normalize_path(path),
            framework=self.framework,
            summary=func.name,
            description=docstring,
        )

    def _check_implementation_against_contract(self, contract_endpoints: List[Endpoint]):
        """Check implementation against contract endpoints."""
        impl_keys = {e.key for e in self.endpoints}

        for contract_ep in contract_endpoints:
            if contract_ep.key not in impl_keys:
                self.findings.append(self._create_finding(
                    endpoint=contract_ep,
                    severity=Severity.CRITICAL,
                    title="Implementation missing documented endpoint",
                    description=f"Endpoint {contract_ep.method} {contract_ep.path} is in spec but not implemented",
                    suggestion="Implement the endpoint or update specification",
                    category="MISSING_IMPLEMENTATION",
                    metadata={"method": contract_ep.method, "path": contract_ep.path}
                ))

        # Check for undocumented endpoints
        for impl_ep in self.endpoints:
            if impl_ep.key not in impl_keys:
                self.findings.append(self._create_finding(
                    endpoint=impl_ep,
                    severity=Severity.WARNING,
                    title="Undocumented endpoint",
                    description=f"Endpoint {impl_ep.method} {impl_ep.path} is implemented but not in spec",
                    suggestion="Add endpoint to OpenAPI specification",
                    category="UNDOCUMENTED_ENDPOINT",
                ))