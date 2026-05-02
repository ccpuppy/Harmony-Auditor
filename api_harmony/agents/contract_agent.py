"""Contract Agent - analyzes OpenAPI specifications."""

import json
import re
from pathlib import Path
from typing import List, Optional, Dict, Any

from .base_agent import BaseAgent
from ..models import Endpoint, Finding, Severity, Framework
from ..utils import find_openapi_files


class ContractAgent(BaseAgent):
    """Agent that analyzes OpenAPI/Swagger specifications."""

    @property
    def agent_name(self) -> str:
        return "contract"

    def analyze(self, endpoints: Optional[List[Endpoint]] = None) -> List[Finding]:
        """
        Analyze OpenAPI specifications and find issues.

        Args:
            endpoints: Optional endpoints discovered in implementation

        Returns:
            List of Finding objects related to contract issues
        """
        self.findings = []
        self.endpoints = []

        # Find OpenAPI files
        openapi_files = find_openapi_files(self.project_path)

        if not openapi_files:
            return self.findings

        for openapi_file in openapi_files:
            self._analyze_file(openapi_file, endpoints)

        return self.findings

    def _analyze_file(self, file_path: Path, known_endpoints: Optional[List[Endpoint]]):
        """Analyze a single OpenAPI file."""
        try:
            content = file_path.read_text(encoding="utf-8")
        except Exception as e:
            return

        # Parse based on file extension
        spec = self._parse_spec(file_path, content)
        if not spec:
            return

        # Extract endpoints from spec
        self._extract_endpoints(spec, file_path.name)

        # Check for issues
        self._check_contract_issues(spec, known_endpoints)

    def _parse_spec(self, file_path: Path, content: str) -> Optional[Dict]:
        """Parse OpenAPI specification."""
        if file_path.suffix in [".yaml", ".yml"]:
            try:
                import yaml
                return yaml.safe_load(content)
            except ImportError:
                # Try simple YAML parsing
                return self._simple_yaml_parse(content)
            except Exception:
                return None
        elif file_path.suffix == ".json":
            try:
                return json.loads(content)
            except json.JSONDecodeError:
                return None

        return None

    def _simple_yaml_parse(self, content: str) -> Optional[Dict]:
        """Simple YAML parser fallback."""
        # Very basic YAML parsing for simple specs
        # In production, use proper YAML library
        try:
            # Try to at least get basic structure
            result = {}
            lines = content.split("\n")
            current_key = None
            current_list = []

            for line in lines:
                if ":" in line:
                    key = line.split(":")[0].strip()
                    value = line.split(":", 1)[1].strip()
                    if key and value:
                        result[key] = value
            return result
        except Exception:
            return None

    def _extract_endpoints(self, spec: Dict, source: str):
        """Extract endpoints from OpenAPI spec."""
        if not spec:
            return

        paths = spec.get("paths", {})
        if not paths:
            # Check forswagger 2.0 format
            paths = spec.get("swaggerPaths", {})

        for path, methods in paths.items():
            if not isinstance(methods, dict):
                continue

            for method, details in methods.items():
                if method.upper() not in ["GET", "POST", "PUT", "DELETE", "PATCH", "OPTIONS", "HEAD"]:
                    continue

                endpoint = Endpoint(
                    method=method.upper(),
                    path=self._normalize_path(path),
                    framework=Framework.UNKNOWN,
                    summary=details.get("summary"),
                    description=details.get("description"),
                    operation_id=details.get("operationId"),
                    tags=details.get("tags", []),
                    parameters=details.get("parameters", []),
                    request_body=details.get("requestBody"),
                    responses=details.get("responses", {}),
                )
                self.endpoints.append(endpoint)

    def _check_contract_issues(self, spec: Dict, known_endpoints: Optional[List[Endpoint]]):
        """Check for contract-related issues."""
        # Check for missing required标记
        self._check_required_fields(spec)

        # Check for missing common error responses
        self._check_error_responses(spec)

        # Check for missing examples
        self._check_examples(spec)

        # Check for type inconsistencies
        self._check_type_consistency(spec)

        # Check for orphaned endpoints (in spec but not in impl)
        if known_endpoints:
            self._check_orphaned_endpoints(spec, known_endpoints)

    def _check_required_fields(self, spec: Dict):
        """Check for missing required field markers."""
        paths = spec.get("paths", {})

        for path, methods in paths.items():
            if not isinstance(methods, dict):
                continue

            for method, details in methods.items():
                if not isinstance(details, dict):
                    continue

                # Check request body
                request_body = details.get("requestBody")
                if request_body:
                    content = request_body.get("content", {})
                    for media_type, schema_info in content.items():
                        schema = schema_info.get("schema", {})
                        if isinstance(schema, dict):
                            required = schema.get("required", [])
                            if isinstance(required, list) and not required:
                                # All fields optional - might be an issue
                                endpoint = self._find_endpoint(path, method)
                                if not endpoint:
                                    continue
                                self.findings.append(self._create_finding(
                                    endpoint=endpoint,
                                    severity=Severity.WARNING,
                                    title="Request body has no required fields",
                                    description="All request body fields are optional",
                                    suggestion="Consider marking essential fields as required",
                                    category="MISSING_REQUIRED_FIELDS",
                                    metadata={"path": path, "method": method}
                                ))

    def _check_error_responses(self, spec: Dict):
        """Check for missing common error responses."""
        paths = spec.get("paths", {})

        common_errors = ["400", "401", "404", "500"]

        for path, methods in paths.items():
            if not isinstance(methods, dict):
                continue

            for method, details in methods.items():
                if not isinstance(details, dict):
                    continue

                responses = details.get("responses", {})
                missing_errors = [e for e in common_errors if e not in responses]

                if missing_errors:
                    endpoint = self._find_endpoint(path, method)
                    if not endpoint:
                        continue

                    if len(missing_errors) > 2:
                        self.findings.append(self._create_finding(
                            endpoint=endpoint,
                            severity=Severity.INFO,
                            title=f"Missing common error responses: {', '.join(missing_errors)}",
                            description=f"The endpoint does not define common error responses",
                            suggestion=f"Consider adding responses for: {', '.join(missing_errors)}",
                            category="MISSING_ERROR_RESPONSES",
                            metadata={"missing": missing_errors}
                        ))

    def _check_examples(self, spec: Dict):
        """Check for missing example values."""
        paths = spec.get("paths", {})

        for path, methods in paths.items():
            if not isinstance(methods, dict):
                continue

            for method, details in methods.items():
                if not isinstance(details, dict):
                    continue

                has_examples = False

                # Check params
                for param in details.get("parameters", []):
                    if "example" in param:
                        has_examples = True
                        break

                # Check request body
                if not has_examples:
                    request_body = details.get("requestBody", {})
                    for content in request_body.get("content", {}).values():
                        if "example" in content:
                            has_examples = True
                            break

                if not has_examples:
                    endpoint = self._find_endpoint(path, method)
                    if endpoint:
                        self.findings.append(self._create_finding(
                            endpoint=endpoint,
                            severity=Severity.INFO,
                            title="Missing example values",
                            description="No example values provided in the spec",
                            suggestion="Add example values to improve API documentation",
                            category="MISSING_EXAMPLES",
                        ))

    def _check_type_consistency(self, spec: Dict):
        """Check for common type inconsistencies."""
        paths = spec.get("paths", {})

        for path, methods in paths.items():
            if not isinstance(methods, dict):
                continue

            for method, details in methods.items():
                if not isinstance(details, dict):
                    continue

                # Check parameter types for common issues
                for param in details.get("parameters", []):
                    param_type = param.get("schema", {}).get("type")
                    param_format = param.get("schema", {}).get("format")
                    param_name = param.get("name", "")

                    # Check for ID parameters that should be integer
                    if "id" in param_name.lower() and param_type == "string":
                        endpoint = self._find_endpoint(path, method)
                        if endpoint:
                            self.findings.append(self._create_finding(
                                endpoint=endpoint,
                                severity=Severity.WARNING,
                                title=f"ID parameter '{param_name}' uses string type",
                                description="ID parameters are typically integers",
                                suggestion="Consider using integer type for ID parameters",
                                category="TYPE_INCONSISTENCY",
                                metadata={"parameter": param_name, "type": param_type}
                            ))

    def _check_orphaned_endpoints(self, spec: Dict, known_endpoints: List[Endpoint]):
        """Check for endpoints in spec but not in implementation."""
        if not known_endpoints:
            return

        known_keys = {e.key for e in known_endpoints}

        for endpoint in self.endpoints:
            if endpoint.key not in known_keys:
                self.findings.append(self._create_finding(
                    endpoint=endpoint,
                    severity=Severity.CRITICAL,
                    title="Documented endpoint not implemented",
                    description=f"Endpoint {endpoint.method} {endpoint.path} is in spec but not found in code",
                    suggestion="Implement the endpoint or remove from specification",
                    category="ORPHANED_ENDPOINT",
                    metadata={"path": endpoint.path, "method": endpoint.method}
                ))

    def _find_endpoint(self, path: str, method: str) -> Optional[Endpoint]:
        """Find endpoint by path and method."""
        normalized = self._normalize_path(path)
        for ep in self.endpoints:
            if ep.method.upper() == method.upper() and ep.path == normalized:
                return ep
        return None