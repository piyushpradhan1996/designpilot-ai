from app.schemas import DesignChangeResponse


def workflow_to_markdown(response: DesignChangeResponse) -> str:
    lines = [
        f"# {response.title}",
        "",
        f"Status: {response.status}",
        f"Workflow version: {response.model_metadata.workflow_version}",
        "",
        "## Summary",
        response.design_plan.summary,
        "",
        "## Impacted Components",
    ]
    for item in response.design_plan.impacted_components:
        lines.append(f"- **{item.component}** ({item.change_type}): {item.reason}")

    lines.extend(["", "## Implementation Tasks"])
    for task in response.design_plan.implementation_tasks:
        lines.append(f"- [{task.effort}] {task.title} - {task.owner}: {task.details}")

    lines.extend(["", "## Acceptance Checks"])
    for check in response.design_plan.acceptance_checks:
        lines.append(f"- {check}")

    lines.extend(["", "## Risks"])
    for risk in response.design_plan.risks:
        lines.append(f"- {risk}")

    lines.extend(["", "## Rollout Plan"])
    for step in response.design_plan.rollout_plan:
        lines.append(f"- {step}")

    lines.extend(["", "## Retrieved Context"])
    for context in response.retrieved_context:
        lines.append(f"- {context.citation}: {context.text[:220]}")

    lines.extend(
        [
            "",
            "## Governance",
            f"- Passed: {response.governance_result.passed}",
            f"- Required reviews: {', '.join(response.governance_result.required_reviews)}",
            f"- Warnings: {', '.join(response.governance_result.warnings) or 'None'}",
            "",
            "## Eval Summary",
            f"- Score: {response.eval_summary.score}/100",
            f"- Missing items: {', '.join(response.eval_summary.missing_items) or 'None'}",
        ]
    )
    return "\n".join(lines) + "\n"

