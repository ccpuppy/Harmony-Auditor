"""LLM client for conflict resolution."""

import os
import json
from typing import Optional, List, Dict, Any


class LLMClient:
    """Client for LLM API (Anthropic Claude / OpenAI)."""

    def __init__(self, api_key: Optional[str] = None, model: str = "claude-sonnet-4-20250501"):
        self.api_key = api_key or os.environ.get("ANTHROPIC_API_KEY")
        self.model = model
        self.client = None
        self._initialize_client()

    def _initialize_client(self):
        """Initialize the LLM client."""
        if not self.api_key:
            return

        try:
            import anthropic
            self.client = anthropic.Anthropic(api_key=self.api_key)
        except ImportError:
            pass

    def is_available(self) -> bool:
        """Check if LLM client is available."""
        return self.client is not None

    def complete(self, prompt: str, max_tokens: int = 2000) -> Optional[str]:
        """
        Send a completion request to the LLM.

        Args:
            prompt: The prompt to send
            max_tokens: Maximum tokens in response

        Returns:
            Response text or None if failed
        """
        if not self.is_available():
            return None

        try:
            response = self.client.messages.create(
                model=self.model,
                max_tokens=max_tokens,
                messages=[{
                    "role": "user",
                    "content": prompt
                }]
            )
            return response.content[0].text
        except Exception as e:
            print(f"[WARN] LLM request failed: {e}")
            return None

    def complete_with_json(self, prompt: str, max_tokens: int = 2000) -> Optional[Dict[str, Any]]:
        """
        Send a completion request and parse JSON response.

        Args:
            prompt: The prompt to send
            max_tokens: Maximum tokens in response

        Returns:
            Parsed JSON or None if failed
        """
        # Add JSON formatting instruction
        json_prompt = prompt + "\n\nRespond with valid JSON only. No markdown formatting."

        response = self.complete(json_prompt, max_tokens)
        if not response:
            return None

        # Try to extract JSON from response
        try:
            # Handle cases where response might have markdown code blocks
            if "```json" in response:
                response = response.split("```json")[1].split("```")[0]
            elif "```" in response:
                response = response.split("```")[1].split("```")[0]

            return json.loads(response.strip())
        except json.JSONDecodeError:
            return None


class FallbackResolver:
    """Fallback conflict resolution without LLM."""

    # Priority: Implementation > Test > Contract
    PRIORITY = ["implementation", "test", "contract"]

    @staticmethod
    def resolve_conflict(findings: tuple) -> Dict[str, Any]:
        """
        Resolve conflict using hardcoded priority.

        Args:
            findings: Tuple of Finding objects

        Returns:
            Resolution dict with final_action and reasoning
        """
        if not findings:
            return {
                "final_action": "NO_ACTION",
                "reasoning": ["No findings to resolve"],
                "suggestion": "No changes needed"
            }

        # Sort by priority
        sorted_findings = sorted(
            findings,
            key=lambda f: FallbackResolver.PRIORITY.index(f.agent_name)
            if f.agent_name in FallbackResolver.PRIORITY
            else len(FallbackResolver.PRIORITY)
        )

        preferred = sorted_findings[0]

        return {
            "final_action": f"PREFER_{preferred.agent_name.upper()}",
            "reasoning": [
                f"Using hardcoded priority: implementation > test > contract",
                f"Preferred: {preferred.agent_name} ({preferred.title})",
            ],
            "suggestion": preferred.suggestion,
            "note": "Fallback resolution - LLM not available"
        }