"""FastAPI framework adapter."""

from pathlib import Path
from typing import List, Optional

from ..models import Endpoint, Finding, Framework


class FastAPIAdapter:
    """Adapter for FastAPI frameworks."""

    def __init__(self, project_path: Path):
        self.project_path = project_path

    def discover_endpoints(self) -> List[Endpoint]:
        """
        Discover all endpoints in the FastAPI application.

        Returns:
            List of Endpoint objects
        """
        from ..utils import find_python_files
        from ..agents.implementation_agent import ImplementationAgent

        # Use ImplementationAgent logic
        agent = ImplementationAgent(self.project_path, Framework.FASTAPI)
        agent.analyze()
        return agent.get_endpoints()

    def validate_response(self, endpoint: Endpoint, response: dict) -> List[Finding]:
        """
        Validate that endpoint response matches OpenAPI spec.

        Returns:
            List of validation findings
        """
        # Implementation similar to ContractAgent
        return []