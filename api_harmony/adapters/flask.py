"""Flask framework adapter."""

from pathlib import Path
from typing import List

from ..models import Endpoint, Finding, Framework


class FlaskAdapter:
    """Adapter for Flask frameworks."""

    def __init__(self, project_path: Path):
        self.project_path = project_path

    def discover_endpoints(self) -> List[Endpoint]:
        """Discover all endpoints in Flask application."""
        from ..agents.implementation_agent import ImplementationAgent

        agent = ImplementationAgent(self.project_path, Framework.FLASK)
        agent.analyze()
        return agent.get_endpoints()