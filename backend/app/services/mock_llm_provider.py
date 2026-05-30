from app.schemas import ComponentImpact, DesignChangeRequest, DesignPlan, ImplementationTask, RetrievedContext
from app.services.llm_provider import BaseLLMProvider


class MockLLMProvider(BaseLLMProvider):
    provider_name = "mock"

    def generate_design_plan(
        self,
        request: DesignChangeRequest,
        context: list[RetrievedContext],
    ) -> DesignPlan:
        joined_context = " ".join(item.text.lower() for item in context)
        target = request.target_area.strip() or "design system"
        component = _component_from_request(request.change_request, joined_context)

        impacted_components = [
            ComponentImpact(
                component=component,
                change_type="UI behavior and content update",
                reason=f"The request targets {target} and retrieved context mentions related product guidance.",
                confidence=0.86 if context else 0.58,
            )
        ]
        if "accessibility" in joined_context or "keyboard" in joined_context or "contrast" in joined_context:
            impacted_components.append(
                ComponentImpact(
                    component="Accessibility acceptance criteria",
                    change_type="Validation update",
                    reason="Retrieved context includes accessibility, keyboard, focus, or contrast requirements.",
                    confidence=0.91,
                )
            )

        content_updates = [
            "Rewrite user-facing copy so it is direct, calm, and task-focused.",
            "Place validation or status messaging close to the component or field it affects.",
        ]
        token_updates = [
            "Check existing semantic tokens before introducing new colors or spacing values.",
            "Use focus and action tokens consistently across hover, active, disabled, and error states.",
        ]
        if "payment" in request.change_request.lower() or "checkout" in joined_context:
            content_updates.append("Review checkout or payment copy with support before release.")
        if "navigation" in request.change_request.lower() or "navigation" in joined_context:
            token_updates.append("Verify active navigation state uses focus/border tokens and aria-current.")

        tasks = [
            ImplementationTask(
                title="Map design change to affected components",
                owner="frontend engineer",
                effort="M",
                details=f"Update {component} behavior, states, and copy using retrieved design-system guidance.",
            ),
            ImplementationTask(
                title="Add regression and accessibility checks",
                owner="quality owner",
                effort="M",
                details="Cover keyboard flow, visible focus state, screen reader labels, contrast, and responsive behavior.",
            ),
            ImplementationTask(
                title="Prepare release notes and analytics validation",
                owner="product owner",
                effort="S",
                details="Document the visible user change and confirm event tracking for affected user paths.",
            ),
        ]

        return DesignPlan(
            summary=(
                f"Translate '{request.title}' into a controlled update for {target}. "
                "Use retrieved design and accessibility context before implementation."
            ),
            impacted_components=impacted_components,
            content_updates=content_updates,
            token_updates=token_updates,
            implementation_tasks=tasks,
            acceptance_checks=[
                "User can complete the affected flow on desktop and mobile without layout shift.",
                "Keyboard navigation and focus order remain predictable.",
                "Screen reader labels and validation messages are exposed correctly.",
                "Visual states meet contrast requirements and reuse existing design tokens.",
                "Analytics or tracking events still fire for the changed interaction.",
            ],
            risks=[
                "A design-system change may affect multiple screens if the component is shared.",
                "Copy changes in sensitive flows may increase support questions if not reviewed.",
                "Introducing new tokens without governance can create inconsistent UI behavior.",
            ],
            rollout_plan=[
                "Ship behind a feature flag or limited release when the target area affects revenue or onboarding.",
                "Monitor task completion, error rate, support tickets, and client-side exceptions after release.",
                "Keep rollback notes for component, token, and content changes.",
            ],
        )


def _component_from_request(change_request: str, context_text: str) -> str:
    text = f"{change_request} {context_text}".lower()
    if "checkout" in text or "payment" in text:
        return "Checkout payment experience"
    if "navigation" in text or "sidebar" in text:
        return "Navigation component"
    if "button" in text or "cta" in text:
        return "Button component"
    if "empty" in text or "error" in text:
        return "Messaging and empty/error states"
    return "Shared UI component"

