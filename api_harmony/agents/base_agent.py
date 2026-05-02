"""Base agent class for all audit agents."""

from abc import ABC, abstractmethod
from pathlib import Path
from typing import List, Optional

from ..models import Endpoint, Finding, Severity


class BaseAgent(ABC):
    """Base class for all audit agents."""

    def __init__(self, project_path: Path):
        self.project_path = project_path
        self.findings: List[Finding] = []
        self.endpoints: List[Endpoint] = []

    @abstractmethod
    def analyze(self, endpoints: Optional[List[Endpoint]] = None) -> List[Finding]:
        """
        Analyze the codebase and return findings.

        Args:
            endpoints: Optional list of known endpoints to check against

        Returns:
            List of Finding objects
        """
        pass

    def get_findings(self) -> List[Finding]:
        """Get all findings from this agent."""
        return self.findings

    def get_endpoints(self) -> List[Endpoint]:
        """Get all endpoints discovered by this agent."""
        return self.endpoints

    def _create_finding(
        self,
        endpoint: Endpoint,
        severity: Severity,
        title: str,
        description: str,
        suggestion: str,
        category: str,
        metadata: dict = None
    ) -> Finding:
        """Helper to create a Finding."""
        return Finding(
            endpoint=endpoint,
            agent_name=self.agent_name,
            severity=severity,
            title=title,
            description=description,
            suggestion=suggestion,
            category=category,
            metadata=metadata or {}
        )

    @property
    @abstractmethod
    def agent_name(self) -> str:
        """Return the agent name."""
        pass

    def _normalize_path(self, path: str) -> str:
        """Normalize API path format."""
        # Convert Flask-style routes to standardized format
        # e.g., <id> to {id}
        import re
        path = re.sub(r'<(?P<name>\w+)>', r'{\g<name>}', path)
        path = re.sub(r'<(?:int:)?(?P<name>\w+)>', r'{\g<name>}', path)
        return path

    def _extract_path_params(self, path: str) -> List[str]:
        """Extract path parameters from a route path."""
        import re
        params = re.findall(r'\{(\w+)\}', path)
        return params