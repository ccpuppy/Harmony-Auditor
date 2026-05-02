"""Unit tests for data models."""

import pytest
from api_harmony.models import Endpoint, Finding, ConsistencyMatrix, Conflict, Severity, Framework


class TestEndpoint:
    def test_endpoint_creation(self):
        ep = Endpoint(method="GET", path="/users", framework=Framework.FASTAPI)
        assert ep.method == "GET"
        assert ep.path == "/users"
        assert ep.framework == Framework.FASTAPI

    def test_endpoint_key(self):
        ep1 = Endpoint(method="GET", path="/users", framework=Framework.FASTAPI)
        ep2 = Endpoint(method="get", path="/users", framework=Framework.FLASK)
        assert ep1.key == ep2.key
        assert ep1.key == "GET:/users"

    def test_endpoint_equality(self):
        ep1 = Endpoint(method="GET", path="/users", framework=Framework.FASTAPI)
        ep2 = Endpoint(method="get", path="/users", framework=Framework.FLASK)
        assert ep1 == ep2


class TestFinding:
    def test_finding_creation(self):
        ep = Endpoint(method="GET", path="/users", framework=Framework.FASTAPI)
        finding = Finding(
            endpoint=ep,
            agent_name="contract",
            severity=Severity.CRITICAL,
            title="Missing endpoint",
            description="Endpoint not in spec",
            suggestion="Add to OpenAPI spec",
            category="MISSING_ENDPOINT"
        )
        assert finding.agent_name == "contract"
        assert finding.severity == Severity.CRITICAL

    def test_finding_to_dict(self):
        ep = Endpoint(method="GET", path="/users", framework=Framework.FASTAPI)
        finding = Finding(
            endpoint=ep,
            agent_name="contract",
            severity=Severity.WARNING,
            title="Test",
            description="Description",
            suggestion="Fix",
            category="TEST"
        )
        d = finding.to_dict()
        assert d["agent"] == "contract"
        assert d["severity"] == "Warning"
        assert d["endpoint"]["method"] == "GET"


class TestConsistencyMatrix:
    def test_matrix_creation(self):
        ep = Endpoint(method="GET", path="/users", framework=Framework.FASTAPI)
        matrix = ConsistencyMatrix(
            endpoint=ep,
            contract_defined=True,
            implemented=True,
            tested=False,
            score=0.7
        )
        assert matrix.contract_defined is True
        assert matrix.tested is False
        assert matrix.score == 0.7

    def test_matrix_to_dict(self):
        ep = Endpoint(method="GET", path="/users", framework=Framework.FASTAPI)
        matrix = ConsistencyMatrix(
            endpoint=ep,
            contract_defined=True,
            implemented=True,
            tested=True,
            score=1.0
        )
        d = matrix.to_dict()
        assert d["endpoint"] == "GET:/users"
        assert d["score"] == 1.0


class TestConflict:
    def test_conflict_creation(self):
        ep = Endpoint(method="GET", path="/users", framework=Framework.FASTAPI)
        finding1 = Finding(
            endpoint=ep, agent_name="contract", severity=Severity.WARNING,
            title="T1", description="D1", suggestion="S1", category="C1"
        )
        finding2 = Finding(
            endpoint=ep, agent_name="implementation", severity=Severity.WARNING,
            title="T2", description="D2", suggestion="S2", category="C2"
        )
        conflict = Conflict(
            findings=(finding1, finding2),
            conflict_type="DOC_IMPL_MISMATCH",
            resolution="Update documentation",
            reasoning_chain=["Step 1", "Step 2"],
            final_action="PREFER_IMPLEMENTATION"
        )
        assert conflict.conflict_type == "DOC_IMPL_MISMATCH"
        assert len(conflict.findings) == 2