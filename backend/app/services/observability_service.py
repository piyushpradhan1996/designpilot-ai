from app.schemas import CostEstimate, DesignChangeRequest, DesignPlan, RetrievedContext


def estimate_cost(request: DesignChangeRequest, context: list[RetrievedContext], plan: DesignPlan) -> CostEstimate:
    prompt_words = len(request.model_dump_json().split()) + sum(len(item.text.split()) for item in context)
    completion_words = len(plan.model_dump_json().split())
    prompt_tokens = int(prompt_words * 1.35)
    completion_tokens = int(completion_words * 1.35)
    estimated_cost = round(((prompt_tokens / 1000) * 0.00015) + ((completion_tokens / 1000) * 0.0006), 5)
    return CostEstimate(
        estimated_prompt_tokens=prompt_tokens,
        estimated_completion_tokens=completion_tokens,
        estimated_cost_usd=estimated_cost,
        note="Mock estimate for platform observability; replace with provider usage data in production.",
    )

