from app.schemas import EvalSummary, GovernanceResult, RetrievedContext


def evaluate_output(
    context: list[RetrievedContext],
    governance: GovernanceResult,
    acceptance_checks: list[str],
    rollout_plan: list[str],
) -> EvalSummary:
    missing: list[str] = []
    schema_valid = True
    context_grounded = len(context) > 0
    includes_accessibility = any(
        term in " ".join(acceptance_checks).lower() for term in ["accessibility", "keyboard", "focus", "contrast"]
    )
    includes_rollout = len(rollout_plan) > 0
    if not context_grounded:
        missing.append("retrieved context")
    if not includes_accessibility:
        missing.append("accessibility checks")
    if not includes_rollout:
        missing.append("rollout plan")
    if not governance.passed:
        missing.append("governance warnings")

    score = 100
    score -= 25 if not context_grounded else 0
    score -= 20 if not includes_accessibility else 0
    score -= 15 if not includes_rollout else 0
    score -= 10 if not governance.passed else 0

    return EvalSummary(
        schema_valid=schema_valid,
        context_grounded=context_grounded,
        includes_accessibility_checks=includes_accessibility,
        includes_rollout_plan=includes_rollout,
        score=max(score, 0),
        missing_items=missing,
    )

