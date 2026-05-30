from app.schemas import DesignChangeRequest, DesignPlan, GovernanceResult, RetrievedContext


def run_governance_checks(
    request: DesignChangeRequest,
    context: list[RetrievedContext],
    plan: DesignPlan,
) -> GovernanceResult:
    warnings: list[str] = []
    reviews: list[str] = ["Product review", "Design-system review"]

    if not context:
        warnings.append("No retrieved context was used. Plan should be reviewed before implementation.")
    if not plan.acceptance_checks:
        warnings.append("No acceptance checks were generated.")
    if request.priority in {"high", "urgent"}:
        reviews.append("Engineering lead review")
    plan_text = " ".join(plan.acceptance_checks + plan.risks + plan.rollout_plan).lower()
    if "accessibility" not in plan_text and "keyboard" not in plan_text and "contrast" not in plan_text:
        warnings.append("Accessibility coverage is weak.")
        reviews.append("Accessibility review")
    if "checkout" in request.change_request.lower() or "payment" in request.change_request.lower():
        reviews.append("Support or operations review")

    return GovernanceResult(
        passed=len(warnings) == 0,
        warnings=warnings,
        required_reviews=list(dict.fromkeys(reviews)),
    )

