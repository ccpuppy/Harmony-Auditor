"""Data models for API Harmony Auditor."""

from dataclasses import dataclass, field
from typing import Optional, List, Dict, Any
from enum import Enum


class Severity(Enum):
    """Finding severity levels."""
    CRITICAL = "Critical"
    WARNING = "Warning"
    INFO = "Info"


class Framework(Enum):
    """Supported API frameworks."""
    FASTAPI = "fastapi"
    FLASK = "flask"
    DJANGO = "django"
    SPRING = "spring"
    UNKNOWN = "unknown"


@dataclass
class Endpoint:
    """Core audit entity representing an API endpoint."""
    method: str                    # GET, POST, PUT, DELETE, PATCH, etc.
    path: str                      # /users/{id}
    framework: Framework           # fastapi, flask, spring, etc.
    operation_id: Optional[str] = None
    tags: List[str] = field(default_factory=list)
    summary: Optional[str] = None
    description: Optional[str] = None
    parameters: List[Dict[str, Any]] = field(default_factory=list)
    request_body: Optional[Dict[str, Any]] = None
    responses: Dict[str, Any] = field(default_factory=dict)

    def __hash__(self):
        return hash((self.method.upper(), self.path))

    def __eq__(self, other):
        if not isinstance(other, Endpoint):
            return False
        return self.method.upper() == other.method.upper() and self.path == other.path

    @property
    def key(self) -> str:
        """Unique key for this endpoint."""
        return f"{self.method.upper()}:{self.path}"


@dataclass
class Finding:
    """Represents an issue found during audit."""
    endpoint: Endpoint
    agent_name: str                # contract, implementation, test
    severity: Severity             # Critical, Warning, Info
    title: str                     # Brief description
    description: str               # Detailed explanation
    suggestion: str                # Recommended fix
    category: str                  # MISSING_FIELD, INCORRECT_STATUS, UNCOVERED, etc.
    metadata: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        """Convert to dictionary for serialization."""
        return {
            "endpoint": {
                "method": self.endpoint.method,
                "path": self.endpoint.path,
                "framework": self.endpoint.framework.value,
            },
            "agent": self.agent_name,
            "severity": self.severity.value,
            "title": self.title,
            "description": self.description,
            "suggestion": self.suggestion,
            "category": self.category,
            "metadata": self.metadata,
        }


@dataclass
class ConsistencyMatrix:
    """Multi-dimensional consistency matrix for an endpoint."""
    endpoint: Endpoint
    contract_defined: bool         # Is endpoint in OpenAPI spec?
    implemented: bool              # Is endpoint in code?
    tested: bool                   # Is endpoint covered by tests?
    mismatches: List[Dict[str, Any]] = field(default_factory=list)
    score: float = 1.0             # 0-1 consistency score

    def to_dict(self) -> Dict[str, Any]:
        return {
            "endpoint": self.endpoint.key,
            "contract_defined": self.contract_defined,
            "implemented": self.implemented,
            "tested": self.tested,
            "score": self.score,
            "mismatches": self.mismatches,
        }


@dataclass
class Conflict:
    """Conflict record when multiple agents disagree."""
    findings: tuple[Finding, ...] # Multiple findings for the same aspect
    conflict_type: str             # DOC_IMPL_MISMATCH, IMPL_TEST_MISMATCH, ALL_THREE_DIVERGE
    resolution: Optional[str] = None
    reasoning_chain: List[str] = field(default_factory=list)
    final_action: str = ""         # PREFER_IMPL, PREFER_CONTRACT, SUGGEST_DOC_UPDATE

    def to_dict(self) -> Dict[str, Any]:
        return {
            "conflict_type": self.conflict_type,
            "findings": [f.to_dict() for f in self.findings],
            "resolution": self.resolution,
            "reasoning_chain": self.reasoning_chain,
            "final_action": self.final_action,
        }


@dataclass
class AuditResult:
    """Complete audit result."""
    project_path: str
    framework: Framework
    endpoints: List[Endpoint] = field(default_factory=list)
    findings: List[Finding] = field(default_factory=list)
    consistency_matrices: List[ConsistencyMatrix] = field(default_factory=list)
    conflicts: List[Conflict] = field(default_factory=list)
    execution_time: float = 0.0
    errors: List[str] = field(default_factory=list)

    @property
    def critical_count(self) -> int:
        return sum(1 for f in self.findings if f.severity == Severity.CRITICAL)

    @property
    def warning_count(self) -> int:
        return sum(1 for f in self.findings if f.severity == Severity.WARNING)

    @property
    def info_count(self) -> int:
        return sum(1 for f in self.findings if f.severity == Severity.INFO)

    @property
    def consistency_score(self) -> float:
        if not self.consistency_matrices:
            return 1.0
        return sum(m.score for m in self.consistency_matrices) / len(self.consistency_matrices)