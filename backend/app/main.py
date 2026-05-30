from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import Response
from sqlalchemy.orm import Session

from app.database import SessionLocal, get_db, init_db
from app.schemas import (
    DesignChangeRequest,
    DesignChangeResponse,
    DocumentCreate,
    DocumentOut,
    EvalRunResponse,
    RetrieveRequest,
    RetrieveResponse,
    WorkflowRunOut,
)
from app.services.document_service import create_document, list_documents
from app.services.eval_service import run_evals
from app.services.markdown_export import workflow_to_markdown
from app.services.provider_factory import get_llm_provider
from app.services.retrieval_service import retrieve_context
from app.services.seed_data import seed_knowledge_base
from app.services.workflow_service import get_workflow_response, list_workflows, run_design_workflow


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    with SessionLocal() as db:
        seed_knowledge_base(db)
    yield


app = FastAPI(
    title="DesignPilot AI",
    description="Agentic design-system workflow API for UI change planning, retrieval, evaluation, and governance.",
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://127.0.0.1:5173", "http://127.0.0.1:5179", "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health() -> dict[str, str]:
    provider = get_llm_provider()
    return {"status": "ok", "service": "DesignPilot AI", "provider": provider.provider_name}


@app.post("/api/documents", response_model=DocumentOut, status_code=201)
def api_create_document(payload: DocumentCreate, db: Session = Depends(get_db)) -> DocumentOut:
    return create_document(db, payload)


@app.get("/api/documents", response_model=list[DocumentOut])
def api_list_documents(db: Session = Depends(get_db)) -> list[DocumentOut]:
    return list_documents(db)


@app.post("/api/retrieve", response_model=RetrieveResponse)
def api_retrieve(payload: RetrieveRequest, db: Session = Depends(get_db)) -> RetrieveResponse:
    return RetrieveResponse(query=payload.query, results=retrieve_context(db, payload.query, payload.top_k))


@app.post("/api/design-change", response_model=DesignChangeResponse)
def api_design_change(payload: DesignChangeRequest, db: Session = Depends(get_db)) -> DesignChangeResponse:
    return run_design_workflow(db, payload, persist=True)


@app.get("/api/workflows", response_model=list[WorkflowRunOut])
def api_workflows(db: Session = Depends(get_db)) -> list[WorkflowRunOut]:
    return list_workflows(db)


@app.get("/api/workflows/{workflow_id}", response_model=DesignChangeResponse)
def api_workflow(workflow_id: int, db: Session = Depends(get_db)) -> DesignChangeResponse:
    response = get_workflow_response(db, workflow_id)
    if response is None:
        raise HTTPException(status_code=404, detail="Workflow not found")
    return response


@app.get("/api/workflows/{workflow_id}/export.md")
def api_workflow_markdown(workflow_id: int, db: Session = Depends(get_db)) -> Response:
    response = get_workflow_response(db, workflow_id)
    if response is None:
        raise HTTPException(status_code=404, detail="Workflow not found")
    return Response(
        content=workflow_to_markdown(response),
        media_type="text/markdown",
        headers={"Content-Disposition": f"attachment; filename=designpilot-workflow-{workflow_id}.md"},
    )


@app.post("/api/evals/run", response_model=EvalRunResponse)
def api_evals(db: Session = Depends(get_db)) -> EvalRunResponse:
    return run_evals(db)

