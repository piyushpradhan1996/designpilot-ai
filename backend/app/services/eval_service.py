from sqlalchemy.orm import Session

from app.schemas import DesignChangeRequest, EvalCaseResult, EvalRunResponse
from app.services.workflow_service import run_design_workflow


def run_evals(db: Session) -> EvalRunResponse:
    cases = [
        {
            "name": "Checkout payment error update",
            "request": DesignChangeRequest(
                title="Improve checkout payment error guidance",
                change_request="Update payment failure messages and add clearer recovery guidance in checkout.",
                target_area="checkout",
                user_segment="buyers",
                priority="high",
            ),
        },
        {
            "name": "Navigation keyboard release",
            "request": DesignChangeRequest(
                title="Add navigation item for workspace templates",
                change_request="Add a new navigation item and ensure keyboard and analytics behavior still works.",
                target_area="navigation",
                user_segment="workspace admins",
                priority="medium",
            ),
        },
        {
            "name": "Primary button token update",
            "request": DesignChangeRequest(
                title="Refresh primary CTA styling",
                change_request="Update primary call-to-action button styling using semantic tokens.",
                target_area="design system",
                user_segment="all users",
                priority="medium",
            ),
        },
    ]
    results: list[EvalCaseResult] = []
    for case in cases:
        response = run_design_workflow(db, case["request"], persist=False)
        results.append(
            EvalCaseResult(
                name=case["name"],
                score=response.eval_summary.score,
                retrieval_hit=len(response.retrieved_context) > 0,
                schema_valid=response.eval_summary.schema_valid,
                governance_passed=response.governance_result.passed,
                missing_items=response.eval_summary.missing_items,
            )
        )
    average = round(sum(result.score for result in results) / len(results), 2)
    return EvalRunResponse(total_cases=len(results), average_score=average, results=results)
