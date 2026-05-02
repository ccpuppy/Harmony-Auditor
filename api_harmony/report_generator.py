"""Report Generator - creates HTML audit reports."""

import os
from pathlib import Path
from typing import List, Dict, Any, Optional
from datetime import datetime

from .models import AuditResult, Severity, Endpoint


class ReportGenerator:
    """Generates HTML audit reports."""

    def __init__(self, template_dir: Optional[Path] = None):
        self.template_dir = template_dir

    def generate(self, result: AuditResult, output_path: Path) -> str:
        """
        Generate HTML report.

        Args:
            result: The audit result
            output_path: Where to save the report

        Returns:
            Path to generated report
        """
        html = self._render_html(result)
        output_path.write_text(html, encoding="utf-8")
        return str(output_path)

    def _render_html(self, result: AuditResult) -> str:
        """Render HTML from result."""
        return f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>API Harmony Audit Report</title>
    <style>
        :root {{
            --critical: #dc2626;
            --warning: #f59e0b;
            --info: #3b82f6;
            --success: #22c55e;
            --bg: #f8fafc;
            --card: #ffffff;
            --text: #1e293b;
            --text-muted: #64748b;
            --border: #e2e8f0;
        }}

        * {{
            box-sizing: border-box;
            margin: 0;
            padding: 0;
        }}

        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            background: var(--bg);
            color: var(--text);
            line-height: 1.6;
        }}

        .container {{
            max-width: 1400px;
            margin: 0 auto;
            padding: 2rem;
        }}

        header {{
            margin-bottom: 2rem;
        }}

        h1 {{
            font-size: 2rem;
            margin-bottom: 0.5rem;
        }}

        .meta {{
            color: var(--text-muted);
            font-size: 0.875rem;
        }}

        .summary-cards {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 1rem;
            margin-bottom: 2rem;
        }}

        .card {{
            background: var(--card);
            border-radius: 0.5rem;
            padding: 1.5rem;
            box-shadow: 0 1px 3px rgba(0,0,0,0.1);
        }}

        .card.critical {{ border-left: 4px solid var(--critical); }}
        .card.warning {{ border-left: 4px solid var(--warning); }}
        .card.info {{ border-left: 4px solid var(--info); }}
        .card.success {{ border-left: 4px solid var(--success); }}

        .card-value {{
            font-size: 2rem;
            font-weight: 700;
        }}

        .card-label {{
            color: var(--text-muted);
            font-size: 0.875rem;
            text-transform: uppercase;
            letter-spacing: 0.05em;
        }}

        .section {{
            background: var(--card);
            border-radius: 0.5rem;
            padding: 1.5rem;
            box-shadow: 0 1px 3px rgba(0,0,0,0.1);
            margin-bottom: 1.5rem;
        }}

        .section h2 {{
            font-size: 1.25rem;
            margin-bottom: 1rem;
            display: flex;
            align-items: center;
            gap: 0.5rem;
        }}

        .severity-badge {{
            display: inline-block;
            padding: 0.25rem 0.5rem;
            border-radius: 0.25rem;
            font-size: 0.75rem;
            font-weight: 600;
            text-transform: uppercase;
        }}

        .severity-critical {{
            background: #fef2f2;
            color: var(--critical);
        }}

        .severity-warning {{
            background: #fffbeb;
            color: var(--warning);
        }}

        .severity-info {{
            background: #eff6ff;
            color: var(--info);
        }}

        table {{
            width: 100%;
            border-collapse: collapse;
        }}

        th, td {{
            text-align: left;
            padding: 0.75rem;
            border-bottom: 1px solid var(--border);
        }}

        th {{
            font-weight: 600;
            background: var(--bg);
        }}

        tr:hover {{
            background: var(--bg);
        }}

        .endpoint-key {{
            font-family: 'Monaco', 'Menlo', monospace;
            font-size: 0.875rem;
        }}

        .method {{
            display: inline-block;
            padding: 0.125rem 0.375rem;
            border-radius: 0.25rem;
            font-weight: 600;
            font-size: 0.75rem;
        }}

        .method-GET {{ background: #dbeafe; color: #1d4ed8; }}
        .method-POST {{ background: #dcfce7; color: #15803d; }}
        .method-PUT {{ background: #fef9c3; color: #a16207; }}
        .method-DELETE {{ background: #fee2e2; color: #dc2626; }}
        .method-PATCH {{ background: #f3e8ff; color: #7c3aed; }}

        .conflict-log {{
            background: #fef3c7;
            border-left: 4px solid var(--warning);
            padding: 1rem;
            margin-bottom: 1rem;
            border-radius: 0 0.5rem 0.5rem 0;
        }}

        .reasoning {{
            font-family: monospace;
            font-size: 0.875rem;
            background: var(--bg);
            padding: 0.75rem;
            border-radius: 0.25rem;
            margin-top: 0.5rem;
        }}

        .mermaid {{
            text-align: center;
            padding: 1rem;
        }}

        .score-bar {{
            height: 0.5rem;
            background: var(--border);
            border-radius: 0.25rem;
            overflow: hidden;
        }}

        .score-fill {{
            height: 100%;
            transition: width 0.3s;
        }}

        .score-good {{ background: var(--success); }}
        .score-medium {{ background: var(--warning); }}
        .score-poor {{ background: var(--critical); }}
    </style>
</head>
<body>
    <div class="container">
        <header>
            <h1>API Harmony Audit Report</h1>
            <div class="meta">
                Project: {result.project_path} | Framework: {result.framework.value} |
                Scanned: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')} |
                Time: {result.execution_time:.2f}s
            </div>
        </header>

        <div class="summary-cards">
            <div class="card">
                <div class="card-value">{len(result.endpoints)}</div>
                <div class="card-label">Total Endpoints</div>
            </div>
            <div class="card critical">
                <div class="card-value">{result.critical_count}</div>
                <div class="card-label">Critical Issues</div>
            </div>
            <div class="card warning">
                <div class="card-value">{result.warning_count}</div>
                <div class="card-label">Warnings</div>
            </div>
            <div class="card info">
                <div class="card-value">{result.info_count}</div>
                <div class="card-label">Info</div>
            </div>
            <div class="card success">
                <div class="card-value">{result.consistency_score:.0%}</div>
                <div class="card-label">Consistency Score</div>
            </div>
        </div>

        {self._render_findings_section(result.findings)}

        {self._render_consistency_matrix(result.consistency_matrices)}

        {self._render_conflicts(result.conflicts)}

        {self._render_roadmap(result.findings)}
    </div>
</body>
</html>"""

    def _render_findings_section(self, findings: List) -> str:
        """Render findings section."""
        if not findings:
            return ""

        critical = [f for f in findings if f.severity == Severity.CRITICAL]
        warning = [f for f in findings if f.severity == Severity.WARNING]
        info = [f for f in findings if f.severity == Severity.INFO]

        html = '<div class="section"><h2>Findings</h2>'

        for severity, items, badge_class in [
            ("Critical Issues", critical, "critical"),
            ("Warnings", warning, "warning"),
            ("Info", info, "info")
        ]:
            if not items:
                continue

            html += f'<h3 style="margin: 1.5rem 0 1rem;">{severity} ({len(items)})</h3>'
            html += '<table>'
            html += '<thead><tr><th>Endpoint</th><th>Source</th><th>Title</th><th>Category</th></tr></thead>'
            html += '<tbody>'

            for f in items:
                html += f'''<tr>
                    <td class="endpoint-key">
                        <span class="method method-{f.endpoint.method}">{f.endpoint.method}</span>
                        {f.endpoint.path}
                    </td>
                    <td><span class="severity-badge severity-{f.agent_name}">{f.agent_name}</span></td>
                    <td>{f.title}</td>
                    <td><code>{f.category}</code></td>
                </tr>'''

            html += '</tbody></table>'

        html += '</div>'
        return html

    def _render_consistency_matrix(self, matrices: List) -> str:
        """Render consistency matrix section."""
        if not matrices:
            return ""

        html = '<div class="section"><h2>Endpoint Consistency</h2>'
        html += '<table>'
        html += '<thead><tr><th>Endpoint</th><th>Contract</th><th>Implementation</th><th>Tests</th><th>Score</th></tr></thead>'
        html += '<tbody>'

        for m in matrices:
            contract_status = "✓" if m.contract_defined else "✗"
            impl_status = "✓" if m.implemented else "✗"
            test_status = "✓" if m.tested else "✗"

            score_class = "score-good" if m.score >= 0.8 else "score-medium" if m.score >= 0.5 else "score-poor"

            html += f'''<tr>
                <td class="endpoint-key">
                    <span class="method method-{m.endpoint.method}">{m.endpoint.method}</span>
                    {m.endpoint.path}
                </td>
                <td>{contract_status}</td>
                <td>{impl_status}</td>
                <td>{test_status}</td>
                <td>
                    <div class="score-bar">
                        <div class="score-fill {score_class}" style="width: {m.score * 100}%"></div>
                    </div>
                    {m.score:.0%}
                </td>
            </tr>'''

        html += '</tbody></table></div>'
        return html

    def _render_conflicts(self, conflicts: List) -> str:
        """Render conflicts section."""
        if not conflicts:
            return ""

        html = '<div class="section"><h2>Conflict Resolution Log</h2>'

        for i, c in enumerate(conflicts, 1):
            html += f'''<div class="conflict-log">
                <h4>Conflict #{i}: {c.conflict_type}</h4>
                <p><strong>Action:</strong> {c.final_action}</p>
                <p>{c.resolution or 'No resolution provided'}</p>
                <div class="reasoning">
                    <strong>Reasoning:</strong><br/>
                    {'<br/>'.join(c.reasoning_chain)}
                </div>
            </div>'''

        html += '</div>'
        return html

    def _render_roadmap(self, findings: List) -> str:
        """Render improvement roadmap."""
        if not findings:
            return ""

        # Group by category
        by_category = {}
        for f in findings:
            if f.category not in by_category:
                by_category[f.category] = []
            by_category[f.category].append(f)

        html = '<div class="section"><h2>Improvement Roadmap</h2>'
        html += '<table>'
        html += '<thead><tr><th>Priority</th><th>Category</th><th>Count</th><th>Est. Effort</th></tr></thead>'
        html += '<tbody>'

        priority = 1
        for category, items in sorted(by_category.items(), key=lambda x: -len([i for i in x[1] if i.severity == Severity.CRITICAL])):
            effort = "Low" if len(items) < 5 else "Medium" if len(items) < 10 else "High"
            critical_count = len([i for i in items if i.severity == Severity.CRITICAL])

            html += f'''<tr>
                <td>{priority}</td>
                <td><code>{category}</code></td>
                <td>{len(items)} ({critical_count} critical)</td>
                <td>{effort}</td>
            </tr>'''
            priority += 1

        html += '</tbody></table></div>'
        return html