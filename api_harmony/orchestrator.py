"""Orchestrator - main coordination agent."""

import time
from pathlib import Path
from typing import List, Optional, Dict, Any
from concurrent.futures import ProcessPoolExecutor, as_completed

from .models import (
    Endpoint, Finding, ConsistencyMatrix, Conflict,
    AuditResult, Framework, Severity
)
from .agents import ContractAgent, ImplementationAgent, TestAgent
from .resolver import ConflictResolver
from .utils import detect_framework, LLMClient


class Orchestrator:
    """Main orchestrator for the audit process."""

    def __init__(
        self,
        project_path: Path,
        framework: Optional[Framework] = None,
        openapi_path: Optional[Path] = None,
        api_key: Optional[str] = None,
        use_llm: bool = True,
        parallel_workers: int = 3
    ):
        self.project_path = project_path
        self.framework = framework or Framework.UNKNOWN
        self.openapi_path = openapi_path
        self.api_key = api_key
        self.use_llm = use_llm
        self.parallel_workers = parallel_workers

        # Initialize components
        self.contract_agent = ContractAgent(project_path)
        self.implementation_agent = ImplementationAgent(project_path, self.framework)
        self.test_agent = TestAgent(project_path)
        self.llm_client = LLMClient(api_key) if use_llm else None
        self.conflict_resolver = ConflictResolver(self.llm_client, use_llm) if use_llm else None

    def run(self, endpoints: Optional[List[Endpoint]] = None) -> AuditResult:
        """
        Run the full audit process.

        Args:
            endpoints: Optional pre-known endpoints to audit

        Returns:
            Complete AuditResult
        """
        start_time = time.time()
        result = AuditResult(
            project_path=str(self.project_path),
            framework=self.framework,
        )

        try:
            # Detect framework if not specified
            if self.framework == Framework.UNKNOWN:
                self.framework, reason = detect_framework(self.project_path)
                print(f"[INFO] {reason}")

            # Discover endpoints from implementation first
            if not endpoints:
                impl_endpoints = self._run_implementation_agent()
                endpoints = impl_endpoints
                result.endpoints = endpoints
            else:
                result.endpoints = endpoints

            # Run all agents in parallel if we have enough cores
            if self.parallel_workers > 1 and len(endpoints) > 10:
                findings = self._run_agents_parallel(endpoints)
            else:
                findings = self._run_agents_sequential(endpoints)

            result.findings = findings

            # Run conflict resolution
            if self.conflict_resolver:
                result.conflicts = self.conflict_resolver.resolve_all(findings, endpoints)
                result.consistency_matrices = self.conflict_resolver.build_consistency_matrix(
                    endpoints,
                    [f for f in findings if f.agent_name == "contract"],
                    [f for f in findings if f.agent_name == "implementation"],
                    [f for f in findings if f.agent_name == "test"]
                )
            else:
                # Build simple consistency matrix without LLM
                result.consistency_matrices = self._build_simple_matrix(endpoints, findings)

        except Exception as e:
            result.errors.append(str(e))

        result.execution_time = time.time() - start_time
        return result

    def _run_implementation_agent(self) -> List[Endpoint]:
        """Run implementation agent first to discover endpoints."""
        self.implementation_agent.analyze()
        return self.implementation_agent.get_endpoints()

    def _run_agents_sequential(self, endpoints: List[Endpoint]) -> List[Finding]:
        """Run all agents sequentially."""
        all_findings = []

        # Run contract agent
        print("[CONTRACT] Analyzing OpenAPI specifications...")
        contract_findings = self.contract_agent.analyze(endpoints)
        all_findings.extend(contract_findings)
        print(f"  Found {len(contract_findings)} contract issues")

        # Run implementation agent (already ran for endpoints)
        print("[IMPLEMENTATION] Analyzing implementation code...")
        impl_findings = self.implementation_agent.get_findings()
        # Re-analyze for more detailed findings
        impl_findings = self.implementation_agent.analyze(endpoints)
        all_findings.extend(impl_findings)
        print(f"  Found {len(impl_findings)} implementation issues")

        # Run test agent
        print("[TEST] Analyzing test coverage...")
        test_findings = self.test_agent.analyze(endpoints)
        all_findings.extend(test_findings)
        print(f"  Found {len(test_findings)} test issues")

        return all_findings

    def _run_agents_parallel(self, endpoints: List[Endpoint]) -> List[Finding]:
        """Run agents in parallel (for large codebases)."""
        all_findings = []

        with ProcessPoolExecutor(max_workers=self.parallel_workers) as executor:
            futures = {
                "contract": executor.submit(self._run_contract_agent),
                "implementation": executor.submit(self._run_implementation_for_audit, endpoints),
                "test": executor.submit(self._run_test_agent, endpoints),
            }

            for name, future in as_completed(futures):
                try:
                    findings = future.result()
                    all_findings.extend(findings)
                    print(f"[{name.upper()}] Found {len(findings)} issues")
                except Exception as e:
                    print(f"[ERROR] {name} agent failed: {e}")

        return all_findings

    def _run_contract_agent(self) -> List[Finding]:
        """Run contract agent (for parallel execution)."""
        agent = ContractAgent(self.project_path)
        return agent.analyze()

    def _run_implementation_for_audit(self, endpoints: List[Endpoint]) -> List[Finding]:
        """Run implementation agent (for parallel execution)."""
        agent = ImplementationAgent(self.project_path, self.framework)
        return agent.analyze(endpoints)

    def _run_test_agent(self, endpoints: List[Endpoint]) -> List[Finding]:
        """Run test agent (for parallel execution)."""
        agent = TestAgent(self.project_path)
        return agent.analyze(endpoints)

    def _build_simple_matrix(
        self,
        endpoints: List[Endpoint],
        findings: List[Finding]
    ) -> List[ConsistencyMatrix]:
        """Build simple consistency matrix without LLM."""
        from .models import ConsistencyMatrix

        contract_keys = {f.endpoint.key for f in findings if f.agent_name == "contract"}
        impl_keys = {f.endpoint.key for f in findings if f.agent_name == "implementation"}
        test_keys = {f.endpoint.key for f in findings if f.agent_name == "test"}

        matrices = []
        for ep in endpoints:
            score = 1.0
            mismatches = []

            if ep.key not in contract_keys and ep.key not in impl_keys:
                score -= 0.3
                mismatches.append({"aspect": "contract", "issue": "Not documented"})

            if ep.key not in impl_keys and ep.key not in contract_keys:
                score -= 0.4
                mismatches.append({"aspect": "implementation", "issue": "Not implemented"})

            if ep.key not in test_keys:
                score -= 0.2
                mismatches.append({"aspect": "test", "issue": "Not tested"})

            matrices.append(ConsistencyMatrix(
                endpoint=ep,
                contract_defined=ep.key in contract_keys,
                implemented=ep.key in impl_keys or ep.key in contract_keys,
                tested=ep.key in test_keys,
                mismatches=mismatches,
                score=max(0.0, score)
            ))

        return matrices