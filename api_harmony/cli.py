"""CLI entry point for API Harmony Auditor."""

import argparse
import sys
import os
from pathlib import Path

from .models import Framework
from .orchestrator import Orchestrator
from .report_generator import ReportGenerator


def main():
    parser = argparse.ArgumentParser(
        description="API Harmony Auditor - Multi-Agent API Contract-Implementation Consistency Audit System",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Basic audit
  api-harmony audit --path /path/to/service

  # Specify framework
  api-harmony audit --path /path/to/service --framework fastapi

  # With OpenAPI spec
  api-harmony audit --path /path/to/service --openapi ./docs/api.yaml

  # Disable LLM (use fallback resolver)
  api-harmony audit --path /path/to/service --no-llm

  # Custom output
  api-harmony audit --path /path/to/service --output my_report.html
        """
    )

    parser.add_argument(
        "command",
        nargs="?",
        default="audit",
        help="Command to run (default: audit)"
    )

    parser.add_argument(
        "--path",
        type=str,
        default=".",
        help="Path to the service/project to audit (default: current directory)"
    )

    parser.add_argument(
        "--framework",
        type=str,
        choices=["auto", "fastapi", "flask", "django", "spring"],
        default="auto",
        help="API framework (default: auto-detect)"
    )

    parser.add_argument(
        "--openapi",
        type=str,
        help="Path to OpenAPI specification file"
    )

    parser.add_argument(
        "--output",
        type=str,
        default="audit_report.html",
        help="Output report file (default: audit_report.html)"
    )

    parser.add_argument(
        "--api-key",
        type=str,
        help="Anthropic API key for LLM conflict resolution (or set ANTHROPIC_API_KEY env)"
    )

    parser.add_argument(
        "--no-llm",
        action="store_true",
        help="Disable LLM conflict resolution (use fallback priority-based resolver)"
    )

    parser.add_argument(
        "--severity-threshold",
        type=str,
        choices=["Critical", "Warning", "Info"],
        default="Warning",
        help="Minimum severity level to show (default: Warning)"
    )

    parser.add_argument(
        "--parallel-workers",
        type=int,
        default=3,
        help="Number of parallel workers for agent execution (default: 3)"
    )

    parser.add_argument(
        "--version",
        action="store_true",
        help="Show version information"
    )

    args = parser.parse_args()

    if args.version:
        from . import __version__
        print(f"API Harmony Auditor v{__version__}")
        return 0

    if args.command == "audit":
        return run_audit(args)
    else:
        parser.print_help()
        return 1


def run_audit(args) -> int:
    """Run the audit command."""
    project_path = Path(args.path).resolve()

    if not project_path.exists():
        print(f"[ERROR] Path does not exist: {project_path}")
        return 1

    # Determine framework
    framework = Framework.UNKNOWN
    if args.framework != "auto":
        framework = Framework(args.framework)

    # Determine OpenAPI path
    openapi_path = None
    if args.openapi:
        openapi_path = Path(args.openapi)
        if not openapi_path.exists():
            print(f"[ERROR] OpenAPI file does not exist: {openapi_path}")
            return 1

    # Get API key
    api_key = args.api_key or os.environ.get("ANTHROPIC_API_KEY")

    # Create and run orchestrator
    print(f"[INFO] Starting API Harmony Audit")
    print(f"[INFO] Project: {project_path}")
    print(f"[INFO] Framework: {framework.value if framework != Framework.UNKNOWN else 'auto-detect'}")

    orchestrator = Orchestrator(
        project_path=project_path,
        framework=framework,
        openapi_path=openapi_path,
        api_key=api_key,
        use_llm=not args.no_llm,
        parallel_workers=args.parallel_workers
    )

    try:
        result = orchestrator.run()

        # Print summary
        print(f"\n[RESULT] Audit complete in {result.execution_time:.2f}s")
        print(f"  Endpoints: {len(result.endpoints)}")
        print(f"  Critical: {result.critical_count}")
        print(f"  Warnings: {result.warning_count}")
        print(f"  Info: {result.info_count}")
        print(f"  Consistency Score: {result.consistency_score:.0%}")
        print(f"  Conflicts Resolved: {len(result.conflicts)}")

        if result.errors:
            print(f"  Errors: {len(result.errors)}")
            for err in result.errors:
                print(f"    - {err}")

        # Generate report
        output_path = Path(args.output)
        report_gen = ReportGenerator()
        report_path = report_gen.generate(result, output_path)

        print(f"\n[OK] Report saved to: {report_path}")

        # Return exit code based on critical issues
        if result.critical_count > 0:
            return 2  # Critical issues found

        return 0

    except KeyboardInterrupt:
        print("\n[INFO] Audit cancelled by user")
        return 130
    except Exception as e:
        print(f"[ERROR] Audit failed: {e}")
        import traceback
        traceback.print_exc()
        return 1


def entry_point():
    """Entry point for console script."""
    sys.exit(main())


if __name__ == "__main__":
    main()