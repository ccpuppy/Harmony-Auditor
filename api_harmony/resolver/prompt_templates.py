"""Prompt templates for LLM-based conflict resolution."""

from typing import List, Dict, Any


class PromptTemplates:
    """Collection of prompt templates for conflict resolution."""

    @staticmethod
    def conflict_analysis(
        conflict_type: str,
        findings: List[Dict[str, Any]]
    ) -> str:
        """Generate a prompt for analyzing a conflict."""
        findings_text = "\n\n".join([
            f"""Finding {i+1} (Source: {f['agent']}, Severity: {f['severity']}):
Title: {f['title']}
Description: {f['description']}
Category: {f['category']}
{f"Metadata: {f['metadata']}" if f.get('metadata') else ""}"""
            for i, f in enumerate(findings)
        ])

        return f"""You are an expert API architect helping resolve inconsistencies between API contract, implementation, and tests.

## Conflict Type
{conflict_type}

## Conflicting Findings
{findings_text}

## Task
Analyze these findings and determine the root cause of the conflict. Consider:
1. Is this a documentation issue (outdated spec)?
2. Is this a code issue (implementation doesn't match spec)?
3. Is this a test issue (test is wrong or too strict)?
4. What is the security impact?
5. What is the backward compatibility impact?

Provide your analysis in JSON format:
{{
    "root_cause": "string describing the primary cause",
    "impact_assessment": {{
        "security": "low/medium/high",
        "compatibility": "low/medium/high",
        "usability": "low/medium/high"
    }},
    "recommended_action": "PREFER_CONTRACT / PREFER_IMPLEMENTATION / PREFER_TEST / UPDATE_ALL",
    "reasoning": ["step 1", "step 2", "step 3"]
}}"""

    @staticmethod
    def resolution_suggestion(
        conflict_type: str,
        root_cause: str,
        findings: List[Dict[str, Any]]
    ) -> str:
        """Generate a prompt for final resolution suggestion."""
        return f"""Based on the root cause analysis:

Root Cause: {root_cause}

Conflicting Findings:
{chr(10).join([f"- {f['title']} ({f['agent']})" for f in findings])}

## Task
Provide a concrete action plan to resolve this conflict. Consider:
1. Which source should be considered the "source of truth"?
2. What specific changes are needed?
3. What is the estimated effort (low/medium/high)?
4. Are there any risks to the fix?

Provide your final recommendation in JSON format:
{{
    "final_action": "PREFER_CONTRACT / PREFER_IMPLEMENTATION / PREFER_TEST / UPDATE_ALL / DEFER",
    "action_items": [
        {{
            "target": "contract/implementation/test",
            "change": "description of change needed",
            "risk": "low/medium/high"
        }}
    ],
    "suggestion": "Human-readable summary of what should be done",
    "reasoning_chain": ["step 1", "step 2", "step 3"]
}}"""

    @staticmethod
    def batch_analysis(all_findings: List[Dict[str, Any]]) -> str:
        """Generate a prompt for analyzing all findings and prioritizing."""
        # Group by endpoint
        by_endpoint = {}
        for f in all_findings:
            key = f"{f.get('endpoint', {}).get('method', '')}:{f.get('endpoint', {}).get('path', '')}"
            if key not in by_endpoint:
                by_endpoint[key] = []
            by_endpoint[key].append(f)

        endpoints_text = "\n\n".join([
            f"""Endpoint: {ep_key}
Findings: {len(findings)}
- """ + "\n- ".join([f"[{f['severity']}] {f['title']} ({f['agent']})" for f in findings])
            for ep_key, findings in by_endpoint.items()
        ])

        return f"""Analyze the following API audit findings and create a prioritized improvement plan:

## All Findings by Endpoint
{endpoints_text}

## Task
Create a prioritized improvement roadmap. Group findings that can be fixed together.
Consider:
1. Critical security issues first
2. Then critical functionality issues
3. Then warnings
4. Then info

Output JSON:
{{
    "summary": {{
        "total_findings": total count,
        "critical_count": number,
        "warning_count": number,
        "info_count": number
    }},
    "roadmap": [
        {{
            "priority": 1,
            "title": "string",
            "findings": ["finding ids or descriptions"],
            "estimated_effort": "low/medium/high"
        }}
    ]
}}"""

    @staticmethod
    def system_prompt() -> str:
        """Return the system prompt for all LLM interactions."""
        return """You are an expert API architect specializing in REST API design,
testing best practices, and evolutionary API development. Your role is to help
identify and resolve inconsistencies between API specifications (OpenAPI/Swagger),
actual implementation code, and test coverage.

You should:
1. Prioritize security and correctness
2. Consider backward compatibility
3. Prefer the simplest solution when possible
4. Think step-by-step through complex conflicts

Respond only with valid JSON, no markdown or extra text."""