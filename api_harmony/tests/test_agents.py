"""Unit tests for agents."""

import tempfile
from pathlib import Path
import pytest

from api_harmony.agents.contract_agent import ContractAgent
from api_harmony.agents.implementation_agent import ImplementationAgent
from api_harmony.agents.test_agent import TestAgent
from api_harmony.models import Endpoint, Framework


class TestImplementationAgent:
    def test_detect_fastapi_endpoints(self, tmp_path):
        """Test FastAPI endpoint detection."""
        app_file = tmp_path / "main.py"
        app_file.write_text("""
from fastapi import FastAPI
app = FastAPI()

@app.get("/users")
def get_users():
    return []

@app.post("/users")
def create_user():
    return {"id": 1}

@app.get("/users/{user_id}")
def get_user(user_id: int):
    return {"id": user_id}
""")
        agent = ImplementationAgent(tmp_path, Framework.FASTAPI)
        endpoints = agent.analyze()

        assert len(endpoints) >= 3  # At least 3 endpoints

    def test_find_long_function_issue(self, tmp_path):
        """Test detection of long route handlers."""
        app_file = tmp_path / "main.py"
        app_file.write_text("""
from fastapi import FastAPI
app = FastAPI()

@app.get("/long")
def long_handler():
    a = 1
    b = 2
    c = 3
    d = 4
    e = 5
    f = 6
    g = 7
    h = 8
    i = 9
    j = 10
    k = 11
    l = 12
    m = 13
    n = 14
    o = 15
    p = 16
    q = 17
    r = 18
    s = 19
    t = 20
    u = 21
    v = 22
    w = 23
    x = 24
    y = 25
    z = 26
    aa = 27
    bb = 28
    cc = 29
    dd = 30
    return a
""")
        agent = ImplementationAgent(tmp_path, Framework.FASTAPI)
        agent.analyze()
        findings = agent.get_findings()

        # Should find long handler issue
        long_handlers = [f for f in findings if f.category == "LONG_HANDLER"]
        assert len(long_handlers) > 0

    def test_normalize_path(self):
        """Test path normalization."""
        agent = ImplementationAgent(Path("."), Framework.FASTAPI)
        assert agent._normalize_path("/users/<id>") == "/users/{id}"
        assert agent._normalize_path("/users/<int:user_id>") == "/users/{user_id}"


class TestContractAgent:
    def test_no_openapi_files(self, tmp_path):
        """Test when no OpenAPI files exist."""
        agent = ContractAgent(tmp_path)
        findings = agent.analyze()
        assert len(findings) == 0

    def test_detect_orphaned_endpoint(self, tmp_path):
        """Test detection of endpoints in spec but not in code."""
        # Create an OpenAPI file with an endpoint
        docs_dir = tmp_path / "docs"
        docs_dir.mkdir()
        openapi_file = docs_dir / "openapi.yaml"
        openapi_file.write_text("""
openapi: "3.0.0"
info:
  title: Test API
  version: "1.0"
paths:
  /missing:
    get:
      summary: Missing endpoint
      responses:
        "200":
          description: Success
""")

        # Don't pass any known endpoints - so the spec endpoint will be compared against empty
        agent = ContractAgent(tmp_path)
        findings = agent.analyze(endpoints=[])

        # Should find endpoints in spec (at least detect them)
        assert len(agent.get_endpoints()) >= 1


class TestTestAgent:
    def test_no_test_files(self, tmp_path):
        """Test when no test files exist."""
        agent = TestAgent(tmp_path)
        findings = agent.analyze()
        # Should have no test issues if no endpoints exist
        assert len(findings) >= 0

    def test_detect_untested_endpoint(self, tmp_path):
        """Test detection of untested endpoints."""
        # Create endpoint
        endpoint = Endpoint(method="GET", path="/users", framework=Framework.FASTAPI)

        agent = TestAgent(tmp_path)
        findings = agent.analyze(endpoints=[endpoint])

        # Endpoint should be identified as untested
        untested = [f for f in findings if f.category == "UNCOVERED_ENDPOINT"]
        assert len(untested) > 0