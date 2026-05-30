from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import WorkflowRun
from app.schemas import DesignChangeRequest, DesignChangeResponse, WorkflowRunOut, WorkflowStep
from app.services.governance_service import run_governance_checks
from app.services.json_helpers import dumps, loads
from app.services.observability_service import estimate_cost
from app.services.provider_factory import get_llm_provider
from app.services.quality_service import evaluate_output
from app.services.retrieval_service import retrieve_context


WORKFLOW_VERSION = "design_change_agent_v1"


def run_design_workflow(db: Session, request: DesignChangeRequest, persist: bool = True) -> DesignChangeResponse:
    query = " ".join([request.title, request.change_request, request.target_area, request.constraints])
    workflow_steps = [
        WorkflowStep(name="input_intake", status="completed", details="Validated structured design-change request."),
    ]

    context = retrieve_context(db, query, top_k=5)
    workflow_steps.append(
        WorkflowStep(
            name="retrieve_context",
            status="completed" if context else "warning",
            details=f"Retrieved {len(context)} relevant design-system or product-context chunks.",
        )
    )

    provider = get_llm_provider()
    plan = provider.generate_design_plan(request, context)
    workflow_steps.append(
        WorkflowStep(
            name="generate_plan",
            status="completed",
            details=f"Generated structured plan using {provider.provider_name} provider.",
        )
    )

    governance = run_governance_checks(request, context, plan)
    workflow_steps.append(
        WorkflowStep(
            name="governance_checks",
            status="completed" if governance.passed else "warning",
            details=f"Generated {len(governance.required_reviews)} required review gates.",
        )
    )

    cost = estimate_cost(request, context, plan)
    eval_summary = evaluate_output(context, governance, plan.acceptance_checks, plan.rollout_plan)
    workflow_steps.append(
        WorkflowStep(
            name="observability_and_eval",
            status="completed",
            details=f"Estimated token usage and scored workflow output at {eval_summary.score}/100.",
        )
    )

    status = "completed" if governance.passed else "warning"
    response = DesignChangeResponse(
        id=None,
        title=request.title,
        status=status,
        created_at=datetime.now(timezone.utc),
        workflow_steps=workflow_steps,
        retrieved_context=context,
        design_plan=plan,
        governance_result=governance,
        cost_estimate=cost,
        eval_summary=eval_summary,
        model_metadata={
            "provider": provider.provider_name,
            "workflow_version": WORKFLOW_VERSION,
            "used_rag": bool(context),
            "retrieved_context_count": len(context),
        },
    )

    if persist:
        run = WorkflowRun(
            title=request.title,
            target_area=request.target_area,
            priority=request.priority,
            status=response.status,
            request_json=request.model_dump_json(),
            response_json=response.model_dump_json(),
        )
        db.add(run)
        db.commit()
        db.refresh(run)
        response.id = run.id
        response.created_at = run.created_at
        run.response_json = response.model_dump_json()
        db.commit()

    return response


def list_workflows(db: Session) -> list[WorkflowRunOut]:
    rows = list(db.scalars(select(WorkflowRun).order_by(WorkflowRun.created_at.desc())).all())
    return [WorkflowRunOut.model_validate(row) for row in rows]


def get_workflow_response(db: Session, workflow_id: int) -> DesignChangeResponse | None:
    run = db.get(WorkflowRun, workflow_id)
    if not run:
        return None
    return DesignChangeResponse.model_validate(loads(run.response_json))
