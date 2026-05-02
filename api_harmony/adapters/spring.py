"""Spring framework adapter."""

from pathlib import Path
from typing import List

from ..models import Endpoint, Finding, Framework


class SpringAdapter:
    """Adapter for Spring (Java) frameworks."""

    def __init__(self, project_path: Path):
        self.project_path = project_path

    def discover_endpoints(self) -> List[Endpoint]:
        """Discover all endpoints in Spring application."""
        from ..utils import find_java_files

        endpoints = []
        java_files = find_java_files(self.project_path)

        for java_file in java_files:
            try:
                content = java_file.read_text(encoding="utf-8", errors="ignore")
                endpoints.extend(self._parse_java_file(content))
            except Exception:
                continue

        return endpoints

    def _parse_java_file(self, content: str) -> List[Endpoint]:
        """Parse Java file for Spring annotations."""
        import re

        endpoints = []

        # Find @RequestMapping, @GetMapping, @PostMapping, etc.
        patterns = [
            (r'@(?:Get|Post|Put|Delete|Patch|Request)Mapping\s*\(\s*value\s*=\s*"([^"]+)"', 'GET'),
            (r'@GetMapping\s*\(\s*value\s*=\s*"([^"]+)"', 'GET'),
            (r'@PostMapping\s*\(\s*value\s*=\s*"([^"]+)"', 'POST'),
            (r'@PutMapping\s*\(\s*value\s*=\s*"([^"]+)"', 'PUT'),
            (r'@DeleteMapping\s*\(\s*value\s*=\s*"([^"]+)"', 'DELETE'),
            (r'@PatchMapping\s*\(\s*value\s*=\s*"([^"]+)"', 'PATCH'),
        ]

        for pattern, default_method in patterns:
            for match in re.finditer(pattern, content):
                path = match.group(1)

                endpoints.append(Endpoint(
                    method=default_method,
                    path=path,
                    framework=Framework.SPRING,
                ))

        return endpoints