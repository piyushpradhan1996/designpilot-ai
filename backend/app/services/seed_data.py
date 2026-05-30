from sqlalchemy.orm import Session

from app.models import KnowledgeDocument
from app.schemas import DocumentCreate
from app.services.document_service import create_document


SEED_DOCUMENTS = [
    DocumentCreate(
        title="Design System Button Guidelines",
        source_type="design_system",
        tags=["buttons", "tokens", "accessibility"],
        content=(
            "Primary buttons are used for the main action on a screen. Use the design token color.action.primary "
            "for the default state and color.action.primary.hover for hover. Buttons must maintain a minimum "
            "contrast ratio of 4.5:1 for text. Disabled buttons should not be the only way to explain why an action "
            "is unavailable. Loading states must preserve button width to avoid layout shift. Destructive actions "
            "must use the danger variant and require clear confirmation text."
        ),
    ),
    DocumentCreate(
        title="Checkout Flow UX Notes",
        source_type="ux_research",
        tags=["checkout", "payments", "trust"],
        content=(
            "Users abandon checkout when payment errors do not explain what happened. Error messages should be "
            "specific, short, and placed close to the relevant input. The checkout page should show a persistent "
            "order summary on desktop and a collapsible order summary on mobile. Any change to payment copy should "
            "be reviewed with support because it affects refund and failed-payment tickets."
        ),
    ),
    DocumentCreate(
        title="Navigation Component Specification",
        source_type="component_spec",
        tags=["navigation", "responsive", "keyboard"],
        content=(
            "The navigation component supports desktop sidebar, compact tablet rail, and mobile bottom navigation. "
            "Keyboard users must be able to tab through all navigation links in visible order. Active states use "
            "color.border.focus and should include aria-current when a route is selected. Any new navigation item "
            "requires analytics tracking and role-based visibility rules."
        ),
    ),
    DocumentCreate(
        title="Content Style Guide",
        source_type="content_guideline",
        tags=["content", "tone", "errors"],
        content=(
            "Product copy should be direct, calm, and task-focused. Avoid blaming the user in error messages. "
            "Use active voice and short instructions. For risky or irreversible actions, include what will happen "
            "next and how the user can recover. Empty states should explain the next best action without sounding "
            "like marketing copy."
        ),
    ),
    DocumentCreate(
        title="Accessibility Release Checklist",
        source_type="accessibility",
        tags=["wcag", "keyboard", "screen-reader"],
        content=(
            "Before release, verify keyboard navigation, focus order, visible focus states, screen reader labels, "
            "color contrast, reduced motion behavior, and responsive zoom up to 200 percent. Forms must expose "
            "field-level validation messages to assistive technology. New components need accessibility acceptance "
            "criteria before development starts."
        ),
    ),
]


def seed_knowledge_base(db: Session) -> None:
    if db.query(KnowledgeDocument).count() > 0:
        return
    for document in SEED_DOCUMENTS:
        create_document(db, document)

