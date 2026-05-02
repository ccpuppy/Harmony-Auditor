"""Conflict Resolver - resolves conflicts between agents."""

from typing import List, Dict, Any, Optional
from collections import defaultdict

from ..models import Finding, Conflict, Severity
from ..utils import LLMClient, FallbackResolver
from .prompt_templates import PromptTemplates


class ConflictResolver:
    """Resolves conflicts between contract/implementation/test findings."""

    def __init__(self, llm_client: Optional[LLMClient] = None, use_llm: bool = True):
        self.llm_client = llm_client or LLMClient()
        self.use_llm = use_llm and self.llm_client.is_available()

    def resolve_all(
        self,
        findings: List[Finding],
        endpoints: List[Any]
    ) -> List[Conflict]:
        """
        Resolve all conflicts among findings.

        Args:
            findings: All findings from all agents
            endpoints: All known endpoints

        Returns:
            List of resolved conflicts
        """
        # Group findings by endpoint
        by_endpoint = defaultdict(list)
        for finding in findings:
            key = finding.endpoint.key
            by_endpoint[key].append(finding)

        conflicts = []

        # Check each endpoint for conflicts
        for endpoint_key, endpoint_findings in by_endpoint.items():
            # Group by category
            by_category = defaultdict(list)
            for f in endpoint_findings:
                by_category[f.category].append(f)

            # Check for different agents with same category
            for category, cat_findings in by_category.items():
                agent_findings = {}
                for f in cat_findings:
                    agent_findings[f.agent_name] = f

                # If we have findings from multiple agents for same category
                if len(agent_findings) > 1:
                    # Determine conflict type
                    agents = set(agent_findings.keys())
                    if "contract" in agents and "implementation" in agents:
                        if "test" in agents:
                            conflict_type = "ALL_THREE_DIVERGE"
                        else:
                            conflict_type = "DOC_IMPL_MISMATCH"
                    elif "implementation" in agents and "test" in agents:
                        conflict_type = "IMPL_TEST_MISMATCH"
                    elif "contract" in agents and "test" in agents:
                        conflict_type = "DOC_TEST_MISMATCH"
                    else:
                        continue

                    conflict = self._resolve_conflict(
                        conflict_type,
                        tuple(agent_findings.values())
                    )
                    if conflict:
                        conflicts.append(conflict)

        return conflicts

    def _resolve_conflict(
        self,
        conflict_type: str,
        findings: tuple
    ) -> Optional[Conflict]:
        """Resolve a single conflict using LLM or fallback."""

        # Convert findings to dicts for LLM
        findings_dicts = [f.to_dict() for f in findings]

        if self.use_llm:
            return self._resolve_with_llm(conflict_type, findings, findings_dicts)
        else:
            return self._resolve_with_fallback(conflict_type, findings, findings_dicts)

    def _resolve_with_llm(
        self,
        conflict_type: str,
        findings: tuple,
        findings_dicts: List[Dict]
    ) -> Optional[Conflict]:
        """Resolve conflict using LLM."""
        try:
            # Analyze conflict
            analysis_prompt = PromptTemplates.conflict_analysis(conflict_type, findings_dicts)
            analysis = self.llm_client.complete_with_json(analysis_prompt)

            if not analysis:
                return self._resolve_with_fallback(conflict_type, findings, findings_dicts)

            # Get resolution
            resolution_prompt = PromptTemplates.resolution_suggestion(
                conflict_type,
                analysis.get("root_cause", "Unknown"),
                findings_dicts
            )
            resolution = self.llm_client.complete_with_json(resolution_prompt)

            if not resolution:
                return self._resolve_with_fallback(conflict_type, findings, findings_dicts)

            # Build reasoning chain
            reasoning = analysis.get("reasoning", [])
            reasoning.extend(resolution.get("reasoning_chain", []))

            return Conflict(
                findings=findings,
                conflict_type=conflict_type,
                resolution=resolution.get("suggestion"),
                reasoning_chain=reasoning,
                final_action=resolution.get("final_action", "DEFER")
            )

        except Exception as e:
            # Fall back on error
            return self._resolve_with_fallback(conflict_type, findings, findings_dicts)

    def _resolve_with_fallback(
        self,
        conflict_type: str,
        findings: tuple,
        findings_dicts: List[Dict]
    ) -> Conflict:
        """Resolve conflict using fallback priority."""
        resolution = FallbackResolver.resolve_conflict(findings)

        return Conflict(
            findings=findings,
            conflict_type=conflict_type,
            resolution=resolution.get("suggestion"),
            reasoning_chain=resolution.get("reasoning", []),
            final_action=resolution.get("final_action", "DEFER")
        )

    def build_consistency_matrix(
        self,
        endpoints: List[Any],
        contract_findings: List[Finding],
        implementation_findings: List[Finding],
        test_findings: List[Finding]
    ) -> List[Any]:
        """Build consistency matrices for all endpoints."""
        from ..models import ConsistencyMatrix

        # Create lookup sets
        contract_endpoints = {f.endpoint.key for f in contract_findings}
        impl_endpoints = {f.endpoint.key for f in implementation_findings}
        test_endpoints = {f.endpoint.key for f in test_findings}

        matrices = []

        for ep in endpoints:
            # Calculate consistency score
            contract_defined = ep.key in contract_endpoints or ep.key in impl_endpoints
            implemented = ep.key in impl_endpoints or ep.key in contract_endpoints
            # Test coverage is a soft requirement
            tested = ep.key in test_endpoints

            # Find mismatches
            mismatches = []

            # Check contract vs implementation
            if ep.key in contract_endpoints and ep.key not in impl_endpoints:
                mismatches.append({
                    "aspect": "implementation",
                    "issue": "Documented but not implemented",
                })
            elif ep.key in impl_endpoints and ep.key not in contract_endpoints:
                mismatches.append({
                    "aspect": "contract",
                    "issue": "Implemented but not documented",
                })

            if ep.key not in test_endpoints and implemented:
                mismatches.append({
                    "aspect": "test",
                    "issue": "No test coverage",
                })

            # Calculate score based on presence
            score = 1.0
            if not contract_defined:
                score -= 0.3
            if not implemented:
                score -= 0.4
            if not tested:
                score -= 0.2
            score = max(0.0, score)

            matrix = ConsistencyMatrix(
                endpoint=ep,
                contract_defined=ep.key in contract_endpoints,
                implemented=ep.key in impl_endpoints or ep.key in contract_endpoints,
                tested=ep.key in test_endpoints,
                mismatches=mismatches,
                score=score
            )
            matrices.append(matrix)

        return matrices