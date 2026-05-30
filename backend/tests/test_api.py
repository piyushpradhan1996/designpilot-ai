import os
from pathlib import Path

TEST_DB = Path(__file__).with_name("test_designpilot.db")
if TEST_DB.exists():
    TEST_DB.unlink()
os.environ["DATABASE_URL"] = f"sqlite:///{TEST_DB}"
os.environ["AI_PROVIDER"] = "mock"

from fastapi.testclient import TestClient  # noqa: E402

from app.main import app  # noqa: E402


def test_health_defaults_to_mock_provider() -> None:
    with TestClient(app) as client:
        response = client.get("/health")
        assert response.status_code == 200
        assert response.json()["provider"] == "mock"


def test_seed_documents_are_available() -> None:
    with TestClient(app) as client:
        response = client.get("/api/documents")
        assert response.status_code == 200
        documents = response.json()
        assert len(documents) >= 5
        assert any(document["source_type"] == "design_system" for document in documents)


def test_create_document_chunks_content() -> None:
    with TestClient(app) as client:
        response = client.post(
            "/api/documents",
            json={
                "title": "Modal Component Notes",
                "source_type": "component_spec",
                "tags": ["modal", "keyboard"],
                "content": "Modals must trap focus while open. Escape should close dismissible modals. "
                "Destructive modal actions require confirmation copy and analytics tracking.",
            },
        )
        assert response.status_code == 201
        assert response.json()["chunk_count"] >= 1


def test_retrieval_returns_citations() -> None:
    with TestClient(app) as client:
        response = client.post("/api/retrieve", json={"query": "checkout payment error copy", "top_k": 3})
        assert response.status_code == 200
        results = response.json()["results"]
        assert results
        assert results[0]["citation"].startswith("[")


def test_design_change_workflow_returns_structured_plan() -> None:
    with TestClient(app) as client:
        response = client.post(
            "/api/design-change",
            json={
                "title": "Improve checkout payment errors",
                "change_request": "Update checkout payment error messages and recovery guidance.",
                "target_area": "checkout",
                "user_segment": "buyers",
                "priority": "high",
            },
        )
        assert response.status_code == 200
        body = response.json()
        assert body["id"] is not None
        assert body["model_metadata"]["used_rag"] is True
        assert body["design_plan"]["implementation_tasks"]
        assert body["governance_result"]["required_reviews"]
        assert body["cost_estimate"]["estimated_prompt_tokens"] > 0


def test_workflow_history_and_export() -> None:
    with TestClient(app) as client:
        created = client.post(
            "/api/design-change",
            json={
                "title": "Refresh primary CTA",
                "change_request": "Update primary button styling with design tokens.",
                "target_area": "design system",
                "priority": "medium",
            },
        ).json()
        workflow_id = created["id"]

        history = client.get("/api/workflows")
        assert history.status_code == 200
        assert any(item["id"] == workflow_id for item in history.json())

        export = client.get(f"/api/workflows/{workflow_id}/export.md")
        assert export.status_code == 200
        assert "# Refresh primary CTA" in export.text
        assert "## Governance" in export.text


def test_validation_rejects_missing_required_fields() -> None:
    with TestClient(app) as client:
        response = client.post("/api/design-change", json={"title": "Short"})
        assert response.status_code == 422


def test_eval_runner_scores_cases() -> None:
    with TestClient(app) as client:
        response = client.post("/api/evals/run")
        assert response.status_code == 200
        body = response.json()
        assert body["total_cases"] == 3
        assert body["average_score"] > 0
        assert all("score" in result for result in body["results"])

